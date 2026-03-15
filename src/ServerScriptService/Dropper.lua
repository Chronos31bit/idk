--[[
	Dropper (Script)
	Place inside ServerScriptService.

	Manages dropper parts inside each tycoon.  A "Dropper" is any BasePart
	located in a tycoon's Purchases folder (or top-level) that has the
	attribute "IsDropper" set to true.

	WORKSPACE SETUP (expected attributes on a Dropper part):
	  IsDropper  = true    (boolean)
	  DropValue  = <number> (optional, overrides TycoonConfig.DropValueBase)

	Each dropper spawns a small part at its position every DropInterval seconds.
	Dropped parts are tagged with "DropValue" and "OwnerUserId" attributes
	so the Collector script can award cash to the correct player.
]]

local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local Debris = game:GetService("Debris")

local TycoonConfig = require(ReplicatedStorage:WaitForChild("TycoonConfig"))

---------------------------------------------------------------------------
-- Helpers
---------------------------------------------------------------------------

local function getTycoonOwnerUserId(tycoon)
	return tycoon:GetAttribute("Owner") -- set by TycoonManager
end

local function createDrop(dropper, tycoon)
	local ownerUserId = getTycoonOwnerUserId(tycoon)
	if not ownerUserId then
		return -- no owner, don't drop
	end

	local drop = Instance.new("Part")
	drop.Name = "TycoonDrop"
	drop.Size = Vector3.new(1, 1, 1)
	drop.Shape = Enum.PartType.Ball
	drop.Color = TycoonConfig.DropColor
	drop.Material = Enum.Material.SmoothPlastic
	drop.Anchored = false
	drop.CanCollide = true
	drop.Position = dropper.Position - Vector3.new(0, dropper.Size.Y / 2 + 0.5, 0)

	local dropValue = dropper:GetAttribute("DropValue") or TycoonConfig.DropValueBase
	drop:SetAttribute("DropValue", dropValue)
	drop:SetAttribute("OwnerUserId", ownerUserId)

	drop.Parent = workspace
	Debris:AddItem(drop, TycoonConfig.DropLifetime)
end

---------------------------------------------------------------------------
-- Start dropper loops for all droppers inside a tycoon
---------------------------------------------------------------------------

local function startDropperLoop(dropper, tycoon)
	task.spawn(function()
		while dropper and dropper.Parent do
			-- Only drop while the part is visible (purchased)
			if dropper.Transparency < 1 and getTycoonOwnerUserId(tycoon) then
				createDrop(dropper, tycoon)
			end
			task.wait(TycoonConfig.DropInterval)
		end
	end)
end

local function scanForDroppers(tycoon)
	for _, desc in ipairs(tycoon:GetDescendants()) do
		if desc:IsA("BasePart") and desc:GetAttribute("IsDropper") then
			startDropperLoop(desc, tycoon)
		end
	end

	-- Also listen for newly added descendants (models revealed after purchase)
	tycoon.DescendantAdded:Connect(function(desc)
		if desc:IsA("BasePart") and desc:GetAttribute("IsDropper") then
			startDropperLoop(desc, tycoon)
		end
	end)
end

---------------------------------------------------------------------------
-- Initialise
---------------------------------------------------------------------------

local tycoonsFolder = workspace:WaitForChild("Tycoons", 10)
if tycoonsFolder then
	for _, tycoon in ipairs(tycoonsFolder:GetChildren()) do
		scanForDroppers(tycoon)
	end
	tycoonsFolder.ChildAdded:Connect(scanForDroppers)
end
