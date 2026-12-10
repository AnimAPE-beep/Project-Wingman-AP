using System.Text.Json.Serialization;

namespace ProjectWingmanAP;

public sealed class ClientState
{
    [JsonPropertyName("uuid")]
    public string UUID { get; set; } = Guid.NewGuid().ToString();

    [JsonPropertyName("seed_name")]
    public string? SeedName { get; set; }

    [JsonPropertyName("locations_checked")]
    public List<int> LocationsChecked { get; set; } = [];

    [JsonPropertyName("items_received")]
    public List<int> ItemsReceived { get; set; } = [];
}
