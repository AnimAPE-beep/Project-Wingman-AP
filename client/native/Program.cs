using ProjectWingmanAP;

if (ClientOptions.TryPrintHelp(args))
{
    return 0;
}

var options = ClientOptions.Parse(args);
var cancellation = new CancellationTokenSource();
Console.CancelKeyPress += (_, eventArgs) =>
{
    eventArgs.Cancel = true;
    cancellation.Cancel();
};

try
{
    await ArchipelagoClient.RunAsync(options, cancellation.Token);
}
catch (OperationCanceledException) when (cancellation.IsCancellationRequested)
{
}
catch (Exception error)
{
    Console.Error.WriteLine($"[ERROR] {error.Message}");
    return 1;
}

return 0;
