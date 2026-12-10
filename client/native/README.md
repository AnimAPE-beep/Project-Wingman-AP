# Native Project Wingman Archipelago client

This directory contains the C# source for the standalone Windows client.
The published `ProjectWingmanAP.exe` is self-contained and does not require
Python, pip, or a separate .NET runtime.

## Build

Requires the .NET 8 SDK:

```powershell
dotnet publish .\client\native\ProjectWingmanAP.csproj `
  -c Release -r win-x64 --self-contained true `
  -p:PublishSingleFile=true `
  -p:IncludeNativeLibrariesForSelfExtract=true `
  -p:EnableCompressionInSingleFile=true `
  -o .\client\publish
```

The output is a single `ProjectWingmanAP.exe`.

## Test

```powershell
dotnet run --project .\client\native\tests\ProjectWingmanAP.Tests.csproj -- `
  "C:\path\to\Campaign NG+ 0%.sav"
```

The client writes `project_wingman_seed.json` to
`%USERPROFILE%\.project-wingman-ap` after it receives slot data. Use
`--seed-file` to choose another path.
