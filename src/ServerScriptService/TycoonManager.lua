--[[
	TycoonManager (Script)
	Place inside ServerScriptService.

	Core tycoon ownership and button-purchase system.

	WORKSPACE SETUP (expected hierarchy):
	  Workspace
	    └─ Tycoons (Folder)
	         └─ Tycoon1, Tycoon2, … (Model per tycoon)
	              ├─ Buttons (Folder)  – contains purchase-pad Parts
	              │    └─ Button (Part)
	              │         ├─ Attribute "Price"       (number)  – cost in cash
	              │         └─ Attribute "UnlockModel" (string)  – name of model in Purchases to show
	              ├─ Purchases (Folder) – models that start invisible / non-collidable
	              │    └─ SomeModel (Model, initially Anchored + invisible)
	              └─ ClaimPad (Part)  – the first pad a player steps on to claim the tycoon
]]

local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local TycoonConfig = require(ReplicatedStorage:WaitForChild("TycoonConfig"))

---------------------------------------------------------------------------
-- Helpers
---------------------------------------------------------------------------

local function getPlayerCash(player)
	local leaderstats = player:FindFirstChild("leaderstats")
	return leaderstats and leaderstats:FindFirstChild("Cash")
end

local function setModelVisible(model, visible)
	for _, part in ipairs(model:GetDescendants()) do
		if part:IsA("BasePart") then
			part.Transparency = visible and 0 or 1
			part.CanCollide = visible
		end
	end
end

---------------------------------------------------------------------------
-- State
---------------------------------------------------------------------------

local tycoonOwners = {} -- [tycoonModel] = player | nil

---------------------------------------------------------------------------
-- Claim pad logic
---------------------------------------------------------------------------

local function setupClaimPad(tycoon, claimPad)
	claimPad.Touched:Connect(function(hit)
		local player = Players:GetPlayerFromCharacter(hit.Parent)
		if not player then
			return
		end
		if tycoonOwners[tycoon] then
			return -- already claimed
		end

		-- Ensure player doesn't already own another tycoon
		for _, owner in pairs(tycoonOwners) do
			if owner == player then
				return
			end
		end

		tycoonOwners[tycoon] = player
		claimPad.BrickColor = BrickColor.new("Bright green")

		-- Notify via attribute so other scripts can read ownership
		tycoon:SetAttribute("Owner", player.UserId)
	end)
end

---------------------------------------------------------------------------
-- Purchase button logic
---------------------------------------------------------------------------

local function setupButton(tycoon, button)
	local price = button:GetAttribute("Price") or 0
	local unlockName = button:GetAttribute("UnlockModel") or ""
	local purchases = tycoon:FindFirstChild("Purchases")
	local purchased = false

	button.Color = TycoonConfig.ButtonColor

	button.Touched:Connect(function(hit)
		if purchased then
			return
		end

		local player = Players:GetPlayerFromCharacter(hit.Parent)
		if not player then
			return
		end

		-- Only the tycoon owner may purchase
		if tycoonOwners[tycoon] ~= player then
			return
		end

		local cashValue = getPlayerCash(player)
		if not cashValue or cashValue.Value < price then
			return
		end

		-- Deduct cash
		cashValue.Value = cashValue.Value - price
		purchased = true
		button.Color = TycoonConfig.ButtonPurchasedColor

		-- Reveal the purchased model
		if purchases then
			local model = purchases:FindFirstChild(unlockName)
			if model then
				setModelVisible(model, true)
			end
		end
	end)
end

---------------------------------------------------------------------------
-- Initialise every tycoon in Workspace.Tycoons
---------------------------------------------------------------------------

local function initTycoon(tycoon)
	-- Hide all purchasable models initially
	local purchases = tycoon:FindFirstChild("Purchases")
	if purchases then
		for _, model in ipairs(purchases:GetChildren()) do
			setModelVisible(model, false)
		end
	end

	-- Claim pad
	local claimPad = tycoon:FindFirstChild("ClaimPad")
	if claimPad then
		setupClaimPad(tycoon, claimPad)
	end

	-- Buttons
	local buttonsFolder = tycoon:FindFirstChild("Buttons")
	if buttonsFolder then
		for _, button in ipairs(buttonsFolder:GetChildren()) do
			if button:IsA("BasePart") then
				setupButton(tycoon, button)
			end
		end
	end
end

-- Wait for the Tycoons folder and initialise each child
local tycoonsFolder = workspace:WaitForChild("Tycoons", 10)
if tycoonsFolder then
	for _, tycoon in ipairs(tycoonsFolder:GetChildren()) do
		initTycoon(tycoon)
	end
	tycoonsFolder.ChildAdded:Connect(initTycoon)
end

---------------------------------------------------------------------------
-- Clean up when a player leaves
---------------------------------------------------------------------------

Players.PlayerRemoving:Connect(function(player)
	for tycoon, owner in pairs(tycoonOwners) do
		if owner == player then
			tycoonOwners[tycoon] = nil
			tycoon:SetAttribute("Owner", nil)

			-- Re-hide purchases and reset buttons
			local purchases = tycoon:FindFirstChild("Purchases")
			if purchases then
				for _, model in ipairs(purchases:GetChildren()) do
					setModelVisible(model, false)
				end
			end

			local buttonsFolder = tycoon:FindFirstChild("Buttons")
			if buttonsFolder then
				for _, button in ipairs(buttonsFolder:GetChildren()) do
					if button:IsA("BasePart") then
						button.Color = TycoonConfig.ButtonColor
					end
				end
			end

			local claimPad = tycoon:FindFirstChild("ClaimPad")
			if claimPad then
				claimPad.BrickColor = BrickColor.new("Medium stone grey")
			end
			break
		end
	end
end)
