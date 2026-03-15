# Roblox Tycoon

A fully-featured Roblox Tycoon starter kit written in Lua.

## Features

| Feature | Description |
|---|---|
| **Claim Pads** | Players step on a green pad to claim their own tycoon plot |
| **Droppers** | Parts that automatically spawn money bricks on a timer |
| **Collector** | A BasePart players walk over to pick up money bricks |
| **Purchase Buttons** | Touch-activated buttons that spend cash to unlock upgrades |
| **Persistent Data** | Cash is saved per-player via `DataStoreService` with auto-retry |
| **Cash HUD** | On-screen UI showing the player's current balance (updates live) |
| **Welcome Screen** | Intro panel shown on first join |
| **Help Panel** | Toggleable controls guide (❓ button in the corner) |

---

## File Structure

```
ServerScriptService/
  TycoonManager.lua   – Server: claim pads, droppers, collectors, purchase buttons
  DataManager.lua     – Server: leaderstats, DataStore save/load, auto-save

StarterPlayerScripts/
  TycoonClient.lua    – Client: cash HUD, notifications, sound feedback

StarterGui/
  TycoonGui.lua       – Client: welcome screen, help/controls panel
```

---

## Setup Instructions

### 1. Create the World Layout

In `Workspace`, create a **Folder** named `Tycoons`.  
Inside it, add one or more **Model** objects – each is one player's plot.

### 2. Required parts inside each Tycoon model

| Instance | Type | Purpose |
|---|---|---|
| `ClaimPad` | `BasePart` | Players step here to claim the plot |
| `Collector` | `BasePart` | Players walk over this to collect cash |
| `SpawnLocation` | `SpawnLocation` *(optional)* | Where the player spawns after claiming |

### 3. Droppers folder

Create a **Folder** named `Droppers` inside the tycoon model.  
Each child of `Droppers` is a dropper and must contain:

| Instance | Type | Description |
|---|---|---|
| `Drop` | `BasePart` | The part above which money bricks spawn |
| `Value` | `IntValue` | How much each dropped brick is worth |

### 4. Purchase Buttons folder

Create a **Folder** named `Purchases` inside the tycoon model.  
Each child (or any descendant `BasePart`) acts as a buy button and must have:

| Instance | Type | Description |
|---|---|---|
| `Unlocks` | `StringValue` | Name of the model/part inside the tycoon to reveal on purchase |
| `Price` | `IntValue` | Cost in Cash |

Parts to be unlocked should start with all `BasePart` `Transparency = 1` and `CanCollide = false`, with an optional `BoolValue` named `Locked` set to `true`.

### 5. Place the scripts

Copy each script into the service shown in the file structure above:

- `TycoonManager.lua` and `DataManager.lua` → `ServerScriptService` (as **Script**)
- `TycoonClient.lua` → `StarterPlayerScripts` (as **LocalScript**)
- `TycoonGui.lua` → `StarterGui` (as **LocalScript**)

### 6. (Optional) RemoteEvents

The client listens for two optional `RemoteEvent` objects in `ReplicatedStorage`:

| Event | When to fire | Argument |
|---|---|---|
| `NotEnoughCash` | Player can't afford a purchase | `number` – price needed |
| `PurchaseSuccess` | Player successfully buys an item | `string` – item name |

---

## Configuration

All tuneable constants are at the top of each script:

| Script | Constant | Default | Meaning |
|---|---|---|---|
| `TycoonManager` | `DROP_INTERVAL` | `5` | Seconds between dropper cycles |
| `DataManager` | `DEFAULT_CASH` | `0` | Starting cash for new players |
| `DataManager` | `AUTO_SAVE_INTERVAL` | `60` | Seconds between auto-saves |
