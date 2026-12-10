# Project Wingman Archipelago check client

This client watches a Project Wingman campaign save file and sends mission
completion checks to an Archipelago server.

It does not attach to or inspect the Project Wingman process. It reads the
UE4 GVAS save file's `UnlockVars` array, maps mission tokens to AP location
IDs, and sends `LocationChecks` packets.

## Install

```powershell
powershell -ExecutionPolicy Bypass -File client\setup.ps1
```

## Run

```cmd
client\ProjectWingmanClient.cmd ^
  --server "archipelago://Player:password@host:38281" ^
  --save-path "C:\path\to\Campaign NG+ 0%.sav"
```

If `--save-path` is omitted, the client searches `%LOCALAPPDATA%\ProjectWingman`
and the current directory for `.sav` files. Use `--save-dir` to search another
directory.

The client:

- Parses Project Wingman GVAS save files with `pygvas`.
- Sends mission checks for `mission_01` through `mission_22`.
- Reconnects automatically.
- Keeps local state in `%USERPROFILE%\.project-wingman-ap\client-state.json`.
- Sends `StatusUpdate` with goal status after `mission_22` is detected.

This adapter only sends checks. It does not apply received mission-access
items to the game save, and it does not communicate through Project Sicario.
