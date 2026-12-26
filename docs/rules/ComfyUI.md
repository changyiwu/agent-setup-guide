# ComfyUI（#07）

> 改 `skills/comfyui/` 或 guide 07 之前先讀。安全、授權與要先問使用者的規則留在根目錄 `AGENTS.md`，兩邊不重複。

- #07 ComfyUI 一律走官方 `comfy-cli`，不走 MCP，也不執行 `comfy skills install`（它會寫入 `~/.claude/` 與家目錄的 `AGENTS.md`，繞過本 repo 的安裝規則）。需要官方深入資料時用 `comfy skills show` 臨時讀。
- #07 的模型專屬內容（版本選擇、欄位地址、提示詞要點、實測數據）寫在 `skills/comfyui/models/<模型>.md`，`SKILL.md` 只留通用流程與〈模型筆記〉索引表。新增模型就新增一份筆記並補進索引表。給人看的原因與量測方式放 guide。
