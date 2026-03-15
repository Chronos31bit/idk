--[[
	TycoonGui (LocalScript)
	Place inside StarterGui.

	Displays the player's current cash in a simple on-screen label that
	updates periodically.
]]

local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")

local TycoonConfig = require(ReplicatedStorage:WaitForChild("TycoonConfig"))
local player = Players.LocalPlayer

---------------------------------------------------------------------------
-- Build the GUI
---------------------------------------------------------------------------

local screenGui = Instance.new("ScreenGui")
screenGui.Name = "TycoonHUD"
screenGui.ResetOnSpawn = false
screenGui.Parent = player:WaitForChild("PlayerGui")

local frame = Instance.new("Frame")
frame.Name = "CashFrame"
frame.Size = UDim2.new(0, 220, 0, 50)
frame.Position = UDim2.new(1, -230, 0, 10)
frame.BackgroundColor3 = Color3.fromRGB(30, 30, 30)
frame.BackgroundTransparency = 0.3
frame.BorderSizePixel = 0
frame.Parent = screenGui

local corner = Instance.new("UICorner")
corner.CornerRadius = UDim.new(0, 8)
corner.Parent = frame

local cashLabel = Instance.new("TextLabel")
cashLabel.Name = "CashLabel"
cashLabel.Size = UDim2.new(1, -10, 1, 0)
cashLabel.Position = UDim2.new(0, 10, 0, 0)
cashLabel.BackgroundTransparency = 1
cashLabel.Font = Enum.Font.GothamBold
cashLabel.TextSize = 22
cashLabel.TextColor3 = Color3.fromRGB(85, 255, 85)
cashLabel.TextXAlignment = Enum.TextXAlignment.Left
cashLabel.Text = "Cash: $0"
cashLabel.Parent = frame

---------------------------------------------------------------------------
-- Update loop
---------------------------------------------------------------------------

local function formatCash(amount)
	-- Add thousands separators for readability
	local formatted = tostring(amount)
	local k
	repeat
		formatted, k = formatted:gsub("^(-?%d+)(%d%d%d)", "%1,%2")
	until k == 0
	return formatted
end

local function update()
	local leaderstats = player:FindFirstChild("leaderstats")
	if leaderstats then
		local cash = leaderstats:FindFirstChild("Cash")
		if cash then
			cashLabel.Text = "Cash: $" .. formatCash(cash.Value)
		end
	end
end

while true do
	update()
	task.wait(TycoonConfig.GuiUpdateInterval)
end
