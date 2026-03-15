-- DataManager.lua (ServerScript)
-- Place this Script inside ServerScriptService.
--
-- Responsibilities:
--   * Create leaderstats for every player (Cash, TotalEarned).
--   * Save Cash to a DataStore when the player leaves.
--   * Load saved Cash when the player joins.

local Players       = game:GetService("Players")
local DataStoreService = game:GetService("DataStoreService")

-- ── Configuration ─────────────────────────────────────────────────────────────

local DATA_STORE_NAME   = "TycoonData_v1"
local DEFAULT_CASH      = 0          -- starting cash for new players
local AUTO_SAVE_INTERVAL = 60        -- seconds between auto-saves

-- ── DataStore setup ───────────────────────────────────────────────────────────

local dataStore = DataStoreService:GetDataStore(DATA_STORE_NAME)

-- ── Helper: safely call DataStore with retry ─────────────────────────────────

local MAX_RETRIES = 3

local function safeGet(key: string): (boolean, any)
	for attempt = 1, MAX_RETRIES do
		local ok, result = pcall(function()
			return dataStore:GetAsync(key)
		end)
		if ok then return true, result end
		warn("[DataManager] GetAsync failed (attempt " .. attempt .. "): " .. tostring(result))
		task.wait(2 ^ attempt)
	end
	return false, nil
end

local function safeSet(key: string, value: any): boolean
	for attempt = 1, MAX_RETRIES do
		local ok, err = pcall(function()
			dataStore:SetAsync(key, value)
		end)
		if ok then return true end
		warn("[DataManager] SetAsync failed (attempt " .. attempt .. "): " .. tostring(err))
		task.wait(2 ^ attempt)
	end
	return false
end

-- ── Leaderstats creation ──────────────────────────────────────────────────────

local function createLeaderstats(player: Player, savedCash: number)
	local leaderstats        = Instance.new("Folder")
	leaderstats.Name         = "leaderstats"
	leaderstats.Parent       = player

	local cash               = Instance.new("IntValue")
	cash.Name                = "Cash"
	cash.Value               = savedCash
	cash.Parent              = leaderstats

	local totalEarned        = Instance.new("IntValue")
	totalEarned.Name         = "TotalEarned"
	totalEarned.Value        = savedCash
	totalEarned.Parent       = leaderstats

	-- Track cumulative cash earned whenever cash increases
	local lastCash = savedCash
	cash.Changed:Connect(function(newValue: number)
		if newValue > lastCash then
			totalEarned.Value += (newValue - lastCash)
		end
		lastCash = newValue
	end)
end

-- ── Save / load ───────────────────────────────────────────────────────────────

local function saveData(player: Player)
	local ls   = player:FindFirstChild("leaderstats")
	if not ls then return end
	local cash = ls:FindFirstChild("Cash") :: IntValue
	if not cash then return end

	local key = "player_" .. player.UserId
	local ok  = safeSet(key, cash.Value)
	if ok then
		print("[DataManager] Saved " .. player.Name .. " -> Cash: " .. cash.Value)
	end
end

local function loadData(player: Player)
	local key       = "player_" .. player.UserId
	local ok, data  = safeGet(key)
	local savedCash = (ok and type(data) == "number") and data or DEFAULT_CASH
	createLeaderstats(player, savedCash)
end

-- ── Player lifecycle ──────────────────────────────────────────────────────────

Players.PlayerAdded:Connect(function(player: Player)
	loadData(player)
end)

Players.PlayerRemoving:Connect(function(player: Player)
	saveData(player)
end)

-- Handle server shutdown: save all players at once
game:BindToClose(function()
	for _, player in ipairs(Players:GetPlayers()) do
		saveData(player)
	end
end)

-- ── Auto-save loop ────────────────────────────────────────────────────────────

task.spawn(function()
	while true do
		task.wait(AUTO_SAVE_INTERVAL)
		for _, player in ipairs(Players:GetPlayers()) do
			saveData(player)
		end
	end
end)
