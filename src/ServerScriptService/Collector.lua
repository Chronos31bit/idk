--[[
	Collector (Script)
	Place inside ServerScriptService.

	Detects when a "TycoonDrop" part touches a Collector part and awards
	cash to the owning player.

	A "Collector" is any BasePart inside a tycoon that has the attribute
	"IsCollector" set to true.
]]

local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")

local TycoonConfig = require(ReplicatedStorage:WaitForChild("TycoonConfig"))

---------------------------------------------------------------------------
-- Helpers
---------------------------------------------------------------------------

local function getPlayerByUserId(userId)
	for _, player in ipairs(Players:GetPlayers()) do
		if player.UserId == userId then
			return player
		end
	end
	return nil
end

local function awardCash(player, amount)
	local leaderstats = player:FindFirstChild("leaderstats")
	if not leaderstats then
		return
	end
	local cash = leaderstats:FindFirstChild("Cash")
	if cash then
		cash.Value = cash.Value + amount
	end
end

---------------------------------------------------------------------------
-- Collector setup
---------------------------------------------------------------------------

local function setupCollector(collector)
	collector.Transparency = TycoonConfig.CollectorTransparency

	collector.Touched:Connect(function(hit)
		if hit.Name ~= "TycoonDrop" then
			return
		end

		local dropValue = hit:GetAttribute("DropValue")
		local ownerUserId = hit:GetAttribute("OwnerUserId")
		if not dropValue or not ownerUserId then
			return
		end

		-- Prevent double-collection
		if hit:GetAttribute("Collected") then
			return
		end
		hit:SetAttribute("Collected", true)

		local player = getPlayerByUserId(ownerUserId)
		if player then
			awardCash(player, dropValue)
		end

		hit:Destroy()
	end)
end

---------------------------------------------------------------------------
-- Scan tycoons for collector parts
---------------------------------------------------------------------------

local function scanForCollectors(tycoon)
	for _, desc in ipairs(tycoon:GetDescendants()) do
		if desc:IsA("BasePart") and desc:GetAttribute("IsCollector") then
			setupCollector(desc)
		end
	end

	tycoon.DescendantAdded:Connect(function(desc)
		if desc:IsA("BasePart") and desc:GetAttribute("IsCollector") then
			setupCollector(desc)
		end
	end)
end

---------------------------------------------------------------------------
-- Initialise
---------------------------------------------------------------------------

local tycoonsFolder = workspace:WaitForChild("Tycoons", 10)
if tycoonsFolder then
	for _, tycoon in ipairs(tycoonsFolder:GetChildren()) do
		scanForCollectors(tycoon)
	end
	tycoonsFolder.ChildAdded:Connect(scanForCollectors)
end
