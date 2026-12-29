---
name: setup-suno
description: 連接 Suno 官方 MCP，讓 agent 生成歌曲、翻唱、延長、分軌、轉 MIDI、分析節拍與歌詞時間碼，並管理與下載 Suno 歌曲庫。說「連接 Suno」「用 Suno 做歌」「Suno 生成音樂」時載入。
---

# 連接 Suno

完整教學見 `guides/09-連接-Suno.md`。

> Suno 官方遠端 MCP：`https://api.suno.com/mcp`（HTTP，瀏覽器登入 suno.com 帳號授權）。
> 不需安裝任何套件，也不需要 API Key。**生成會扣使用者的 Suno 點數**，下載可能扣下載額度。

## 步驟

1. **確認帳號**：問使用者是否已有 suno.com 帳號與方案（Free／Pro／Premier）。沒有就請他先到 suno.com 註冊，不代辦。
2. **檢查是否已註冊**：依下表先查現有設定，同名 `suno` 已存在就顯示差異、取得同意才改。
3. **註冊 MCP**（修改 agent 設定前先說明並取得同意，只新增 `suno` 一個 server，保留其他 server）：

| Agent | 做法 | 登入 |
|---|---|---|
| Claude Code | `claude mcp add --transport http --scope user suno https://api.suno.com/mcp` | 🖐️ 在 session 內 `/mcp` → `suno` |
| Codex | `codex mcp add suno --url https://api.suno.com/mcp` | 🖐️ `codex mcp login suno` |
| OpenCode | `opencode.json` 的 `mcp` 加 `"suno": {"type": "remote", "url": "https://api.suno.com/mcp", "enabled": true}` | 🖐️ `opencode mcp auth suno` |
| Antigravity | `~/.gemini/config/mcp_config.json` 的 `mcpServers` 加 `"suno": {"serverUrl": "https://api.suno.com/mcp"}` | 🖐️ Customizations → Installed → MCP Servers → Authenticate |

   - **Claude 桌面版的 Code 分頁沒有 `claude` 在 PATH**：Windows 用
     `Get-Process claude | Select-Object -ExpandProperty Path -Unique` 找附帶的 `...\claude-code\<版本>\...\claude.exe` 完整路徑執行。
     省略 `--scope user` 只對目前專案生效（local）。
   - Codex 在桌面 App 也可用 App 附帶的 `~/.codex/.sandbox-bin/codex.exe`；GUI：設定 → Integrations & MCP。
   - OpenCode 的寫法未實測，失敗時查官方文件的「remote MCP」欄位名，不要猜其他路徑；Antigravity 的 `serverUrl` 寫法已實測通過。
4. **🖐️ 登入**：上表的登入動作會開瀏覽器，**由使用者本人登入 suno.com 並核准**。不要求使用者貼 token 或 cookie。
   做完後多數 agent 要**開新 session** 工具才會出現。
5. **驗證（唯讀、不花點數）**：呼叫 `account-usage`，回報方案、`credits_remaining`、`download_credits_remaining`、
   `allowed_models`、`features`。只回報數字，不把帳號資料寫進 repo。
6. **功能測試（選做）**：先告知「會用掉一次生成的點數、產生 2 首」，取得同意後才呼叫 `audio-create`。

## 使用流程

| 想做的事 | 工具 | 成本 |
|---|---|---|
| 新歌（只給描述／給歌詞＋曲風） | `audio-create`（`description`，或 `lyrics`＋`style`＋`title`，兩種模式不可混用） | 每次 2 首，扣生成點數 |
| 等結果 | `audio-wait`，或 `audio-retrieve` 看 `status`（`streaming` 即可播） | 免費 |
| 翻唱換曲風／延長／混搭 | `audio-covers-create`／`audio-extensions-create`／`audio-mashups-create` | 扣點數 |
| 局部改詞、重做某段 | `audio-create` 帶 `reference_audio_ids`（只放那一首）＋`description` 說要改什麼 | 扣點數 |
| 分軌 | `audio-stems-create`：`two`（人聲＋伴奏）10 點、`twelve` 50 點 | 扣點數 |
| 轉 MIDI | `audio-midi`，10 點（已轉過的免費），需 Studio 方案 | 扣點數 |
| 照使用者的 MIDI 演奏 | `midi-upload-create` → 上傳 → `midi-upload-complete` → `audio-create` 帶 `midi_upload_id`（模型 `v6-wild`） | 扣點數 |
| 分析音訊（BPM／調性／拍號／拍點／分段） | `audio-analysis` | 免費 |
| 取得歌詞時間碼（逐字／詞起迄秒數） | `audio-lyrics-alignment` | 免費 |
| 歌曲庫、搜尋、播放清單、工作區 | `library-list`／`library-search`／`playlists-*`／`workspaces-*` | 免費 |
| 下載 | `audio-download`（`mp3`／`wav`） | 可能扣下載額度 |

- **模型**：預設 `v6.1`（使用者 2026-12-29 決定）；專案文件另有指定就照專案。`model` 要明確填，並告訴使用者用的是哪個。
  **每次送生成前先呼叫 `account-usage` 看 `allowed_models`**：有比預設更新的模型，先查它改了什麼、告訴使用者，問要不要改用，再送；帳號沒有 `v6.1` 就用清單裡能用的最新版。
- **下載**：先不帶 `confirm` 呼叫；回 `requires_credit` 就問使用者，同意後才帶 `confirm: true`。
  回 `processing` 就再呼叫一次 `audio-download`（不要改用 `audio-wait`）。
  拿到的 `url` 存到專案 `output/suno/`，檔名用歌名。
- **逐字時間碼**：Suno 歌曲優先用歌曲 ID 呼叫官方 `audio-lyrics-alignment`（0 點，無需先下載音檔），並保存原始 JSON。
  生成結果、`audio-retrieve` 和下載的 WAV／MP3 都不帶這份時間碼。
  首次讀取未對齊的歌會先回 `processing`（實測中文歌數秒內完成，最長可到 10 分鐘，回 `unavailable` 即停）。
  回傳已去掉方括號標籤但仍帶換行與標點，中文實測約 4–6% 為 2–3 字詞塊、跨段空檔前偶發尾字吸附到下一段開頭（時長 0 或極短），
  且模型唱錯字時仍回 `success: true`、`p_align: 1`，**不可用來檢查咬字或取代 ASR 聽寫／人工試聽**。
  需要每字獨立起迄時，沿用可用的官方單字時間，用 `Qwen3-ForcedAligner` 對齊實際音訊與確認過的歌詞，補多字詞塊、缺碼或異常字的區間，再核對前後起迄與實際起音。均分詞塊只能估算。Whisper／faster-whisper 可輔助聽寫與核對起音，仍要確認是否細到單字。
- **重試要帶 `idempotency_key`**：同一個 key 不會重複扣點；網路錯誤後直接重送不帶 key 可能付兩次。
- **歌詞與提示詞**：`description` 裡不可放歌曲 id 或連結，用歌名指稱參考歌曲。

## 安全規則

- 註冊 MCP、修改 agent 設定前先說明並取得同意；保留其他 server，同名先比對差異。
- 🖐️ 登入由使用者在瀏覽器完成；不索取、不貼上 token、cookie 或密碼。
- **每次會扣點數的呼叫前，說明要做幾次、各扣什麼**，取得同意才送出；一次要連發多首更要先確認總數。
- **`max_mode` 只在使用者點名「Max Mode」時才開**，而且只開在他指定的歌。
- 下載回 `requires_credit` 時一定先問，不自動帶 `confirm: true`。
- 只上傳使用者自己擁有權利的音訊與 MIDI；Suno 會做著作權檢查。
- 不把帳號資訊、歌曲 id 清單或下載連結寫進 repo；下載檔放 `output/`（不進 git）。
- 沒有刪除歌曲的工具；要刪請使用者到 suno.com 自己操作。

## 復原

依 agent 移除 `suno` server（Claude Code `claude mcp remove suno -s user`、Codex `codex mcp remove suno`、
OpenCode／Antigravity 刪掉設定檔中那一段並重新驗證 JSON）。要撤銷授權，請使用者到 suno.com 帳號設定移除已連線的應用。

## 回報

各 agent 的註冊狀態（server 名、範圍、是否已登入）、`account-usage` 的方案與剩餘點數、
功能測試是否執行與花了多少點數、下載檔案的位置、仍需使用者完成的步驟。
