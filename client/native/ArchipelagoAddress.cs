namespace ProjectWingmanAP;

public sealed record ArchipelagoAddress(string WebSocketUri, string Slot, string? Password)
{
    public static ArchipelagoAddress Parse(string address)
    {
        if (address.StartsWith("archipelago://", StringComparison.OrdinalIgnoreCase))
        {
            var parsed = new Uri(address);
            var port = parsed.IsDefaultPort ? 38281 : parsed.Port;
            var userInfo = ParseUserInfo(parsed.UserInfo);
            return new ArchipelagoAddress(
                $"ws://{parsed.Host}:{port}",
                userInfo.slot,
                userInfo.password);
        }

        if (address.StartsWith("ws://", StringComparison.OrdinalIgnoreCase)
            || address.StartsWith("wss://", StringComparison.OrdinalIgnoreCase))
        {
            var parsed = new Uri(address);
            var userInfo = ParseUserInfo(parsed.UserInfo);
            var builder = new UriBuilder(parsed)
            {
                UserName = string.Empty,
                Password = string.Empty
            };
            return new ArchipelagoAddress(builder.Uri.ToString(), userInfo.slot, userInfo.password);
        }

        var hostAddress = new Uri($"ws://{address}");
        return new ArchipelagoAddress(hostAddress.ToString(), string.Empty, null);
    }

    private static (string slot, string? password) ParseUserInfo(string userInfo)
    {
        if (string.IsNullOrEmpty(userInfo))
        {
            return (string.Empty, null);
        }

        var separator = userInfo.IndexOf(':');
        var encodedSlot = separator >= 0 ? userInfo[..separator] : userInfo;
        var encodedPassword = separator >= 0 ? userInfo[(separator + 1)..] : null;
        return (
            Uri.UnescapeDataString(encodedSlot),
            encodedPassword is null ? null : Uri.UnescapeDataString(encodedPassword));
    }
}
