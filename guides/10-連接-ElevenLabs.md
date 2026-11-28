---
title: 'AI Agent 懶人包 #10：連接 ElevenLabs'
date: '2026-11-28'
type: 懶人包
version: v0.5
status: 實測中（Antigravity 2.0 MCP OAuth 與 REST API 唯讀／逐字時間碼已實測；其餘三家待實測）
tags:
  - 懶人包
  - ElevenLabs
  - 語音生成
  - 時間碼
  - MCP
  - API
---

# AI Agent 懶人包 #10：連接 ElevenLabs

> v0.5｜2026-11-28｜Claude Code、Codex、OpenCode、Antigravity 2.0 桌面 App

## 這份懶人包會幫你做什麼？

- **路線 A（官方遠端 MCP，免 API Key）**：讓四個 agent 透過瀏覽器 OAuth 連上同一個 ElevenLabs 工作區，做旁白配音、音效、音樂、圖像／影片 Flow 串接與 ElevenAgents 管理。[ElevenLabs MCP 文件](https://elevenlabs.io/docs/eleven-api/resources/mcp-server)
- **路線 B（REST API＋`elevenlabs_api.py`，需 API Key）**：補足 MCP 尚未開放的能力，支援 TTS 配音同時拿**逐字元時間碼**、STT 切換 `character` 單字粒度與既有音訊＋文稿**強制對齊（Forced Alignment）**，供字幕卡拉 OK／影片對嘴自動化使用。

## 路線選擇：官方 MCP vs REST API

**需要逐字時間碼時，優先走路線 B。** 新配音用 `/with-timestamps` 隨音檔直接取得並保存逐字元時間碼。已有音檔和定稿時用強制對齊，只有音檔時用字元級轉錄。

| 項目 | 路線 A：官方遠端 MCP（日常預設） | 路線 B：REST API + `elevenlabs_api.py`（逐字時間碼優先） |
|---|---|---|
| 登入方式 | 🖐️ 瀏覽器 OAuth（免 API Key） | 🖐️ `ELEVENLABS_API_KEY`（存 `~/.elevenlabs.env`） |
| 配音拿逐字時間碼 | ❌ `creative_generate_speech` 不回傳 `alignment` | ✅ `/with-timestamps` 直接回傳逐字元時間碼（中文即逐字） |
| 語音轉錄時間碼 | ⚠️ 僅詞級 `words`（`eleven_scribe_v1`，不可切換粒度） | ✅ `scribe_v3`／`scribe_v2` 可設 `timestamps_granularity=character` |
| 強制對齊／音樂詞時間碼 | ❌ MCP 未暴露對應工具／開關 | ✅ 支援 `/v1/forced-alignment` 與 Music `with_timestamps` |
| 適合場景 | 對話快速創作、Flow 視覺編輯、ElevenAgents 管理 | 逐字字幕、程式腳本批次生成、高精度時間對齊 |

## 先備條件

- [ ] 有 ElevenLabs 帳號，並有權存取目標工作區。
- [ ] **走路線 A**：使用的 agent 支援遠端 Streamable HTTP MCP 與 OAuth，且能開啟瀏覽器登入。
- [ ] **走路線 B**：準備好一組 ElevenLabs API Key，本機有 `python`（≥ 3.10）或 `uv`（腳本無第三方依賴）。

## 完成標準

- [ ] **路線 A**：agent 載入 `elevenlabs` 工具清單，且不扣點的 `agents_list`／`account_get_usage` 回傳正常。
- [ ] **路線 B**：`python "<技能目錄>/scripts/elevenlabs_api.py" check` 回傳 `ok: true` 與方案字元額度，且未外洩金鑰內容。

## 執行原則（給 AI Agent）

- 修改 agent 設定前先列出檔案路徑與變更內容取得同意；同名伺服器先比對網址與狀態。
- 🖐️ OAuth 登入、API Key 申請與寫入 `~/.elevenlabs.env` 一律由使用者本人操作。**不要求將 API Key 或 token 貼進對話，不用 `type`／`cat`／`Get-Content` 印出 `.elevenlabs.env` 全文**。
- 唯讀驗收只查連線、工具清單、方案額度或聲音清單；任何會耗點數／字元額度的生成、轉錄與對齊，送出前都必須說明操作、模型、份數／字數與計費並取得本次同意。
- 修改 ElevenAgents 時，先確認該工具存成草稿或直接影響上線；對外發布須有本次明確授權。[ElevenAgents 外部助理文件](https://elevenlabs.io/docs/eleven-agents/operate/architect/external-assistants)

## 步驟零：環境檢查

> 開始前先自動確認以下項目。任何一項不符合，先告知使用者問題所在並引導解決後再繼續。
> **不要跳過任何一項，不要假設環境正常。**

1. **確認作業系統**（Windows / macOS / Linux）與目標 agent 版本；若 OpenCode 為 V1（`1.x`），使用下方 V1 的 `"mcp"` 設定格式。
2. **確認網路連線正常**，能連到 `https://api.elevenlabs.io/v1/mcp`（未登入 GET 回 HTTP 405 或 401 均表示服務可達）。
3. **依所選路線檢查現況**：
   - 路線 A：檢查四家設定檔是否已有 `elevenlabs`。
   - 路線 B：檢查 `python --version`（≥ 3.10）或 `uv --version`，並以 `check --no-network` 確認 `ELEVENLABS_API_KEY` 是否已設定（只回報「已設定／未設定」）。

> 全部通過後告知：「環境檢查完成，開始執行。」

## 步驟一：安裝技能（含 API 腳本與附屬檔）

Windows 在本專案根目錄執行下列指令，將 `setup-elevenlabs`（含 `SKILL.md`、`references/api.md`、`scripts/elevenlabs_api.py`）裝到這台電腦已安裝的 agent：

```powershell
powershell -ExecutionPolicy Bypass -File .\scripts\install.ps1 -Agent all -Topic elevenlabs -Force
```

---

## 路線 A：官方遠端 MCP

### 步驟二：註冊 MCP 伺服器

端點為 `https://api.elevenlabs.io/v1/mcp`，採 OAuth 免 API Key。有獨立資料駐留的工作區請依工作區所在區域替換端點：[ElevenLabs 區域端點](https://elevenlabs.io/docs/eleven-agents/operate/hosted-mcp#data-residency-regions)。各 agent 寫法見〈依你的 Agent〉。

### 步驟三：🖐️ 登入並選擇工作區

從各 agent 開啟 OAuth 登入，在瀏覽器選擇工作區並核對授權權限（四家選同一個工作區即可共用聲音與 Flow）。完成後開新 session 讓工具清單生效。

### 步驟四：不扣點唯讀驗收

請 agent 呼叫 `agents_list`（空清單亦算成功）與 `account_get_usage`（查看方案與剩餘字元額度），並可用 `creative_get_flow_node_types` 確認工作區可用模型。這一步不生成音訊、不建 Flow、不扣點。

正式生成時，成果會落在 ElevenLabs Flow，MCP 回傳的簽名下載連結約兩小時到期，過期請 agent 重新取得同一成品連結即可。[ElevenLabs 成品與權限說明](https://elevenlabs.io/docs/eleven-api/resources/mcp-server#generated-files)

---

## 路線 B：REST API 與逐字時間碼

### 步驟五：🖐️ 取得 API Key 並安全寫入 `~/.elevenlabs.env`

1. 到 ElevenLabs 後台 → **Developers / API Keys** 建立一組 Key（若啟用 Scoped Key，**唯讀驗收**須勾選 `user_read` 與 `voices_read`，後續跑時間碼另勾 `text_to_speech`、`speech_to_text`、`forced_alignment`）。
2. 在個人家目錄建立 `.elevenlabs.env`（Windows：`C:\Users\<你>\.elevenlabs.env`）：

```text
ELEVENLABS_API_KEY=你的金鑰
```

3. 建議保護檔案權限：Windows 跑 `attrib +h "$HOME\.elevenlabs.env"`；macOS / Linux 跑 `chmod 600 ~/.elevenlabs.env`。
4. 獨立資料駐留工作區（如新加坡、歐盟、印度）另加 `ELEVENLABS_BASE_URL=https://api.sg.residency.elevenlabs.io`。

`elevenlabs_api.py` 讀取順序：**shell 環境變數 → 當前專案 `.env` → `~/.elevenlabs.env`**。

### 步驟六：不扣點唯讀驗收（API）

```powershell
python "<技能目錄>/scripts/elevenlabs_api.py" check
python "<技能目錄>/scripts/elevenlabs_api.py" voices --page-size 20
```

`check` 呼叫 `GET /v1/user/subscription`，`voices` 呼叫 `GET /v2/voices`，兩者皆不扣點。

### 步驟七：取得逐字時間碼（⚠️ 送出前須確認本次用量）

```powershell
# 1. 配音同時取得逐字元時間碼（存出 .mp3 + .alignment.json）
python "<技能目錄>/scripts/elevenlabs_api.py" tts --voice-id "<voice_id>" --text "你好，這是一段測試旁白。" --model eleven_v4 --name demo

# 2. 既有音訊轉錄並輸出逐字元時間碼（存出 .stt.json）
python "<技能目錄>/scripts/elevenlabs_api.py" stt --file ".\output\elevenlabs\demo.mp3" --model scribe_v3 --granularity character --language zh

# 3. 既有音訊＋純文字逐字稿強制對齊（存出 .align.json）
python "<技能目錄>/scripts/elevenlabs_api.py" align --file ".\output\elevenlabs\demo.mp3" --text "你好，這是一段測試旁白。"
```

預設輸出位置為專案根目錄的 `output/elevenlabs/`（Windows PowerShell 傳中文建議改用 `--text-file` 讀 UTF-8 文字檔，避免主控台編碼失真）。若需音樂歌詞詞級時間碼，直接呼叫 REST API `POST /v1/music/detailed` 並傳入 `"with_timestamps": true`，會於回傳 JSON 中提供 `words_timestamps`。

**繁體中文逐字時間碼實測結論**（2026-11-28，以 `Chen - Warm & Clear` 合成 4.48 秒短句「今天下午 3 點，測試繁體中文逐字時間碼。」實測三種路線）：

| 方法 | 繁體／標點保留 | 時間碼實測表現與注意事項 |
|---|---|---|
| **TTS `/with-timestamps`（`eleven_v4`）** | ✅ 保留繁體與全部標點 | 漢字皆有獨立起迄秒數；但「空白＋阿拉伯數字」時數字時長會變 `0`、發音區間吸進前空白，且 `normalized_alignment` 未將 `3` 展開為「三」，句尾標點略超出音檔尾端。含數字文稿建議改中文數字或事後跑 `align` |
| **STT `scribe_v3`（`character`）** | ❌ 自動轉簡體、略過逗號 | 時間準確、會跳過開頭靜音並正確切出 `"3"`；但即使指定 `--language zh` 仍輸出簡體中文（`language_code: "zho"`） |
| **Forced Alignment（`align`）** | ✅ 保留繁體與原標點 | 三者中最乾淨：準確切出 `"3"` 且能把發音（`1.08–1.32`）與逗號停頓（`1.32–1.62`）分開；但照文稿硬對齊，不能取代試聽或 ASR 抓錯／漏字 |

> 用量提示：跑完這組測試後立即查 `check`，`character_count` 顯示仍可能維持舊值（帳務用量計數有延遲更新），實際扣點仍以 ElevenLabs 帳單為準。

## 依你的 Agent

| Agent | 註冊（全域範圍，路線 A MCP） | 🖐️ 登入與檢查 | 實測 |
|---|---|---|---|
| Claude Code | `claude mcp add --transport http --scope user elevenlabs https://api.elevenlabs.io/v1/mcp` | `claude mcp list`；聊天輸入 `/mcp` 選 `elevenlabs` 完成授權。[官方操作](https://elevenlabs.io/mcp) | 待測 |
| Codex | 在 `~/.codex/config.toml` 加入 `[mcp_servers.elevenlabs]`，下一行填 `url = "https://api.elevenlabs.io/v1/mcp"`。 | 互動終端執行 `codex mcp login elevenlabs`。[Codex MCP 文件](https://learn.chatgpt.com/docs/extend/mcp?surface=cli) | 待測 |
| OpenCode | V2：`opencode mcp add elevenlabs --global --url https://api.elevenlabs.io/v1/mcp`。V1（如 `1.18.x`）：在 `~/.config/opencode/opencode.json` 的 `mcp` 加入 `"elevenlabs": {"type": "remote", "url": "https://api.elevenlabs.io/v1/mcp", "enabled": true}`。 | `opencode mcp auth elevenlabs`，再以 `opencode mcp list` 確認。[OpenCode MCP 文件](https://opencode.ai/docs/mcp-servers/) | 待測 |
| Antigravity 2.0 桌面 App | `~/.gemini/config/mcp_config.json` 的 `mcpServers` 加入 `"elevenlabs": {"serverUrl": "https://api.elevenlabs.io/v1/mcp"}`。 | Customizations → Installed → MCP Servers → **Authenticate**，瀏覽器核准後依畫面完成授權。[Antigravity MCP 文件](https://antigravity.google/docs/mcp#authenticate-a-server) | ✅ 2026-11-28（OAuth 授權、工具載入、`agents_list`、`account_get_usage`、`creative_get_flow_node_types`／`model_schema`） |

> 路線 B 腳本安裝位置隨各 agent 全域目錄而異：`~/.claude/skills/setup-elevenlabs/scripts/elevenlabs_api.py`、`~/.agents/skills/setup-elevenlabs/...`、`~/.config/opencode/skills/setup-elevenlabs/...`、`~/.gemini/config/skills/setup-elevenlabs/...`。

## 完成回報格式

```text
路線：A（官方 MCP）／ B（REST API）／ 雙軌
Agent／範圍：<名稱與範圍>
ElevenLabs MCP：<已註冊／已授權／工具清單已載入／不適用>
API Key：<已設定／未設定／不適用（不可顯示內容）>
唯讀驗證：<成功／未授權／待測（附方案與剩餘額度）>
生成與用量：<未執行／模型、用量與輸出路徑>
待完成：<步驟>
```

## 如果失敗，如何重來

1. **移除 MCP**：Claude Code `claude mcp remove elevenlabs -s user`（或 `-s local`）、Codex `codex mcp remove elevenlabs`、OpenCode 先 `opencode mcp logout elevenlabs` 再移除設定項目、Antigravity 於該 server ⋮ 選 **Delete**。
2. **撤銷授權與金鑰**：在 ElevenLabs 帳號設定撤銷對應 OAuth 連線；路線 B 則清除環境變數或刪除 `~/.elevenlabs.env` 的對應行，並於 ElevenLabs 後台刪除該 API Key。
3. 確認網址與資料駐留區域後，回到步驟二或步驟五重新設定。

## 常見問題

| 狀況 | 處理方式 |
|---|---|
| 設定後顯示需要驗證 | 到步驟三重新開啟該 agent 的 OAuth，瀏覽器完成後開新 session。 |
| 登入顯示 `invalid_client` 或無法註冊 OAuth 客戶端 | 確認端點是否適用該工作區，並檢查當前版本是否支援 OAuth CIMD。[ElevenLabs OAuth 說明](https://elevenlabs.io/docs/eleven-api/resources/mcp-server#connect-from-claude) |
| MCP 生成配音沒回傳逐字時間碼 | MCP 的 `creative_generate_speech` 不回傳 `alignment`；`creative_transcribe_audio` 僅回傳詞級 `words`。請改走路線 B（`tts`／`stt`／`align`）。 |
| API 回傳 `401` 或 `403` | `401` 可能是 `~/.elevenlabs.env`／`ELEVENLABS_BASE_URL` 有誤，或 Scoped Key 缺少權限（2026-11-28 實測回 `missing_permissions`：缺 `user_read`、`voices_read` 等）；`403` 多為方案不支援該音質或功能。 |
| 生成等待中，想再試一次 | 先用 MCP 查既有 Flow 進度；重複呼叫生成會再扣一次點數。[ElevenLabs 生成說明](https://elevenlabs.io/docs/eleven-api/resources/mcp-server#creative-tools) |

## 更新紀錄

| 日期 | 版本 | 內容 |
|---|---|---|
| 2026-11-27 | v0.1 | 四家共用官方遠端 MCP，加入 OAuth 註冊與唯讀驗收流程。OAuth 與生成待實測。 |
| 2026-11-28 | v0.2 | 補入 Antigravity 2.0 OAuth 與唯讀驗收實測結果（並確認 MCP 不帶 TTS `alignment`、STT 僅詞級 `words`）；新增路線 B（REST API＋`scripts/elevenlabs_api.py`＋`references/api.md`），支援 `~/.elevenlabs.env`、`/with-timestamps`、`scribe_v3` `character` 粒度與強制對齊。 |
| 2026-11-28 | v0.3 | 實測 `elevenlabs_api.py check` 與 `voices` 唯讀驗收通過（Creator 方案）；補入 Scoped Key 所需權限名稱及缺權限時實測回傳 `HTTP 401 missing_permissions`。 |
| 2026-11-28 | v0.4 | 實測繁體中文 `tts`（`eleven_v4`）、`stt`（`scribe_v3` `character`）與 `align` 逐字時間碼；記錄 `eleven_v4` 數字＋空白吸附、`scribe_v3` 輸出簡體、Forced Alignment 最乾淨及 Windows `--text-file` 建議。 |
| 2026-11-28 | v0.5 | 明定逐字時間碼優先走 REST API，新配音同步保存音檔與原生時間碼。 |
