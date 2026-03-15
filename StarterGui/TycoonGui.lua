-- TycoonGui.lua (LocalScript)
-- Place this LocalScript inside StarterGui (or StarterPlayerScripts).
--
-- Responsibilities:
--   * Display a "Welcome" screen when the player first joins.
--   * Show a controls / help panel that the player can toggle.

local Players    = game:GetService("Players")
local TweenService = game:GetService("TweenService")

local localPlayer = Players.LocalPlayer
local playerGui   = localPlayer:WaitForChild("PlayerGui")

-- ── Shared UI helpers ──────────────────────────────────────────────────────────

local function makeCorner(parent: Instance, radius: number)
	local c     = Instance.new("UICorner")
	c.CornerRadius = UDim.new(0, radius)
	c.Parent    = parent
	return c
end

local function makeLabel(parent: Instance, text: string, textSize: number, bold: boolean): TextLabel
	local lbl             = Instance.new("TextLabel")
	lbl.Size              = UDim2.new(1, 0, 0, textSize + 8)
	lbl.BackgroundTransparency = 1
	lbl.Text              = text
	lbl.TextSize          = textSize
	lbl.Font              = bold and Enum.Font.GothamBold or Enum.Font.Gotham
	lbl.TextColor3        = Color3.new(1, 1, 1)
	lbl.TextXAlignment    = Enum.TextXAlignment.Center
	lbl.Parent            = parent
	return lbl
end

-- ── Welcome screen ─────────────────────────────────────────────────────────────

local welcomeGui        = Instance.new("ScreenGui")
welcomeGui.Name         = "WelcomeGui"
welcomeGui.ResetOnSpawn = false
welcomeGui.Parent       = playerGui

local overlay           = Instance.new("Frame")
overlay.Size            = UDim2.new(1, 0, 1, 0)
overlay.BackgroundColor3 = Color3.fromRGB(0, 0, 0)
overlay.BackgroundTransparency = 0
overlay.BorderSizePixel = 0
overlay.Parent          = welcomeGui

local welcomeFrame      = Instance.new("Frame")
welcomeFrame.Size       = UDim2.new(0, 400, 0, 280)
welcomeFrame.Position   = UDim2.new(0.5, -200, 0.5, -140)
welcomeFrame.BackgroundColor3 = Color3.fromRGB(25, 25, 40)
welcomeFrame.BorderSizePixel = 0
welcomeFrame.Parent     = welcomeGui
makeCorner(welcomeFrame, 16)

local layout            = Instance.new("UIListLayout")
layout.Padding          = UDim.new(0, 8)
layout.HorizontalAlignment = Enum.HorizontalAlignment.Center
layout.Parent           = welcomeFrame

local padding           = Instance.new("UIPadding")
padding.PaddingTop      = UDim.new(0, 20)
padding.PaddingLeft     = UDim.new(0, 20)
padding.PaddingRight    = UDim.new(0, 20)
padding.Parent          = welcomeFrame

makeLabel(welcomeFrame, "🏭 Welcome to Tycoon!", 28, true)
makeLabel(welcomeFrame, "Hello, " .. localPlayer.Name .. "!", 18, false)
makeLabel(welcomeFrame, "Step on a green pad to claim your tycoon.", 16, false)
makeLabel(welcomeFrame, "Collect money bricks and buy upgrades!", 16, false)
makeLabel(welcomeFrame, "Good luck and have fun! 💰", 16, false)

local playButton        = Instance.new("TextButton")
playButton.Size         = UDim2.new(0, 200, 0, 48)
playButton.BackgroundColor3 = Color3.fromRGB(50, 180, 80)
playButton.BorderSizePixel  = 0
playButton.Text         = "Play!"
playButton.TextSize     = 22
playButton.Font         = Enum.Font.GothamBold
playButton.TextColor3   = Color3.new(1, 1, 1)
playButton.Parent       = welcomeFrame
makeCorner(playButton, 10)

playButton.MouseButton1Click:Connect(function()
	-- Fade out overlay and welcome panel
	TweenService:Create(overlay, TweenInfo.new(0.8), { BackgroundTransparency = 1 }):Play()
	TweenService:Create(welcomeFrame, TweenInfo.new(0.6), { BackgroundTransparency = 1 }):Play()
	task.delay(0.8, function()
		welcomeGui:Destroy()
	end)
end)

-- ── Help / controls toggle button ─────────────────────────────────────────────

local hudGui            = Instance.new("ScreenGui")
hudGui.Name             = "HelpGui"
hudGui.ResetOnSpawn     = false
hudGui.Parent           = playerGui

local helpToggle        = Instance.new("TextButton")
helpToggle.Size         = UDim2.new(0, 48, 0, 48)
helpToggle.Position     = UDim2.new(1, -58, 1, -58)
helpToggle.BackgroundColor3 = Color3.fromRGB(40, 40, 60)
helpToggle.BorderSizePixel  = 0
helpToggle.Text         = "❓"
helpToggle.TextSize     = 24
helpToggle.Font         = Enum.Font.GothamBold
helpToggle.TextColor3   = Color3.new(1, 1, 1)
helpToggle.Parent       = hudGui
makeCorner(helpToggle, 12)

local helpPanel         = Instance.new("Frame")
helpPanel.Size          = UDim2.new(0, 260, 0, 200)
helpPanel.Position      = UDim2.new(1, -270, 1, -268)
helpPanel.BackgroundColor3 = Color3.fromRGB(25, 25, 40)
helpPanel.BackgroundTransparency = 0.1
helpPanel.BorderSizePixel = 0
helpPanel.Visible       = false
helpPanel.Parent        = hudGui
makeCorner(helpPanel, 12)

local helpLayout        = Instance.new("UIListLayout")
helpLayout.Padding      = UDim.new(0, 6)
helpLayout.HorizontalAlignment = Enum.HorizontalAlignment.Center
helpLayout.Parent       = helpPanel

local helpPadding       = Instance.new("UIPadding")
helpPadding.PaddingTop  = UDim.new(0, 12)
helpPadding.PaddingLeft = UDim.new(0, 12)
helpPadding.PaddingRight = UDim.new(0, 12)
helpPadding.Parent      = helpPanel

makeLabel(helpPanel, "📋 How to Play", 18, true)
makeLabel(helpPanel, "🟢 Step on green pad to claim", 14, false)
makeLabel(helpPanel, "💰 Walk over bricks to earn cash", 14, false)
makeLabel(helpPanel, "🛒 Touch buy buttons to upgrade", 14, false)
makeLabel(helpPanel, "⬆️ More upgrades = more income!", 14, false)

helpToggle.MouseButton1Click:Connect(function()
	helpPanel.Visible = not helpPanel.Visible
end)
