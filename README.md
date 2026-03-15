# Roblox Tycoon Scripts

A modular set of Lua scripts for building a tycoon game in Roblox Studio.

## Scripts Overview

| Script | Type | Location | Purpose |
|--------|------|----------|---------|
| `TycoonConfig` | ModuleScript | `ReplicatedStorage` | Shared settings (cash, timings, colours) |
| `Leaderboard` | Script | `ServerScriptService` | Creates `leaderstats` with a `Cash` value for each player |
| `TycoonManager` | Script | `ServerScriptService` | Tycoon claiming, button purchases, and ownership cleanup |
| `Dropper` | Script | `ServerScriptService` | Spawns collectible drop parts from dropper objects |
| `Collector` | Script | `ServerScriptService` | Detects drops touching a collector and awards cash |
| `TycoonGui` | LocalScript | `StarterGui` | Displays the player's cash on screen |

## Workspace Setup

Create the following hierarchy inside **Workspace**:

```
Workspace
└── Tycoons (Folder)
     └── Tycoon1 (Model)
          ├── ClaimPad (Part) — player steps on this to claim the tycoon
          ├── Buttons (Folder)
          │    └── BuyDropper (Part)
          │         ├── Attribute "Price" = 100 (number)
          │         └── Attribute "UnlockModel" = "BasicDropper" (string)
          └── Purchases (Folder)
               └── BasicDropper (Model)
                    ├── DropperPart (Part)
                    │    └── Attribute "IsDropper" = true (boolean)
                    │    └── Attribute "DropValue" = 10 (number, optional)
                    └── CollectorPart (Part)
                         └── Attribute "IsCollector" = true (boolean)
```

You can duplicate the `Tycoon1` model to create `Tycoon2`, `Tycoon3`, etc. for
multiple players.

## Installation

1. Open your place in **Roblox Studio**.
2. Create a **ModuleScript** named `TycoonConfig` inside `ReplicatedStorage` and
   paste the contents of `src/ReplicatedStorage/TycoonConfig.lua`.
3. Create **Scripts** named `Leaderboard`, `TycoonManager`, `Dropper`, and
   `Collector` inside `ServerScriptService` and paste the matching files from
   `src/ServerScriptService/`.
4. Create a **LocalScript** named `TycoonGui` inside `StarterGui` and paste the
   contents of `src/StarterGui/TycoonGui.lua`.
5. Build the workspace hierarchy described above (Tycoons folder, claim pads,
   buttons, purchases with dropper/collector parts and their attributes).
6. Press **Play** to test.

## Customisation

All tuneable values live in `src/ReplicatedStorage/TycoonConfig.lua`:

- `StartingCash` — cash every new player starts with.
- `DropInterval` — seconds between each drop from a dropper.
- `DropValueBase` — default cash value per drop (can be overridden per dropper).
- `DropLifetime` — seconds before an uncollected drop despawns.
- `DropColor` — colour of dropped parts.
- `ButtonColor` / `ButtonPurchasedColor` — colours for purchase pads.
- `GuiUpdateInterval` — how often the HUD refreshes.

## How It Works

1. A player steps on a **ClaimPad** to own a tycoon.
2. The player steps on **Buttons** to spend cash and reveal models.
3. Revealed **Dropper** parts spawn collectible balls periodically.
4. Balls roll into a **Collector** which destroys them and adds cash.
5. The on-screen **GUI** shows the player's current balance.
6. When a player leaves, their tycoon is released for the next player.