using ProjectWingmanAP;

if (ClientOptions.TryPrintHelp(args))
{
    return 0;
}

try
{
    var options = ClientOptions.Parse(args);
    var cancellation = new CancellationTokenSource();
    Console.CancelKeyPress += (_, eventArgs) =>
    {
        eventArgs.Cancel = true;
        cancellation.Cancel();
    };

    await ArchipelagoClient.RunAsync(options, cancellation.Token);
}
catch (OperationCanceledException)
{
}
catch (Exception error)
{
    Console.Error.WriteLine($"[ERROR] {error.Message}");
    return 1;
}

return 0;
