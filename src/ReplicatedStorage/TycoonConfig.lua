--[[
	TycoonConfig (ModuleScript)
	Place inside ReplicatedStorage.

	Shared configuration for the tycoon system.
	Edit the values here to customise your tycoon without touching any other script.
]]

local TycoonConfig = {}

-- Starting cash when a player joins for the first time
TycoonConfig.StartingCash = 100

-- Dropper settings
TycoonConfig.DropInterval = 2        -- seconds between drops
TycoonConfig.DropValueBase = 5       -- base cash value of each dropped part
TycoonConfig.DropLifetime = 30       -- seconds before an uncollected drop despawns
TycoonConfig.DropColor = Color3.fromRGB(0, 200, 50) -- colour of dropped parts

-- Collector settings
TycoonConfig.CollectorTransparency = 0.5

-- Tycoon button (purchase pad) settings
TycoonConfig.ButtonColor = Color3.fromRGB(50, 200, 50)       -- available
TycoonConfig.ButtonPurchasedColor = Color3.fromRGB(200, 50, 50) -- already bought

-- GUI settings
TycoonConfig.GuiUpdateInterval = 0.25 -- seconds between GUI cash updates

return TycoonConfig
