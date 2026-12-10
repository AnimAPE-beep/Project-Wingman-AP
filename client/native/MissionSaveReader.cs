using UnrealEngine.Gvas;
using UnrealEngine.Gvas.FProperties;

namespace ProjectWingmanAP;

public static class MissionSaveReader
{
    private static readonly Dictionary<string, int> MissionTokenToLocationId =
        new(StringComparer.Ordinal)
        {
            ["mission_01"] = 1,
            ["mission_02"] = 2,
            ["mission_03"] = 3,
            ["mission_04"] = 4,
            ["mission_05"] = 5,
            ["mission_06"] = 6,
            ["mission_07"] = 7,
            ["mission_08"] = 8,
            ["mission_09"] = 9,
            ["mission_10"] = 10,
            ["mission_11"] = 11,
            ["mission_13"] = 12,
            ["mission_14"] = 13,
            ["mission_15"] = 14,
            ["mission_16"] = 15,
            ["mission_16.2"] = 16,
            ["mission_17"] = 17,
            ["mission_18"] = 18,
            ["mission_19"] = 19,
            ["mission_20"] = 20,
            ["mission_22"] = 21
        };

    private static readonly string[] MissionTokens =
    [
        "mission_01", "mission_02", "mission_03", "mission_04", "mission_05",
        "mission_06", "mission_07", "mission_08", "mission_09", "mission_10",
        "mission_11", "mission_13", "mission_14", "mission_15", "mission_16",
        "mission_16.2", "mission_17", "mission_18", "mission_19", "mission_20",
        "mission_22"
    ];

    public static string FindSaveFile(string? saveDirectory)
    {
        var candidates = new List<string>();
        if (!string.IsNullOrWhiteSpace(saveDirectory))
        {
            candidates.AddRange(Directory.EnumerateFiles(saveDirectory, "*.sav", SearchOption.AllDirectories));
        }
        else
        {
            var localAppData = Environment.GetFolderPath(Environment.SpecialFolder.LocalApplicationData);
            if (!string.IsNullOrEmpty(localAppData))
            {
                var saveGames = Path.Combine(localAppData, "ProjectWingman", "Saved", "SaveGames");
                if (Directory.Exists(saveGames))
                {
                    candidates.AddRange(Directory.EnumerateFiles(saveGames, "*.sav", SearchOption.AllDirectories));
                }
            }
            candidates.AddRange(Directory.EnumerateFiles(Environment.CurrentDirectory, "*.sav"));
        }

        var saveFile = candidates
            .Where(File.Exists)
            .OrderByDescending(File.GetLastWriteTimeUtc)
            .FirstOrDefault();

        if (saveFile is null)
        {
            throw new FileNotFoundException(
                "Could not find a Project Wingman save. Use --save-path or --save-dir.");
        }
        return Path.GetFullPath(saveFile);
    }

    public static HashSet<int> ReadCompletedMissionLocations(string savePath)
    {
        var saveGame = SaveGameFile.LoadFrom(savePath);
        var unlockVars = GetUnlockVars(saveGame);
        return unlockVars.Elements
            .OfType<FStrProperty>()
            .Select(property => property.Value)
            .Where(token => token is not null && MissionTokenToLocationId.ContainsKey(token))
            .Select(token => MissionTokenToLocationId[token!])
            .ToHashSet();
    }

    public static HashSet<string> ApplyMissionAccessItems(
        string savePath,
        IEnumerable<int> itemIds)
    {
        var missionTokens = itemIds
            .Where(itemId => itemId >= 1 && itemId <= MissionTokens.Length)
            .Select(itemId => MissionTokens[itemId - 1])
            .ToHashSet(StringComparer.Ordinal);

        if (missionTokens.Count == 0)
        {
            return [];
        }

        var saveGame = SaveGameFile.LoadFrom(savePath);
        var unlockVars = GetUnlockVars(saveGame);
        var existingTokens = unlockVars.Elements
            .OfType<FStrProperty>()
            .Select(property => property.Value)
            .Where(value => value is not null)
            .Select(value => value!)
            .ToHashSet(StringComparer.Ordinal);

        var newTokens = missionTokens
            .Except(existingTokens, StringComparer.Ordinal)
            .OrderBy(token => token, StringComparer.Ordinal)
            .ToList();
        if (newTokens.Count == 0)
        {
            return [];
        }

        foreach (var token in newTokens)
        {
            unlockVars.Elements.Add(new FStrProperty
            {
                Name = unlockVars.Name,
                Value = token
            });
        }

        var temporaryPath = Path.Combine(
            Path.GetDirectoryName(savePath)!,
            $".{Path.GetFileName(savePath)}.{Guid.NewGuid():N}.tmp");
        try
        {
            saveGame.Save(temporaryPath);
            if (!File.Exists(temporaryPath) || new FileInfo(temporaryPath).Length == 0)
            {
                throw new IOException("The GVAS save writer did not produce a valid output.");
            }

            var roundTrip = SaveGameFile.LoadFrom(temporaryPath);
            var roundTripTokens = GetUnlockVars(roundTrip).Elements
                .OfType<FStrProperty>()
                .Select(property => property.Value)
                .ToHashSet(StringComparer.Ordinal);
            if (!newTokens.All(roundTripTokens.Contains))
            {
                throw new IOException("The GVAS save writer did not preserve the received items.");
            }

            File.Replace(temporaryPath, savePath, null);
            return newTokens.ToHashSet(StringComparer.Ordinal);
        }
        finally
        {
            if (File.Exists(temporaryPath))
            {
                File.Delete(temporaryPath);
            }
        }
    }

    private static FArrayProperty GetUnlockVars(SaveGameFile saveGame)
    {
        if (saveGame.Root is null
            || !saveGame.Root.Fields.TryGetValue("UnlockVars", out var property)
            || property is not FArrayProperty unlockVars)
        {
            throw new InvalidDataException("The save file does not contain an UnlockVars array.");
        }
        return unlockVars;
    }
}
