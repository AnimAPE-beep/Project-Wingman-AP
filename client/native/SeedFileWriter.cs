using System.Text.Json;

namespace ProjectWingmanAP;

public static class SeedFileWriter
{
    private static readonly JsonSerializerOptions JsonOptions = new()
    {
        WriteIndented = true
    };

    public static void Write(string seedFilePath, JsonElement slotData)
    {
        if (!slotData.TryGetProperty("randomizer_seed", out var seedElement)
            || seedElement.ValueKind != JsonValueKind.String)
        {
            throw new InvalidDataException(
                "The Project Wingman slot data does not contain a randomizer seed.");
        }

        var payload = new
        {
            schema = 1,
            seed = seedElement.GetString(),
            mission_order = ReadStringArray(slotData, "mission_order"),
            options = new
            {
                mission_order = ReadChoice(slotData, "mission_order_mode", "normal", "shuffled"),
                aircraft_unlock_mode = ReadChoice(
                    slotData,
                    "aircraft_unlock_mode",
                    "normal",
                    "mission",
                    "randomized"),
                include_unreleased_planes = ReadBool(slotData, "include_unreleased_planes"),
                randomize_aircraft_performance =
                    ReadBool(slotData, "randomize_aircraft_performance"),
                randomize_loadouts = ReadBool(slotData, "randomize_loadouts"),
                randomize_weapon_stats = ReadBool(slotData, "randomize_weapon_stats"),
                randomize_options_per_slot =
                    ReadBool(slotData, "randomize_options_per_slot"),
                weapon_variants = ReadInt(slotData, "weapon_variants"),
                balanced_wingman_compatibility =
                    ReadBool(slotData, "balanced_wingman_compatibility")
            }
        };

        var directory = Path.GetDirectoryName(seedFilePath);
        if (!string.IsNullOrEmpty(directory))
        {
            Directory.CreateDirectory(directory);
        }

        var temporaryPath = seedFilePath + ".tmp";
        File.WriteAllText(
            temporaryPath,
            JsonSerializer.Serialize(payload, JsonOptions));
        File.Move(temporaryPath, seedFilePath, true);
    }

    private static string[] ReadStringArray(JsonElement element, string property)
    {
        if (!element.TryGetProperty(property, out var values)
            || values.ValueKind != JsonValueKind.Array)
        {
            throw new InvalidDataException($"Missing slot-data array: {property}");
        }
        return values.EnumerateArray()
            .Select(value => value.GetString())
            .Where(value => value is not null)
            .Select(value => value!)
            .ToArray();
    }

    private static string ReadChoice(
        JsonElement element,
        string property,
        params string[] choices)
    {
        var value = ReadInt(element, property);
        if (value < 0 || value >= choices.Length)
        {
            throw new InvalidDataException($"Invalid slot-data choice: {property}");
        }
        return choices[value];
    }

    private static bool ReadBool(JsonElement element, string property)
    {
        if (!element.TryGetProperty(property, out var value)
            || value.ValueKind is not (JsonValueKind.True or JsonValueKind.False))
        {
            throw new InvalidDataException($"Missing slot-data boolean: {property}");
        }
        return value.GetBoolean();
    }

    private static int ReadInt(JsonElement element, string property)
    {
        if (!element.TryGetProperty(property, out var value)
            || value.ValueKind != JsonValueKind.Number)
        {
            throw new InvalidDataException($"Missing slot-data integer: {property}");
        }
        return value.GetInt32();
    }
}
