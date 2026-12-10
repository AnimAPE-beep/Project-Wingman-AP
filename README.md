# Project Wingman Archipelago

This repository contains:

- [`apworld/project_wingman`](apworld/project_wingman): generator-only
  Archipelago world source.
- [`apworld/project_wingman.apworld`](apworld/project_wingman.apworld):
  packaged AP world.
- [`client`](client): save-file-backed Archipelago client that sends Project
  Wingman mission completion checks.
- [`tools`](tools): Project Sicario setup and DTP merge/launch bridge.

## Check client

Install Python dependencies:

```powershell
powershell -ExecutionPolicy Bypass -File client\setup.ps1
```

Run the client:

```cmd
client\ProjectWingmanClient.cmd ^
  --server "archipelago://Player:password@host:38281" ^
  --save-path "C:\path\to\Campaign NG+ 0%.sav"
```

The client reads the UE4 GVAS save file's `UnlockVars` array and sends mission
completion locations to Archipelago. It also receives mission-access items
and writes their unlock tokens to the save. It does not attach to or inspect
the running Project Wingman process.

## Project Sicario bridge

The tools directory downloads Project Sicario, merges a standalone
randomizer `.dtp` preset, and launches Project Wingman. Project Sicario does
not provide runtime Archipelago communication.

See [`client/README.md`](client/README.md) and [`tools/README.md`](tools/README.md)
for details.
