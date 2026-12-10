# Project Wingman Archipelago

This repository contains:

- [`apworld/project_wingman`](apworld/project_wingman): generator-only
  Archipelago world source.
- [`apworld/project_wingman.apworld`](apworld/project_wingman.apworld):
  packaged AP world.
- [`client`](client): standalone Windows Archipelago client that sends
mission checks and receives mission-access items.
- [`tools`](tools): Project Sicario setup and DTP merge/launch bridge.

## Run the client

```powershell
client\ProjectWingmanAP.cmd ^
  --server "archipelago://Player:password@host:38281" ^
  --save-path "C:\path\to\Campaign NG+ 0%.sav"
```

The standalone client reads the UE4 GVAS save file's `UnlockVars` array,
sends mission completion locations to Archipelago, receives mission-access
items, and writes their unlock tokens to the save. It does not require Python
or a separate .NET runtime.

## Project Sicario bridge

The tools directory downloads Project Sicario, merges a standalone
randomizer `.dtp` preset, and launches Project Wingman. Project Sicario does
not provide runtime Archipelago communication.

See [`client/README.md`](client/README.md) and [`tools/README.md`](tools/README.md)
for details.
