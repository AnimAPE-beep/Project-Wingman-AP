# Project Wingman Archipelago Setup Guide

This repository provides a Project Wingman Archipelago world, a Windows
check client, and a Project Sicario DTP bridge.

The setup has three separate parts:

1. **Archipelago generation and hosting** uses the Project Wingman AP world.
2. **Mission checks and received items** use the standalone
   `ProjectWingmanAP.exe` client.
3. **In-game randomization** uses the standalone Project Wingman randomizer
   and Project Sicario to apply a DTP patch.

This is not a process-attaching or in-memory mod. The client reads and writes
the Project Wingman GVAS save file. Project Sicario merges and applies the
randomizer patch, but it does not communicate with Archipelago.

## Requirements

- Windows x64
- Project Wingman
- Archipelago 0.6.8 or newer
- A copy of the standalone
  [Project Wingman Randomizer](https://github.com/FalconLuma/Project-Wingman-Randomizer)
- Python 3 and Pillow for the standalone randomizer seed adapter
- Internet access for the optional Project Sicario setup script

The prebuilt `ProjectWingmanAP.exe` is self-contained. It does not require
Python, pip, or a separate .NET runtime.

## 1. Install the Project Wingman AP world

Use the packaged AP world:

- [`apworld/project_wingman.apworld`](apworld/project_wingman.apworld)

In the Archipelago Launcher:

1. Open **Install APWorld**.
2. Select `project_wingman.apworld`.
3. Restart the Launcher if prompted.

The Launcher will now show a **Project Wingman Client** component. Open it
from the Launcher instead of running `ProjectWingmanAP.exe` from a command
prompt.

When a Project Wingman slot is opened from a room page, the Launcher can also
pass the `archipelago://` URI to the Project Wingman Client component.

Alternatively, copy the `.apworld` file into the Archipelago install's
`custom_worlds` directory.

The AP world source is available in
[`apworld/project_wingman`](apworld/project_wingman).

## 2. Create a Project Wingman YAML

Use the Archipelago Options Creator or create a YAML in the Archipelago
`Players` directory.

A minimal YAML is:

```yaml
name: Player
game: Project Wingman

Project Wingman:
  mission_order: normal
  aircraft_unlock_mode: normal
  include_unreleased_planes: false
  randomize_aircraft_performance: false
  randomize_loadouts: false
  randomize_weapon_stats: false
  randomize_options_per_slot: false
  weapon_variants: 1
  balanced_wingman_compatibility: false
```

Available mission-order choices are `normal` and `shuffled`.

Available aircraft-unlock choices are `normal`, `mission`, and `randomized`.

The AP world defines 21 campaign mission completion locations and mission
access items. Its YAML options affect AP generation and are sent to the
native client as slot data. The client writes those settings and the
Archipelago seed to `project_wingman_seed.json`. The seed adapter uses that
file to run the standalone randomizer with the same seed and options.

## 3. Generate and host the multiworld

1. Put the YAML in the Archipelago `Players` directory.
2. Open the Archipelago Launcher and run **Generate**.
3. Use **Host** to host the generated `.archipelago` file, or upload it to the
   room host used for your multiworld.

For a local server, the default Archipelago port is `38281`.

The client server address uses:

- No server password:
  `archipelago://Player@localhost:38281`
- With a server password:
  `archipelago://Player:password@localhost:38281`

Replace `Player` with the YAML slot name and replace `localhost` with the
server host.

## 4. Create a synchronized Project Wingman DTP patch

The AP world does not generate a Project Wingman `.dtp` file.

1. Generate and host the Archipelago room.
2. Connect the native client to the room so it receives slot data.
3. Run the seed adapter with the standalone randomizer source.

The client writes this file after receiving slot data:

```text
%USERPROFILE%\.project-wingman-ap\project_wingman_seed.json
```

Run the adapter:

```cmd
tools\ProjectWingmanRandomizerSeedAdapter.cmd ^
  --randomizer-source "C:\path\to\PWRandomizer.py" ^
  --game-install "C:\Steam\steamapps\common\Project Wingman"
```

You can also double-click `ProjectWingmanRandomizerSeedAdapter.cmd` with no
arguments. It opens an interactive command shell and prompts for the seed
file, randomizer source, and Project Wingman install directory.

The adapter:

- Reads the Archipelago seed and YAML options from the seed file.
- Uses the same seed to produce the same shuffled mission order.
- Applies the YAML settings to the standalone randomizer.
- Writes `pw-randomizer.dtp` into the Project Wingman `~mods` directory.

The adapter requires Python 3 and the standalone randomizer source
dependencies, including Pillow. The client itself remains standalone and
does not require Python.

## 5. Run [Project Sicario](https://github.com/agc93/project-sicario)

The supplied local executable is:

```text
C:\Users\cwitt\Downloads\PSM - Project Sicario Merger-270-0-2-0-1631285656\ProjectSicario.exe
```

The bridge uses this executable automatically when it exists. No download
or setup command is required.

Run the bridge with the DTP generated by the standalone randomizer:

```cmd
tools\ProjectWingmanAPBridge.cmd ^
  -PresetPath "C:\path\to\pw-randomizer.dtp"
```

For a different Project Sicario executable, pass `-ProjectSicarioExe`:

```cmd
tools\ProjectWingmanAPBridge.cmd ^
  -PresetPath "C:\path\to\pw-randomizer.dtp" ^
  -ProjectSicarioExe "C:\path\to\ProjectSicario.exe"
```

The bridge:

1. Invokes Project Sicario's `build --run`.
2. Merges the DTP preset.
3. Installs the merged mod.
4. Launches Project Wingman.

If the game install is not detected, specify it:

```cmd
tools\ProjectWingmanAPBridge.cmd ^
  -PresetPath "C:\path\to\pw-randomizer.dtp" ^
  -GameInstallPath "C:\Steam\steamapps\common\Project Wingman"
```

Project Sicario does not attach to the game process or communicate with
Archipelago.

## 6. Back up and select the Project Wingman save

Before running the client, back up the campaign save file.

The normal save directory is:

```text
%LOCALAPPDATA%\ProjectWingman\Saved\SaveGames
```

The save file is a UE4 GVAS `.sav` file, for example:

```text
Campaign NG+ 0%.sav
```

You can start the client without arguments and enter the server, slot,
optional password, and save path at the prompts:

```cmd
client\ProjectWingmanAP.cmd
```

The Launcher component opens the same client. It extracts the bundled
`ProjectWingmanAP.exe` from the installed AP world and starts it in a separate
console window.

For predictable operation, pass the save path explicitly:

```cmd
client\ProjectWingmanAP.cmd ^
  --server "archipelago://Player:password@host:38281" ^
  --save-path "C:\Users\YourName\AppData\Local\ProjectWingman\Saved\SaveGames\Campaign NG+ 0%.sav"
```

If `--save-path` is omitted, the client searches:

1. `%LOCALAPPDATA%\ProjectWingman\Saved\SaveGames`
2. The current directory

Use `--save-dir` to search a different directory.

The client stores local state at:

```text
%USERPROFILE%\.project-wingman-ap\client-state.json
```

Use `--state-file` to choose another state file.

## 7. Start the client and play

Start the client before or after starting Project Wingman. The client polls
the save file and reconnects automatically.

When the save contains a mission unlock token, the client sends the matching
Archipelago location check. The 21 mission checks are:

- `mission_01`
- `mission_02`
- `mission_03`
- `mission_04`
- `mission_05`
- `mission_06`
- `mission_07`
- `mission_08`
- `mission_09`
- `mission_10`
- `mission_11`
- `mission_13`
- `mission_14`
- `mission_15`
- `mission_16`
- `mission_16.2`
- `mission_17`
- `mission_18`
- `mission_19`
- `mission_20`
- `mission_22`

The client also receives mission-access items and adds their mission tokens
to the save's `UnlockVars` array.

Received items are not applied to the running game's in-memory state. After
the client writes a received item, close Project Wingman and reload the save
to make the unlock active.

## Current limitations

- The client does not attach to or inspect the running game process.
- The client only reads and writes the GVAS save file.
- Received mission items are applied when the save is reloaded; they are not
  injected into live game memory.
- The seed adapter requires the standalone randomizer source and Python 3.
- The AP world does not generate a DTP patch.
- Project Sicario does not provide runtime Archipelago communication.
- The client currently maps mission-access items only; it does not apply
  aircraft unlocks or randomizer settings.

## Troubleshooting

### The client cannot find the save

Pass `--save-path` with the full `.sav` path. Confirm that the file exists in
the Project Wingman save directory.

### Connection refused

Check:

- The server host and port
- The YAML slot name
- The server password
- Whether the server is still running

Use `archipelago://SlotName@host:38281` when there is no server password.

### A mission check is not sent

Confirm that:

- The client is connected
- The save file has been updated after the mission
- The save path is the one Project Wingman is using
- The client is not using stale state

To reset local client state, stop the client and use a new `--state-file`
path. The server will resend received items and the client will resync checks.

### A received unlock is not active

Close Project Wingman, let the client update the save, and reload the save.
The client cannot change a loaded game's in-memory campaign state.

### Project Sicario is not found

Pass `-ProjectSicarioExe` to the bridge if the supplied local executable is
not detected:

```cmd
tools\ProjectWingmanAPBridge.cmd ^
  -PresetPath "C:\path\to\pw-randomizer.dtp" ^
  -ProjectSicarioExe "C:\path\to\ProjectSicario.exe"
```

### The DTP patch does not apply

Confirm that:

- The DTP was generated by the standalone randomizer
- The game install path is correct
- Project Sicario completed without errors
- Project Wingman was started after the merge

## More information

- [Native client documentation](client/README.md)
- [Native client source and build instructions](client/native/README.md)
- [Project Sicario bridge documentation](tools/README.md)
- [Standalone randomizer seed adapter](tools/ProjectWingmanRandomizerSeedAdapter.py)
- [Project Wingman AP world source](apworld/project_wingman)
- [Standalone Project Wingman Randomizer](https://github.com/FalconLuma/Project-Wingman-Randomizer)
- [Project Sicario](https://github.com/agc93/project-sicario)
