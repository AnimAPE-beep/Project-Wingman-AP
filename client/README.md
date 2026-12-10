# Project Wingman Archipelago client

`ProjectWingmanAP.exe` is a standalone Windows client. It does not require
Python, pip, or a separate .NET runtime.

The client watches a Project Wingman campaign save file, sends mission
completion checks, receives mission-access items, and writes those unlocks
to the save's `UnlockVars` array.

## Run

The client is also available from the Archipelago Launcher after installing
the Project Wingman AP world. Open **Project Wingman Client** from the
Launcher. A Project Wingman room slot can also launch it through an
`archipelago://` URI.

You can run the executable without arguments and enter the connection details
at the prompts:

```cmd
client\ProjectWingmanAP.cmd
```

The prompts ask for the Archipelago server, slot name, optional server
password, and Project Wingman save path. Press Enter at the save prompt to
auto-find the save.

For a command-line launch:

```cmd
client\ProjectWingmanAP.cmd ^
  --server "archipelago://Player:password@host:38281" ^
  --save-path "C:\path\to\Campaign NG+ 0%.sav"
```

If `--save-path` is omitted, the client searches `%LOCALAPPDATA%\ProjectWingman`
and the current directory for `.sav` files. Use `--save-dir` to search another
directory.

The client:

- Sends mission checks for `mission_01` through `mission_22`.
- Receives mission-access items and updates the GVAS save.
- Reconnects automatically.
- Keeps local state in `%USERPROFILE%\.project-wingman-ap\client-state.json`.
- Writes AP seed/settings to
  `%USERPROFILE%\.project-wingman-ap\project_wingman_seed.json`.
- Sends goal status after `mission_22` is detected.

This adapter does not attach to or inspect the running game process. The game
must reload the modified save before a received unlock becomes active.
