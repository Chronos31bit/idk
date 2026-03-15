-- TycoonManager.lua (ServerScript)
-- Place this Script inside ServerScriptService.
--
-- Responsibilities:
--   * Assign a tycoon plot to each player when they sit on a ClaimPad.
--   * Run Dropper parts that spawn money bricks on a timer.
--   * Detect when the Collector BasePart is touched and award cash.
--   * Handle PurchaseButton BaseParts so players can unlock upgrades.
--   * Revoke and reset the tycoon when the player leaves.

local Players         = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local ServerStorage   = game:GetService("ServerStorage")

-- ── Configuration ────────────────────────────────────────────────────────────

local TYCOON_FOLDER   = workspace:WaitForChild("Tycoons")   -- Folder containing tycoon models
local CLAIM_PAD_NAME  = "ClaimPad"    -- BasePart inside each tycoon model
local COLLECTOR_NAME  = "Collector"   -- BasePart that players walk over to collect cash
local DROPPER_FOLDER  = "Droppers"    -- Folder inside each tycoon that holds Dropper models
local PURCHASE_FOLDER = "Purchases"   -- Folder inside each tycoon that holds PurchaseButton models
local LOCKED_TAG      = "Locked"      -- BoolValue name used to hide un-purchased items

local DROP_INTERVAL   = 5             -- seconds between drops
local MONEY_PART_SIZE = Vector3.new(1, 0.5, 1)
local MONEY_COLOR     = BrickColor.new("Bright yellow")

-- ── Utility ───────────────────────────────────────────────────────────────────

-- Map: player -> tycoon model
local playerTycoons: {[Player]: Model} = {}
-- Map: tycoon model -> player (reverse look-up)
local tycoonOwners: {[Model]: Player}  = {}

local function getLeaderstats(player: Player)
	return player:FindFirstChild("leaderstats")
end

local function getCash(player: Player): IntValue?
	local ls = getLeaderstats(player)
	return ls and ls:FindFirstChild("Cash") :: IntValue
end

local function addCash(player: Player, amount: number)
	local cashValue = getCash(player)
	if cashValue then
		cashValue.Value += amount
	end
end

-- ── Dropper logic ─────────────────────────────────────────────────────────────

-- Spawn a money brick above the dropper and let it fall.
local function spawnDrop(dropper: BasePart, value: number)
	local part      = Instance.new("Part")
	part.Name       = "MoneyDrop"
	part.Size       = MONEY_PART_SIZE
	part.BrickColor = MONEY_COLOR
	part.Material   = Enum.Material.SmoothPlastic
	part.CFrame     = dropper.CFrame + Vector3.new(0, 3, 0)

	-- Store the value so the Collector can read it
	local valueAttr = Instance.new("IntValue")
	valueAttr.Name  = "Worth"
	valueAttr.Value = value
	valueAttr.Parent = part

	part.Parent = workspace

	-- Clean up after 30 s to avoid part accumulation
	game:GetService("Debris"):AddItem(part, 30)
end

local function startDroppers(tycoon: Model)
	local dropperFolder = tycoon:FindFirstChild(DROPPER_FOLDER)
	if not dropperFolder then return end

	for _, dropperModel in ipairs(dropperFolder:GetChildren()) do
		-- Each dropper model must have a primary BasePart called "Drop" and
		-- an IntValue called "Value" that defines how much the drop is worth.
		local dropPart  = dropperModel:FindFirstChild("Drop")  :: BasePart
		local dropValue = dropperModel:FindFirstChild("Value") :: IntValue
		if not dropPart or not dropValue then continue end

		task.spawn(function()
			while tycoon and tycoon.Parent do
				task.wait(DROP_INTERVAL)
				-- Only drop if the dropper model is still active (not locked)
				local locked = dropperModel:FindFirstChild(LOCKED_TAG)
				if not locked or not locked.Value then
					spawnDrop(dropPart, dropValue.Value)
				end
			end
		end)
	end
end

-- ── Collector logic ───────────────────────────────────────────────────────────

local function setupCollector(tycoon: Model)
	local collector = tycoon:FindFirstChild(COLLECTOR_NAME) :: BasePart
	if not collector then return end

	collector.Touched:Connect(function(hit: BasePart)
		-- Check if the touching part is a money drop
		if hit.Name ~= "MoneyDrop" then return end

		local worthValue = hit:FindFirstChild("Worth") :: IntValue
		if not worthValue then return end

		local owner = tycoonOwners[tycoon]
		if not owner then return end

		addCash(owner, worthValue.Value)
		hit:Destroy()
	end)
end

-- ── Purchase button logic ─────────────────────────────────────────────────────

local function setupPurchaseButtons(tycoon: Model)
	local purchaseFolder = tycoon:FindFirstChild(PURCHASE_FOLDER)
	if not purchaseFolder then return end

	for _, button in ipairs(purchaseFolder:GetDescendants()) do
		if not button:IsA("BasePart") then continue end
		-- Each purchase button must have:
		--   StringValue "Unlocks"  – name of the child model inside Tycoon to unlock
		--   IntValue    "Price"    – cost in Cash
		--   BillboardGui "Gui"     – (optional) shows price label
		local unlocksValue = button:FindFirstChild("Unlocks") :: StringValue
		local priceValue   = button:FindFirstChild("Price")   :: IntValue
		if not unlocksValue or not priceValue then continue end

		local debounce = false

		button.Touched:Connect(function(hit: BasePart)
			if debounce then return end

			local character = hit.Parent
			local player    = Players:GetPlayerFromCharacter(character)
			if not player then return end
			if tycoonOwners[tycoon] ~= player then return end

			local cashValue = getCash(player)
			if not cashValue or cashValue.Value < priceValue.Value then return end

			debounce = true

			-- Deduct cash and unlock the target model
			cashValue.Value -= priceValue.Value

			local target = tycoon:FindFirstChild(unlocksValue.Value, true)
			if target then
				local lockedFlag = target:FindFirstChild(LOCKED_TAG)
				if lockedFlag then
					lockedFlag.Value = false  -- signal clients to show the model
				end
				-- Make all BaseParts in the target visible and collidable
				for _, part in ipairs(target:GetDescendants()) do
					if part:IsA("BasePart") then
						part.Transparency = 0
						part.CanCollide   = true
					end
				end
			end

			-- Remove the button after purchase
			button:Destroy()
		end)
	end
end

-- ── Claim pad logic ───────────────────────────────────────────────────────────

local function claimTycoon(player: Player, tycoon: Model)
	if playerTycoons[player] then return end   -- already owns one
	if tycoonOwners[tycoon]  then return end   -- tycoon already taken

	playerTycoons[player] = tycoon
	tycoonOwners[tycoon]  = player

	-- Color the claim pad to indicate ownership
	local claimPad = tycoon:FindFirstChild(CLAIM_PAD_NAME) :: BasePart
	if claimPad then
		claimPad.BrickColor = BrickColor.new("Bright blue")
		-- Show owner name above pad
		local nameLabel = Instance.new("BillboardGui")
		nameLabel.Name        = "OwnerGui"
		nameLabel.Size        = UDim2.new(0, 160, 0, 40)
		nameLabel.StudsOffset = Vector3.new(0, 4, 0)
		nameLabel.AlwaysOnTop = false
		nameLabel.Parent      = claimPad

		local label = Instance.new("TextLabel")
		label.Size            = UDim2.new(1, 0, 1, 0)
		label.BackgroundTransparency = 1
		label.Text            = player.Name .. "'s Tycoon"
		label.TextScaled      = true
		label.Font            = Enum.Font.GothamBold
		label.TextColor3      = Color3.new(1, 1, 1)
		label.Parent          = nameLabel
	end

	-- Teleport player to tycoon spawn point if one exists
	local spawnPart = tycoon:FindFirstChild("SpawnLocation") :: SpawnLocation
	if spawnPart and player.Character then
		local hrp = player.Character:FindFirstChild("HumanoidRootPart") :: BasePart
		if hrp then
			hrp.CFrame = spawnPart.CFrame + Vector3.new(0, 5, 0)
		end
	end

	startDroppers(tycoon)
	setupCollector(tycoon)
	setupPurchaseButtons(tycoon)
end

local function releaseTycoon(player: Player)
	local tycoon = playerTycoons[player]
	if not tycoon then return end

	tycoonOwners[tycoon]  = nil
	playerTycoons[player] = nil

	-- Reset the claim pad color
	local claimPad = tycoon:FindFirstChild(CLAIM_PAD_NAME) :: BasePart
	if claimPad then
		claimPad.BrickColor = BrickColor.new("Bright green")
		local ownerGui = claimPad:FindFirstChild("OwnerGui")
		if ownerGui then ownerGui:Destroy() end
	end
end

-- ── Wire up claim pads for all tycoons ───────────────────────────────────────

local function initTycoon(tycoon: Model)
	local claimPad = tycoon:FindFirstChild(CLAIM_PAD_NAME) :: BasePart
	if not claimPad then
		warn("[TycoonManager] No ClaimPad found in tycoon: " .. tycoon.Name)
		return
	end

	claimPad.Touched:Connect(function(hit: BasePart)
		local character = hit.Parent
		local player    = Players:GetPlayerFromCharacter(character)
		if player then
			claimTycoon(player, tycoon)
		end
	end)
end

for _, tycoon in ipairs(TYCOON_FOLDER:GetChildren()) do
	if tycoon:IsA("Model") then
		initTycoon(tycoon)
	end
end

TYCOON_FOLDER.ChildAdded:Connect(function(child)
	if child:IsA("Model") then
		initTycoon(child)
	end
end)

-- ── Player lifecycle ──────────────────────────────────────────────────────────

Players.PlayerRemoving:Connect(function(player)
	releaseTycoon(player)
end)
