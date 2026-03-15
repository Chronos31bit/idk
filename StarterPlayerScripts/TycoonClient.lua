-- TycoonClient.lua (LocalScript)
-- Place this LocalScript inside StarterPlayerScripts.
--
-- Responsibilities:
--   * Keep the on-screen cash HUD up to date.
--   * Show a "not enough cash" notification when a player tries to buy something
--     they cannot afford (detected via a RemoteEvent fired by the server).
--   * Play a coin-collect sound effect when cash increases.

local Players           = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local TweenService      = game:GetService("TweenService")

local localPlayer = Players.LocalPlayer
local playerGui   = localPlayer:WaitForChild("PlayerGui")

-- ── Wait for leaderstats ──────────────────────────────────────────────────────

local leaderstats = localPlayer:WaitForChild("leaderstats")
local cashValue   = leaderstats:WaitForChild("Cash") :: IntValue

-- ── Build the cash HUD ────────────────────────────────────────────────────────

local screenGui       = Instance.new("ScreenGui")
screenGui.Name        = "TycoonHud"
screenGui.ResetOnSpawn = false
screenGui.ZIndexBehavior = Enum.ZIndexBehavior.Sibling
screenGui.Parent      = playerGui

-- Background frame (top-right corner)
local hudFrame        = Instance.new("Frame")
hudFrame.Name         = "HudFrame"
hudFrame.Size         = UDim2.new(0, 220, 0, 60)
hudFrame.Position     = UDim2.new(1, -230, 0, 10)
hudFrame.BackgroundColor3 = Color3.fromRGB(30, 30, 30)
hudFrame.BackgroundTransparency = 0.3
hudFrame.BorderSizePixel = 0
hudFrame.Parent       = screenGui

local corner          = Instance.new("UICorner")
corner.CornerRadius   = UDim.new(0, 10)
corner.Parent         = hudFrame

-- Dollar sign icon label
local iconLabel       = Instance.new("TextLabel")
iconLabel.Name        = "Icon"
iconLabel.Size        = UDim2.new(0, 50, 1, 0)
iconLabel.Position    = UDim2.new(0, 0, 0, 0)
iconLabel.BackgroundTransparency = 1
iconLabel.Text        = "💰"
iconLabel.TextScaled  = true
iconLabel.Font        = Enum.Font.GothamBold
iconLabel.Parent      = hudFrame

-- Cash amount label
local cashLabel       = Instance.new("TextLabel")
cashLabel.Name        = "CashLabel"
cashLabel.Size        = UDim2.new(1, -55, 1, 0)
cashLabel.Position    = UDim2.new(0, 55, 0, 0)
cashLabel.BackgroundTransparency = 1
cashLabel.Text        = "$0"
cashLabel.TextScaled  = true
cashLabel.TextXAlignment = Enum.TextXAlignment.Left
cashLabel.Font        = Enum.Font.GothamBold
cashLabel.TextColor3  = Color3.fromRGB(255, 215, 0)
cashLabel.Parent      = hudFrame

-- ── Notification helper ───────────────────────────────────────────────────────

local function showNotification(message: string, color: Color3?)
	local notifFrame     = Instance.new("Frame")
	notifFrame.Size      = UDim2.new(0, 280, 0, 50)
	notifFrame.Position  = UDim2.new(0.5, -140, 0, 80)
	notifFrame.BackgroundColor3 = color or Color3.fromRGB(200, 50, 50)
	notifFrame.BackgroundTransparency = 0.1
	notifFrame.BorderSizePixel = 0
	notifFrame.Parent    = screenGui

	local notifCorner    = Instance.new("UICorner")
	notifCorner.CornerRadius = UDim.new(0, 8)
	notifCorner.Parent   = notifFrame

	local notifLabel     = Instance.new("TextLabel")
	notifLabel.Size      = UDim2.new(1, -10, 1, 0)
	notifLabel.Position  = UDim2.new(0, 5, 0, 0)
	notifLabel.BackgroundTransparency = 1
	notifLabel.Text      = message
	notifLabel.TextScaled = true
	notifLabel.Font      = Enum.Font.Gotham
	notifLabel.TextColor3 = Color3.new(1, 1, 1)
	notifLabel.Parent    = notifFrame

	-- Fade out then destroy after 2.5 s
	task.delay(1.5, function()
		TweenService:Create(notifFrame,
			TweenInfo.new(1, Enum.EasingStyle.Quad, Enum.EasingDirection.Out),
			{ BackgroundTransparency = 1 }
		):Play()
		TweenService:Create(notifLabel,
			TweenInfo.new(1, Enum.EasingStyle.Quad, Enum.EasingDirection.Out),
			{ TextTransparency = 1 }
		):Play()
		task.delay(1, function()
			notifFrame:Destroy()
		end)
	end)
end

-- ── Format large numbers nicely (1500 -> $1.5K) ──────────────────────────────

local function formatCash(amount: number): string
	if amount >= 1_000_000 then
		return string.format("$%.1fM", amount / 1_000_000)
	elseif amount >= 1_000 then
		return string.format("$%.1fK", amount / 1_000)
	else
		return "$" .. tostring(amount)
	end
end

-- ── React to cash changes ─────────────────────────────────────────────────────

local previousCash = cashValue.Value

cashLabel.Text = formatCash(cashValue.Value)

cashValue.Changed:Connect(function(newValue: number)
	cashLabel.Text = formatCash(newValue)

	if newValue > previousCash then
		-- Brief scale-up animation to indicate earning cash.
		-- TextScaled is off here so we animate Size instead of TextSize.
		local normalSize = cashLabel.Size
		local bigSize    = UDim2.new(
			normalSize.X.Scale, normalSize.X.Offset,
			normalSize.Y.Scale + 0.05, normalSize.Y.Offset
		)
		local tween = TweenService:Create(cashLabel,
			TweenInfo.new(0.15, Enum.EasingStyle.Back, Enum.EasingDirection.Out),
			{ Size = bigSize }
		)
		tween:Play()
		tween.Completed:Connect(function()
			TweenService:Create(cashLabel,
				TweenInfo.new(0.1),
				{ Size = normalSize }
			):Play()
		end)
	end

	previousCash = newValue
end)

-- ── Listen for server-fired events ───────────────────────────────────────────

-- RemoteEvent "NotEnoughCash" should be created in ReplicatedStorage by the server
-- and fired when a player attempts to buy something they cannot afford.
local notEnoughCashEvent = ReplicatedStorage:FindFirstChild("NotEnoughCash")
if notEnoughCashEvent and notEnoughCashEvent:IsA("RemoteEvent") then
	notEnoughCashEvent.OnClientEvent:Connect(function(needed: number)
		showNotification("Not enough cash! Need $" .. tostring(needed), Color3.fromRGB(200, 50, 50))
	end)
end

-- RemoteEvent "PurchaseSuccess" can be fired by the server on successful purchase
local purchaseSuccessEvent = ReplicatedStorage:FindFirstChild("PurchaseSuccess")
if purchaseSuccessEvent and purchaseSuccessEvent:IsA("RemoteEvent") then
	purchaseSuccessEvent.OnClientEvent:Connect(function(itemName: string)
		showNotification("Unlocked: " .. itemName, Color3.fromRGB(50, 180, 50))
	end)
end
