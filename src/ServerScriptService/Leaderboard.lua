--[[
	Leaderboard (Script)
	Place inside ServerScriptService.

	Creates a "leaderstats" folder for every player that joins, giving them
	a "Cash" IntValue initialised from TycoonConfig.StartingCash.
]]

local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")

local TycoonConfig = require(ReplicatedStorage:WaitForChild("TycoonConfig"))

local function onPlayerAdded(player)
	local leaderstats = Instance.new("Folder")
	leaderstats.Name = "leaderstats"
	leaderstats.Parent = player

	local cash = Instance.new("IntValue")
	cash.Name = "Cash"
	cash.Value = TycoonConfig.StartingCash
	cash.Parent = leaderstats
end

Players.PlayerAdded:Connect(onPlayerAdded)

-- Handle players that joined before this script ran
for _, player in ipairs(Players:GetPlayers()) do
	task.spawn(onPlayerAdded, player)
end
