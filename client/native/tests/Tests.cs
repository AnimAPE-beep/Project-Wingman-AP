using ProjectWingmanAP;
using System.Net;
using System.Net.Sockets;
using System.Net.WebSockets;
using System.Text;
using System.Text.Json;

if (args.Length != 1)
{
    Console.Error.WriteLine("Usage: ProjectWingmanAP.Tests <Project Wingman .sav>");
    return 1;
}

var sourceSave = Path.GetFullPath(args[0]);
if (!File.Exists(sourceSave))
{
    Console.Error.WriteLine($"Save file not found: {sourceSave}");
    return 1;
}

var address = ArchipelagoAddress.Parse("archipelago://Player:secret@localhost:38281");
Assert(address.WebSocketUri == "ws://localhost:38281", "Archipelago address URI");
Assert(address.Slot == "Player", "Archipelago address slot");
Assert(address.Password == "secret", "Archipelago address password");

var originalInput = Console.In;
try
{
    Console.SetIn(new StringReader(
        $"archipelago://localhost:38281{Environment.NewLine}" +
        $"Test{Environment.NewLine}" +
        $"{Environment.NewLine}" +
        $"{sourceSave}{Environment.NewLine}"));
    var interactive = ClientOptions.Parse([]);
    Assert(interactive.Address.Slot == "Test", "Interactive slot prompt");
    Assert(interactive.SavePath == sourceSave, "Interactive save prompt");
}
finally
{
    Console.SetIn(originalInput);
}

var completed = MissionSaveReader.ReadCompletedMissionLocations(sourceSave);
Assert(completed.Contains(1), "Read mission_01 completion");

var tempDirectory = Directory.CreateTempSubdirectory("project-wingman-ap-tests");
var testSave = Path.Combine(tempDirectory.FullName, "Campaign.sav");
var statePath = Path.Combine(tempDirectory.FullName, "state.json");
try
{
    File.Copy(sourceSave, testSave);
    var added = MissionSaveReader.ApplyMissionAccessItems(testSave, [2]);
    Assert(added.Contains("mission_02"), "Apply mission_02 item");

    var roundTrip = MissionSaveReader.ReadCompletedMissionLocations(testSave);
    Assert(roundTrip.Contains(2), "Round-trip mission_02 item");

    var existing = MissionSaveReader.ApplyMissionAccessItems(testSave, [2]);
    Assert(existing.Count == 0, "Do not duplicate mission_02 item");

    await TestArchipelagoProtocol(testSave, statePath);
}
finally
{
    tempDirectory.Delete(true);
}

Console.WriteLine("Native client tests passed.");
return 0;

static void Assert(bool condition, string message)
{
    if (!condition)
    {
        throw new Exception($"Test failed: {message}");
    }
}

static async Task TestArchipelagoProtocol(string savePath, string statePath)
    {
        var listener = new HttpListener();
        var port = FindAvailablePort();
        listener.Prefixes.Add($"http://127.0.0.1:{port}/");
        listener.Start();

        var serverTask = Task.Run(async () =>
        {
            var context = await listener.GetContextAsync();
            var webSocketContext = await context.AcceptWebSocketAsync(null);
            var socket = webSocketContext.WebSocket;

            await SendPacketAsync(socket, new
            {
                cmd = "RoomInfo",
                seed_name = "test-seed"
            });

            var connect = await ReceivePacketAsync(socket);
            Assert(connect.GetProperty("cmd").GetString() == "Connect", "Receive Connect packet");

            await SendPacketAsync(socket, new
            {
                cmd = "Connected",
                team = 0,
                slot = 1,
                missing_locations = new[] { 1, 2 },
                checked_locations = Array.Empty<int>(),
                players = Array.Empty<object>(),
                slot_info = new { }
            });

            await SendPacketAsync(socket, new
            {
                cmd = "ReceivedItems",
                index = 0,
                items = new[] { new[] { 2, 0, 0, 0 } }
            });

            var locationChecksSeen = false;
            for (var attempt = 0; attempt < 10; attempt++)
            {
                var packet = await ReceivePacketAsync(socket);
                if (packet.GetProperty("cmd").GetString() == "LocationChecks")
                {
                    locationChecksSeen = packet.GetProperty("locations")
                        .EnumerateArray()
                        .Any(location => location.GetInt32() == 1);
                    break;
                }
            }

            Assert(locationChecksSeen, "Receive mission completion location check");
            await socket.CloseAsync(
                WebSocketCloseStatus.NormalClosure,
                "Test complete",
                CancellationToken.None);
        });

        var options = new ClientOptions(
            ArchipelagoAddress.Parse($"ws://127.0.0.1:{port}"),
            savePath,
            statePath,
            TimeSpan.FromMilliseconds(100),
            TimeSpan.FromMilliseconds(100));
        options = options with
        {
            Address = options.Address with { Slot = "Test" }
        };

        using var cancellation = new CancellationTokenSource();
        var clientTask = ArchipelagoClient.RunAsync(options, cancellation.Token);
        try
        {
            await serverTask.WaitAsync(TimeSpan.FromSeconds(5));
            cancellation.Cancel();
            await clientTask.WaitAsync(TimeSpan.FromSeconds(5));
        }
        finally
        {
            cancellation.Cancel();
            listener.Stop();
            listener.Close();
        }

        var roundTrip = MissionSaveReader.ReadCompletedMissionLocations(savePath);
        Assert(roundTrip.Contains(2), "Receive mission access item");
}

static int FindAvailablePort()
    {
        var listener = new TcpListener(IPAddress.Loopback, 0);
        listener.Start();
        var port = ((IPEndPoint)listener.LocalEndpoint).Port;
        listener.Stop();
        return port;
}

static async Task SendPacketAsync(WebSocket socket, object packet)
    {
        var json = JsonSerializer.Serialize(new[] { packet });
        await socket.SendAsync(
            Encoding.UTF8.GetBytes(json),
            WebSocketMessageType.Text,
            true,
            CancellationToken.None);
}

static async Task<JsonElement> ReceivePacketAsync(WebSocket socket)
    {
        var buffer = new byte[16 * 1024];
        using var stream = new MemoryStream();
        WebSocketReceiveResult result;
        do
        {
            result = await socket.ReceiveAsync(buffer, CancellationToken.None);
            stream.Write(buffer, 0, result.Count);
        } while (!result.EndOfMessage);

        using var document = JsonDocument.Parse(stream.ToArray());
        return document.RootElement[0].Clone();
}
