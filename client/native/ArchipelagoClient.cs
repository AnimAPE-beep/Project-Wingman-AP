using System.Net.WebSockets;
using System.Text;
using System.Text.Json;
using System.Text.Json.Serialization;

namespace ProjectWingmanAP;

public sealed class ArchipelagoClient
{
    private static readonly JsonSerializerOptions JsonOptions = new()
    {
        PropertyNameCaseInsensitive = true
    };

    private readonly ClientOptions options;
    private readonly ClientState state;
    private readonly HashSet<int> sentLocations;
    private readonly List<int> receivedItems;
    private readonly List<int> pendingReceivedItems = [];
    private TaskCompletionSource<bool> roomInfoReceived =
        new(TaskCreationOptions.RunContinuationsAsynchronously);

    private HashSet<int> serverMissingLocations = [];
    private bool finishedGame;
    private ClientWebSocket? websocket;

    private ArchipelagoClient(ClientOptions options, ClientState state)
    {
        this.options = options;
        this.state = state;
        sentLocations = state.LocationsChecked.ToHashSet();
        receivedItems = state.ItemsReceived.ToList();
    }

    public static async Task RunAsync(ClientOptions options, CancellationToken cancellation)
    {
        var state = LoadState(options.StatePath);
        var client = new ArchipelagoClient(options, state);
        await client.RunLoopAsync(cancellation);
    }

    private async Task RunLoopAsync(CancellationToken cancellation)
    {
        while (!cancellation.IsCancellationRequested)
        {
            try
            {
                await RunOnceAsync(cancellation);
            }
            catch (OperationCanceledException) when (cancellation.IsCancellationRequested)
            {
                break;
            }
            catch (Exception error) when (
                error is WebSocketException
                or IOException
                or InvalidOperationException
                or InvalidDataException
                or JsonException)
            {
                Console.Error.WriteLine($"[WARNING] Archipelago connection error: {error.Message}");
            }

            if (!cancellation.IsCancellationRequested)
            {
                await Task.Delay(options.ReconnectInterval, cancellation);
            }
        }
    }

    private async Task RunOnceAsync(CancellationToken cancellation)
    {
        Console.WriteLine($"Connecting to {options.Address.WebSocketUri} as {options.Address.Slot}");
        using var socket = new ClientWebSocket();
        websocket = socket;
        roomInfoReceived = new TaskCompletionSource<bool>(
            TaskCreationOptions.RunContinuationsAsynchronously);
        await socket.ConnectAsync(new Uri(options.Address.WebSocketUri), cancellation);

        var receiveTask = ReceiveLoopAsync(socket, cancellation);
        await roomInfoReceived.Task.WaitAsync(TimeSpan.FromSeconds(10), cancellation);
        await SendConnectAsync();

        using var pollCancellation = CancellationTokenSource.CreateLinkedTokenSource(cancellation);
        var pollTask = PollSaveLoopAsync(pollCancellation.Token);
        var completed = await Task.WhenAny(receiveTask, pollTask);
        pollCancellation.Cancel();
        try
        {
            await Task.WhenAll(receiveTask, pollTask);
        }
        catch (OperationCanceledException)
        {
        }
        await completed;
        websocket = null;
    }

    private async Task ReceiveLoopAsync(ClientWebSocket socket, CancellationToken cancellation)
    {
        var buffer = new byte[16 * 1024];
        using var message = new MemoryStream();

        while (socket.State == WebSocketState.Open && !cancellation.IsCancellationRequested)
        {
            message.SetLength(0);
            WebSocketReceiveResult result;
            do
            {
                result = await socket.ReceiveAsync(buffer, cancellation);
                if (result.MessageType == WebSocketMessageType.Close)
                {
                    await socket.CloseAsync(
                        WebSocketCloseStatus.NormalClosure,
                        "Closing",
                        cancellation);
                    return;
                }
                message.Write(buffer, 0, result.Count);
            } while (!result.EndOfMessage);

            var json = Encoding.UTF8.GetString(message.ToArray());
            using var document = JsonDocument.Parse(json);
            if (document.RootElement.ValueKind == JsonValueKind.Array)
            {
                foreach (var packet in document.RootElement.EnumerateArray())
                {
                    await HandlePacketAsync(packet);
                }
            }
            else
            {
                await HandlePacketAsync(document.RootElement);
            }
        }
    }

    private Task HandlePacketAsync(JsonElement packet)
    {
        if (!packet.TryGetProperty("cmd", out var commandElement))
        {
            return Task.CompletedTask;
        }

        switch (commandElement.GetString())
        {
            case "RoomInfo":
                HandleRoomInfo(packet);
                return Task.CompletedTask;
            case "Connected":
                return HandleConnectedAsync(packet);
            case "ReceivedItems":
                return HandleReceivedItemsAsync(packet);
            case "ConnectionRefused":
                var errors = packet.TryGetProperty("errors", out var errorsElement)
                    && errorsElement.ValueKind == JsonValueKind.Array
                        ? string.Join("; ", errorsElement.EnumerateArray().Select(error => error.GetString()))
                        : "Archipelago connection refused";
                throw new InvalidOperationException(errors);
            case "PrintJSON":
                WritePrintJson(packet);
                return Task.CompletedTask;
        }
        return Task.CompletedTask;
    }

    private void HandleRoomInfo(JsonElement packet)
    {
        var seedName = packet.TryGetProperty("seed_name", out var seedElement)
            ? seedElement.GetString()
            : null;
        roomInfoReceived.TrySetResult(true);

        if (state.SeedName != seedName)
        {
            state.SeedName = seedName;
            state.LocationsChecked.Clear();
            state.ItemsReceived.Clear();
            sentLocations.Clear();
            receivedItems.Clear();
            SaveState(options.StatePath, state);
        }
    }

    private async Task HandleConnectedAsync(JsonElement packet)
    {
        if (packet.TryGetProperty("slot_data", out var slotData))
        {
            SeedFileWriter.Write(
                options.SeedFilePath ?? Path.Combine(
                    Environment.GetFolderPath(Environment.SpecialFolder.UserProfile),
                    ".project-wingman-ap",
                    "project_wingman_seed.json"),
                slotData);
        }

        serverMissingLocations = ReadIntSet(packet, "missing_locations");
        await SendAsync(new Dictionary<string, object?>
        {
            ["cmd"] = "StatusUpdate",
            ["status"] = 20
        });
        await SendDetectedLocationsAsync();
    }

    private async Task HandleReceivedItemsAsync(JsonElement packet)
    {
        var startIndex = packet.GetProperty("index").GetInt32();
        if (startIndex == 0)
        {
            receivedItems.Clear();
        }
        else if (startIndex != receivedItems.Count)
        {
            await SendAsync(new Dictionary<string, object?> { ["cmd"] = "Sync" });
            return;
        }

        if (!packet.TryGetProperty("items", out var items)
            || items.ValueKind != JsonValueKind.Array)
        {
            return;
        }

        foreach (var item in items.EnumerateArray())
        {
            if (item.ValueKind == JsonValueKind.Array
                && item.GetArrayLength() >= 1
                && item[0].ValueKind == JsonValueKind.Number)
            {
                var itemId = item[0].GetInt32();
                receivedItems.Add(itemId);
                pendingReceivedItems.Add(itemId);
            }
        }

        await ApplyPendingReceivedItemsAsync();
    }

    private Task ApplyPendingReceivedItemsAsync()
    {
        if (pendingReceivedItems.Count == 0)
        {
            return Task.CompletedTask;
        }

        try
        {
            MissionSaveReader.ApplyMissionAccessItems(
                options.SavePath,
                pendingReceivedItems);
        }
        catch (Exception error) when (
            error is IOException
            or UnauthorizedAccessException
            or InvalidDataException
            or InvalidOperationException)
        {
            Console.Error.WriteLine($"[WARNING] Could not apply received items to save: {error.Message}");
            return Task.CompletedTask;
        }

        state.ItemsReceived = receivedItems.ToList();
        SaveState(options.StatePath, state);
        pendingReceivedItems.Clear();
        return Task.CompletedTask;
    }

    private async Task SendDetectedLocationsAsync()
    {
        var detected = MissionSaveReader.ReadCompletedMissionLocations(options.SavePath);
        var missing = detected.Intersect(serverMissingLocations).ToHashSet();
        if (missing.Count > 0)
        {
            await SendAsync(new Dictionary<string, object?>
            {
                ["cmd"] = "LocationChecks",
                ["locations"] = missing.Order().ToArray()
            });
            sentLocations.UnionWith(missing);
            state.LocationsChecked = sentLocations.ToList();
            SaveState(options.StatePath, state);
        }

        if (detected.Contains(21) && !finishedGame)
        {
            await SendAsync(new Dictionary<string, object?>
            {
                ["cmd"] = "StatusUpdate",
                ["status"] = 30
            });
            finishedGame = true;
        }
    }

    private async Task SendConnectAsync()
    {
        await SendAsync(new Dictionary<string, object?>
        {
            ["cmd"] = "Connect",
            ["password"] = options.Address.Password,
            ["name"] = options.Address.Slot,
            ["version"] = new Dictionary<string, object?>
            {
                ["major"] = 0,
                ["minor"] = 6,
                ["build"] = 8,
                ["class"] = "Version"
            },
            ["tags"] = new[] { "AP" },
            ["items_handling"] = 7,
            ["uuid"] = state.UUID,
            ["game"] = "Project Wingman",
            ["slot_data"] = true
        });
    }

    private async Task PollSaveLoopAsync(CancellationToken cancellation)
    {
        while (!cancellation.IsCancellationRequested)
        {
            try
            {
                await SendDetectedLocationsAsync();
                await ApplyPendingReceivedItemsAsync();
            }
            catch (Exception error) when (
                error is IOException
                or UnauthorizedAccessException
                or InvalidDataException)
            {
                Console.Error.WriteLine($"[WARNING] Could not read Project Wingman save: {error.Message}");
            }
            await Task.Delay(options.PollInterval, cancellation);
        }
    }

    private async Task SendAsync(Dictionary<string, object?> payload)
    {
        if (websocket is null || websocket.State != WebSocketState.Open)
        {
            return;
        }

        var json = JsonSerializer.Serialize(new[] { payload }, JsonOptions);
        await websocket.SendAsync(
            Encoding.UTF8.GetBytes(json),
            WebSocketMessageType.Text,
            true,
            CancellationToken.None);
    }

    private static HashSet<int> ReadIntSet(JsonElement packet, string propertyName)
    {
        if (!packet.TryGetProperty(propertyName, out var element)
            || element.ValueKind != JsonValueKind.Array)
        {
            return [];
        }
        return element.EnumerateArray()
            .Where(value => value.ValueKind == JsonValueKind.Number)
            .Select(value => value.GetInt32())
            .ToHashSet();
    }

    private static void WritePrintJson(JsonElement packet)
    {
        if (!packet.TryGetProperty("data", out var data)
            || data.ValueKind != JsonValueKind.Array)
        {
            return;
        }

        var text = string.Concat(
            data.EnumerateArray()
                .Where(part => part.TryGetProperty("text", out _))
                .Select(part => part.GetProperty("text").GetString()));
        if (!string.IsNullOrEmpty(text))
        {
            Console.WriteLine(text);
        }
    }

    private static ClientState LoadState(string statePath)
    {
        try
        {
            if (!File.Exists(statePath))
            {
                return new ClientState();
            }
            return JsonSerializer.Deserialize<ClientState>(
                File.ReadAllText(statePath),
                JsonOptions) ?? new ClientState();
        }
        catch (Exception error) when (
            error is IOException
            or UnauthorizedAccessException
            or JsonException)
        {
            Console.Error.WriteLine($"[WARNING] Could not read client state: {error.Message}");
            return new ClientState();
        }
    }

    private static void SaveState(string statePath, ClientState state)
    {
        Directory.CreateDirectory(Path.GetDirectoryName(statePath)!);
        var temporaryPath = statePath + ".tmp";
        File.WriteAllText(temporaryPath, JsonSerializer.Serialize(state, JsonOptions));
        File.Move(temporaryPath, statePath, true);
    }
}
