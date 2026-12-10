# Project Wingman AP World

This is a generator-only Archipelago world based on the standalone
Project Wingman Randomizer's campaign and settings model.

It provides:

- 21 campaign mission completion locations.
- Mission-access progression items for C02 through C22.
- Normal or randomized mission order.
- Slot data for aircraft unlock mode, unreleased planes, performance,
  loadouts, weapon stats, options per slot, weapon variants, and Balanced
  Wingman compatibility.

The standalone randomizer emits a Project Sicario DTP patch. This AP world
does not patch the game or connect to an Archipelago server. The bundled
Project Wingman Client sends mission checks and receives mission-access
items; it does not apply the generated DTP settings.

The AP world registers a `Project Wingman Client` component in the
Archipelago Launcher. The component extracts and launches the bundled
standalone `ProjectWingmanAP.exe`. Clicking a Project Wingman slot on a room
page can pass its `archipelago://` URI to the client. The client writes the
room seed and YAML settings to `project_wingman_seed.json` for the standalone
randomizer seed adapter.

The repository's `tools\ProjectWingmanAPBridge.ps1` script invokes
Project Sicario to merge a DTP preset and launch Project Wingman. This is
not process attachment: Project Sicario is a file-merging and game-launch
tool, and it does not provide runtime Archipelago communication.
