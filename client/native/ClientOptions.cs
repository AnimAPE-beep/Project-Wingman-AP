using System.Globalization;

namespace ProjectWingmanAP;

public sealed record ClientOptions(
    ArchipelagoAddress Address,
    string SavePath,
    string StatePath,
    TimeSpan PollInterval,
    TimeSpan ReconnectInterval,
    string? SeedFilePath = null)
{
    public static bool TryPrintHelp(string[] args)
    {
        if (!args.Any(argument => argument is "--help" or "-h"))
        {
            return false;
        }

        Console.WriteLine("""
            ProjectWingmanAP - Project Wingman Archipelago check client

            Usage:
              ProjectWingmanAP.exe --server <address> --slot <name> --save-path <file>

            Options:
              --server <address>       archipelago://slot:password@host:port,
                                       ws://host:port, or host:port
              --slot <name>            Archipelago slot name
              --password <password>    Archipelago server password
              --save-path <file>       Project Wingman .sav file
              --save-dir <directory>   Directory to search for .sav files
              --state-file <file>      Local client state file
              --seed-file <file>       AP seed/settings JSON file
              --poll-seconds <seconds> Save polling interval
              --reconnect-seconds <seconds>
                                       Reconnect delay
              --help, -h               Show this help
            """);
        return true;
    }

    public static ClientOptions Parse(string[] args)
    {
        var values = new Dictionary<string, string>(StringComparer.OrdinalIgnoreCase);
        for (var index = 0; index < args.Length; index++)
        {
            var argument = args[index];
            if (!argument.StartsWith("--", StringComparison.Ordinal))
            {
                throw new ArgumentException($"Unexpected argument: {argument}");
            }

            var key = argument[2..];
            if (index + 1 >= args.Length || args[index + 1].StartsWith("--", StringComparison.Ordinal))
            {
                throw new ArgumentException($"Missing value for --{key}");
            }
            values[key] = args[++index];
        }

        if (args.Length == 0)
        {
            Console.WriteLine("Project Wingman Archipelago client");
            Console.WriteLine();
            values["server"] = Prompt(
                "Archipelago server",
                "archipelago://localhost:38281");
            values["slot"] = Prompt("Slot name", null, required: true);
            var enteredPassword = Prompt("Server password (leave blank if none)", null);
            if (!string.IsNullOrWhiteSpace(enteredPassword))
            {
                values["password"] = enteredPassword;
            }
            values["save-path"] = Prompt(
                "Project Wingman .sav path (leave blank to auto-find)",
                null);
        }

        var server = values.GetValueOrDefault("server", "archipelago://localhost:38281");
        var address = ArchipelagoAddress.Parse(server);
        if (values.TryGetValue("slot", out var slot))
        {
            address = address with { Slot = slot };
        }
        if (values.TryGetValue("password", out var password))
        {
            address = address with { Password = password };
        }

        if (string.IsNullOrWhiteSpace(address.Slot)
            && !values.ContainsKey("slot"))
        {
            values["slot"] = Prompt("Slot name", null, required: true);
            address = address with { Slot = values["slot"] };
        }

        var savePath = values.TryGetValue("save-path", out var explicitSave)
            && !string.IsNullOrWhiteSpace(explicitSave)
                ? Path.GetFullPath(explicitSave)
                : MissionSaveReader.FindSaveFile(values.GetValueOrDefault("save-dir"));

        var statePath = values.TryGetValue("state-file", out var explicitState)
            ? Path.GetFullPath(explicitState)
            : Path.Combine(
                Environment.GetFolderPath(Environment.SpecialFolder.UserProfile),
                ".project-wingman-ap",
                "client-state.json");
        var seedFilePath = values.TryGetValue("seed-file", out var explicitSeedFile)
            ? Path.GetFullPath(explicitSeedFile)
            : Path.Combine(
                Environment.GetFolderPath(Environment.SpecialFolder.UserProfile),
                ".project-wingman-ap",
                "project_wingman_seed.json");

        var pollSeconds = ParsePositiveDouble(values.GetValueOrDefault("poll-seconds", "2"));
        var reconnectSeconds = ParsePositiveDouble(values.GetValueOrDefault("reconnect-seconds", "5"));

        return new ClientOptions(
            address,
            savePath,
            statePath,
            TimeSpan.FromSeconds(pollSeconds),
            TimeSpan.FromSeconds(reconnectSeconds),
            seedFilePath);
    }

    private static double ParsePositiveDouble(string value)
    {
        if (!double.TryParse(value, NumberStyles.Float, CultureInfo.InvariantCulture, out var result)
            || result <= 0)
        {
            throw new ArgumentException($"Expected a positive number but found '{value}'.");
        }
        return result;
    }

    private static string Prompt(
        string label,
        string? defaultValue,
        bool required = false)
    {
        var prompt = string.IsNullOrEmpty(defaultValue)
            ? $"{label}: "
            : $"{label} [{defaultValue}]: ";
        while (true)
        {
            Console.Write(prompt);
            var input = Console.ReadLine()?.Trim();
            if (string.IsNullOrWhiteSpace(input))
            {
                if (!string.IsNullOrEmpty(defaultValue))
                {
                    return defaultValue;
                }
                if (!required)
                {
                    return string.Empty;
                }
            }
            else
            {
                return input;
            }
            Console.WriteLine("A value is required.");
        }
    }
}
