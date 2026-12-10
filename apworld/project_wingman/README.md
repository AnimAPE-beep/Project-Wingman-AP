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
does not patch the game or connect to an Archipelago server. A separate
Project Wingman client/mod adapter is required to send mission checks,
receive mission-access items, and apply the generated DTP settings.

The repository's `tools\ProjectWingmanAPBridge.ps1` script invokes
Project Sicario to merge a DTP preset and launch Project Wingman. This is
not process attachment: Project Sicario is a file-merging and game-launch
tool, and it does not provide runtime Archipelago communication.
