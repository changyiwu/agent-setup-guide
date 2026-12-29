---
name: setup-elevenlabs
description: 連接 ElevenLabs 官方遠端 MCP（OAuth 免金鑰）與 REST API（API Key，支援逐字時間碼配音、逐字轉錄與強制對齊）。說「連接 ElevenLabs」「設定 ElevenLabs MCP」「連接 ElevenLabs API」「用 ElevenLabs 配音」「ElevenLabs 逐字時間碼」時載入。
---

# 連接 ElevenLabs

完整教學見 `guides/10-連接-ElevenLabs.md`。本技能支援官方遠端 MCP（OAuth）與 REST API（API Key）雙軌連線。

## 先選路線

| 路線 | 適合情境 | 需要 API Key？ |
|---|---|---|
| **A：官方遠端 MCP（日常預設）** | 日常配音、轉錄（僅詞級 `words`）、Flow 多步驟串接、ElevenAgents 管理 | ❌ 免 Key，瀏覽器 OAuth |
| **B：REST API（逐字時間碼優先）** | 明確要求連接 API、配音同步拿逐字元時間碼（`/with-timestamps`）、STT 強制 `character` 粒度、`/v1/forced-alignment`、腳本自動化 | ✅ 需 `ELEVENLABS_API_KEY` |

**需要逐字時間碼時，優先走路線 B。** 新配音用 `tts` 呼叫 `/with-timestamps`，同一次取得並保存音檔與逐字元時間碼。已有音檔和定稿用 `align`，只有音檔則用 `stt --granularity character`。先讀 [API 操作說明](references/api.md)。

## 附屬檔

| 檔案 | 什麼時候讀／用 |
|---|---|
| `references/api.md` | 使用者要求接 API、設定 `ELEVENLABS_API_KEY`，或需要逐字元時間碼／強制對齊時先讀 |
| `scripts/elevenlabs_api.py` | 路線 B 檢查金鑰、唯讀驗收及呼叫 `voices`／`tts`／`stt`／`align` 時執行 |

## 步驟

1. **選路線與檢查環境**。辨識作業系統、目標 agent、版本與設定位置，確認網路可連到 `api.elevenlabs.io`（未授權收到 HTTP 401／405 表示服務可達；獨立資料駐留工作區依 [ElevenLabs 區域表](https://elevenlabs.io/docs/eleven-agents/operate/hosted-mcp#data-residency-regions) 換用對應端點）。走路線 B 需有 `python`（≥ 3.10）或 `uv`。

### 路線 A：官方遠端 MCP（`https://api.elevenlabs.io/v1/mcp`）

2. **檢查與註冊伺服器**。用下表確認 `elevenlabs` 既有註冊及範圍（同名項目只報網址與狀態，遮蔽敏感欄位；網址一致就沿用，網址不同先確認要改哪一筆）。未授權修改設定前，先列出設定位置與將新增的項目並取得同意，再合併寫入：

| Agent | 檢查與註冊 | 🖐️ OAuth 登入 |
|---|---|---|
| Claude Code | `claude mcp list`。用 `claude mcp add --transport http --scope user elevenlabs https://api.elevenlabs.io/v1/mcp` 註冊全域設定（限專案用 `-s local`）。 | 在聊天輸入 `/mcp`，選 `elevenlabs` 後驗證。 |
| Codex | `codex mcp list`。在 `~/.codex/config.toml` 加入 `[mcp_servers.elevenlabs]`，下一行填 `url = "https://api.elevenlabs.io/v1/mcp"`。 | 在互動終端機執行 `codex mcp login elevenlabs`。 |
| OpenCode | `opencode --version`、`opencode mcp list`。使用下方對應版本的寫法。 | 在互動終端機執行 `opencode mcp auth elevenlabs`。 |
| Antigravity 2.0 桌面 App | Customizations → Installed → MCP Servers → **Copy Config File Path**（通常為 `~/.gemini/config/mcp_config.json`），在 `mcpServers` 合併 `"elevenlabs": {"serverUrl": "https://api.elevenlabs.io/v1/mcp"}`。 | 在同一頁按 `elevenlabs` 旁的 **Authenticate**，於瀏覽器授權後依畫面貼回授權碼。 |

   - **OpenCode V2** 可用 `opencode mcp add elevenlabs --global --url https://api.elevenlabs.io/v1/mcp`；若參數不符，在 `~/.config/opencode/opencode.json`（或 `.jsonc`）的 `mcp.servers` 加入 `"elevenlabs": {"type": "remote", "url": "https://api.elevenlabs.io/v1/mcp"}`。
   - **OpenCode V1** 在同檔 `mcp` 底下加入 `"elevenlabs": {"type": "remote", "url": "https://api.elevenlabs.io/v1/mcp", "enabled": true}`（限專案則改專案目錄下的 `opencode.json`／`.jsonc`）。
   - **Windows CLI 路徑**：Claude 桌面版可用 `Get-Process -Name claude* | Select-Object -ExpandProperty Path -Unique` 找 `claude.exe`；Codex 桌面版可用 `Join-Path (Get-AppxPackage OpenAI.Codex).InstallLocation 'app/resources/codex.exe'` 或 `~/.codex/.sandbox-bin/codex.exe`。
3. **🖐️ 授權**。請使用者親自在各 agent 完成上述瀏覽器 OAuth 登入與工作區確認（不代辦、不索取 token）。完成後開新 session 載入工具。若出現 client registration 錯誤，檢查網址、客戶端版本與 OAuth CIMD 支援。
4. **不扣點驗收**：確認 `elevenlabs` 工具清單已載入；已授權 ElevenAgents 讀取時呼叫 `agents_list`（空清單亦算成功），並可呼叫 `account_get_usage` 查額度。驗收不生成音訊、不建立 Flow。

### 路線 B：REST API（`ELEVENLABS_API_KEY`，先讀 `references/api.md`）

5. **檢查金鑰（不印出內容）**。執行 `python "<技能目錄>/scripts/elevenlabs_api.py" check --no-network`（依序檢查環境變數 → 專案 `.env` → `~/.elevenlabs.env`）。只回報「已設定／未設定」，**不得要求把 Key 貼進對話，不得顯示 `.elevenlabs.env` 全文**。
6. **🖐️ 建立並安全設定 API Key**（未設定時）。請使用者自行於 ElevenLabs 後台建立 API Key（可依用途限縮 scope 權限），並自行寫入 `~/.elevenlabs.env`（`ELEVENLABS_API_KEY=...`）或設為環境變數。
7. **不扣點驗收**：執行 `python "<技能目錄>/scripts/elevenlabs_api.py" check`（呼叫 `GET /v1/user/subscription` 驗證方案與字元額度，不扣點）。需要查可用 `voice_id` 時執行同腳本的 `voices`。

### 使用與交付

8. **依需求使用**。⚠️ 任何會消耗點數或字元額度的生成、轉錄、強制對齊前，必須先說明操作、模型、份數／字數與計費方式並取得本次同意；已有任務先查狀態，避免重複送出。成品存至專案 `output/elevenlabs/`；MCP 簽名網址約兩小時過期，過期可重取。
   - **每次使用都先查有沒有更新的模型**：查 [官方模型頁](https://elevenlabs.io/docs/overview/models)，只看這次要用的類型（配音、轉錄、變聲等），跟目前預設（配音 `eleven_v4`、轉錄 `scribe_v3`）比對。有更新的，先告訴使用者改了什麼、計費有沒有不同，問要不要換；沒同意就照用預設。要用的模型若已標為棄用，改提官方的替代款。查不到就明說「沒查到」，不可說成「沒有更新」。
   - **繁中逐字時間碼要點**（見 `references/api.md`）：Windows 建議用 `--text-file` 傳 UTF-8 文稿避開終端編碼問題；`eleven_v4` TTS 遇「空白＋阿拉伯數字」會吸附時間；數字後的代數變數送小寫 `x`（大寫 `X` 會念成「叉」）；`scribe_v3` STT 仍回簡體；`align` 最準且保留繁體與標點。

## 安全規則

- OAuth 授權、API Key 申請與寫入 `~/.elevenlabs.env` 一律 🖐️ 由使用者自己完成；**不要求貼進對話，不用 `type`／`cat`／`Get-Content` 印出金鑰檔案，不把 Key、憑證或簽名網址寫入 repo**。
- `.gitignore` 須忽略 `.env` 與 `.elevenlabs.env`；只回報「已設定／未設定」。API 失敗時只回報 HTTP 狀態碼與安全摘要，不傾印完整回應或請求標頭。
- 扣點操作前確認本次授權；只上傳使用者允許的素材。建立工作區資源前確認名稱與可見性，刪除前再次確認；修改 ElevenAgents 前確認草稿或上線，對外發布須有本次明確授權。

## 復原

- **MCP**：依 agent 移除 `elevenlabs`（Claude Code `claude mcp remove elevenlabs -s user`／`-s local`、Codex `codex mcp remove elevenlabs`、OpenCode 先 `opencode mcp logout elevenlabs` 再刪設定、Antigravity 從 ⋮ 選 **Delete**），並至 ElevenLabs 帳號撤銷連線。
- **API**：清除環境變數 `ELEVENLABS_API_KEY` 或移除 `~/.elevenlabs.env` 對應設定，並至 ElevenLabs 後台刪除或停用該 API Key。

## 回報

列出使用路線（A／B／雙軌）、agent、設定範圍與檔案位置、OAuth 授權或 API Key「已設定／未設定」、工具清單與唯讀驗收結果、實際用量與成品路徑，以及待使用者完成的項目。
