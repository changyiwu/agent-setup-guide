---
title: 'AI Agent 懶人包 #09：連接 Suno'
date: '2026-11-28'
type: 懶人包
version: v0.3
status: 實測中（Claude Code／Antigravity 2.0 已實測連線與唯讀分析工具；生成與 Codex／OpenCode 待實測）
tags:
  - 懶人包
  - Suno
  - 音樂生成
  - MCP
---

# AI Agent 懶人包 #09：連接 Suno

> 版本：v0.4｜更新日期：2026-11-28｜主要適用：Claude Code、Antigravity 2.0（已實測連線與分析）；Codex、OpenCode 待實測

## 這份懶人包會幫你做什麼？

- 把 Suno 官方的遠端 MCP 接到你的 agent，用瀏覽器登入 suno.com 帳號，不需要 API Key
- 用一句話或自己的歌詞讓 agent 生成歌曲，也能翻唱換曲風、延長、混搭、局部改詞
- 分軌（人聲／伴奏，或 12 軌）、轉 MIDI，或上傳你自己的 MIDI 讓 Suno 照著演奏
- 查詢、整理你的 Suno 歌曲庫與播放清單，下載 mp3／wav 到專案的 `output/suno/`

## 為什麼是 Suno MCP，不是 #07 ComfyUI？

| | #07 ComfyUI（本機） | #09 Suno（雲端） |
|---|---|---|
| 成本 | 電費與顯卡 | 扣 Suno 點數（依方案每月重置） |
| 需求 | NVIDIA 顯卡、下載數十 GB 模型 | 只要 suno.com 帳號 |
| 中文歌唱 | YuE2 會被唱成粵語（#07 實測） | 未實測 |
| 照旋律 | YuE2／ACE-Step 能否逐音照譜未確定 | 可上傳 MIDI 給 `v6-wild` 照著演奏（未實測） |
| 隱私 | 完全不離開本機 | 歌詞、音訊都上傳到 Suno |

兩者不互相取代：要離線、要可重現的工作流程用 #07；要成品品質、中文流行歌、少折騰用 #09。

## 先備條件

- [ ] suno.com 帳號（Free 也能連；分軌、MIDI、Max Mode 等功能依方案開放）
- [ ] 可加遠端 HTTP MCP 的 agent
- [ ] 能開瀏覽器完成登入

## 完成標準

- [ ] agent 的 MCP 清單看得到 `suno`，狀態為已連線（不是「需要登入」）
- [ ] `account-usage` 回傳方案與剩餘點數
- [ ] （選做）生成一次並取得可播放的 `song_url`

## 執行原則（給 AI Agent）

- 修改 agent 設定前先說明並取得同意；只加 `suno` 這一個 server，保留其他設定
- 🖐️ 登入一律由使用者在瀏覽器完成，不索取 token、cookie 或密碼
- **生成、翻唱、延長、混搭、分軌、轉 MIDI 都會扣點數**：每次送出前說明要做幾次、扣什麼，取得同意
- `max_mode` 只在使用者點名 Max Mode 時才開
- 下載回 `requires_credit` 時先問，同意才帶 `confirm: true`
- 不把帳號資料、歌曲 id 清單或下載連結寫進 repo

## 步驟零：環境檢查

> 開始前先自動確認以下項目。任何一項不符合，先告知使用者問題所在並引導解決後再繼續。
> **不要跳過任何一項，不要假設環境正常。**

1. **確認作業系統**（Windows / macOS / Linux）
2. **確認網路連線正常**，能連到 `https://api.suno.com`
3. **確認目前的 agent**，並找到它的 CLI 或設定檔（見〈依你的 Agent〉）
4. **檢查是否已註冊過 `suno`**：Claude Code `claude mcp get suno`、Codex `codex mcp list`、OpenCode `opencode mcp list`、
   Antigravity 讀 `~/.gemini/config/mcp_config.json`

> 全部通過後告知：「環境檢查完成，開始執行。」

## 步驟一：註冊 Suno MCP

伺服器網址只有一個：`https://api.suno.com/mcp`。各 agent 的寫法見〈依你的 Agent〉。

**Claude Code 桌面版的坑**：Code 分頁的 PowerShell 裡沒有 `claude` 指令（2026-11-23 在本機確認）。
App 附帶了一份 CLI，用執行中的行程找出路徑：

```powershell
Get-Process -Name claude* | Select-Object -ExpandProperty Path -Unique
```

會看到 `...\AppData\Local\Claude-Data\claude_<id>\claude-code\<版本>\<hash>\claude.exe`，用完整路徑執行 `mcp add`。
版本更新後路徑會變，不要寫死在腳本裡。

**範圍**：`claude mcp add` 預設是 `local`，只在目前專案生效；要每個專案都能用就加 `--scope user`。

失敗怎麼辦：

- `Needs authentication` 不是失敗，是還沒登入，繼續步驟二
- 指令找不到 → 依上面的方法找完整路徑；Codex 用 `~/.codex/.sandbox-bin/codex.exe`
- 同名 `suno` 已存在 → 顯示現值與新值的差異，取得同意後先 `remove` 再 `add`

## 步驟二：🖐️ 登入 suno.com

| Agent | 怎麼開登入 |
|---|---|
| Claude Code | 在 session 輸入 `/mcp`，選 `suno` |
| Codex | `codex mcp login suno` |
| OpenCode | `opencode mcp auth suno` |
| Antigravity | Customizations → Installed → MCP Servers → `suno` 旁的 Authenticate |

會開瀏覽器到 Suno，由你本人登入並核准連線。**為什麼要手動**：這是 OAuth 授權，agent 的執行環境不是互動式終端，
也不該經手你的帳號密碼。完成後**開新 session**，工具清單才會出現 `suno` 的工具（約 60 個）。

## 步驟三：唯讀驗證

請 agent 呼叫 `account-usage`。這個呼叫不花點數，會回傳：

- `plan`：方案名稱與週期
- `credits_remaining`／`monthly_limit`：生成點數
- `download_credits_remaining`：下載額度
- `visuals_credits_remaining`：圖像與影片點數
- `allowed_models`：可指定的模型（例：`v6-mini`、`v6`、`v6-wild`）
- `features`：方案開放的功能（`generate.stems`、`audio.midi`、`controls.advanced`…）

## 步驟四：生成第一首（選做，會扣點數）

1. agent 先說明「會用掉一次生成、產生 2 首」，你同意後才送出
2. `audio-create` 有兩種模式，不可混用：
   - **簡單模式**：只給 `description`（例：「輕快的中文流行歌，關於下班騎腳踏車」），歌詞與曲風由 Suno 寫
   - **自訂模式**：給 `lyrics`，通常加上 `style` 與 `title`
3. 用 `audio-wait` 或 `audio-retrieve` 等結果，`status` 變成 `streaming` 就能用 `song_url` 試聽
4. 要存檔就用 `audio-download`，存到專案 `output/suno/`

## 進階功能

| 功能 | 工具 | 注意 |
|---|---|---|
| 翻唱換曲風 | `audio-covers-create` | 原曲歌詞**不會**自動帶過去，要保留人聲就把歌詞一起傳 |
| 延長 | `audio-extensions-create` | |
| 兩首混搭 | `audio-mashups-create` | |
| 局部改詞、重做一段、加減樂器 | `audio-create`＋`reference_audio_ids` | 只放那一首；改超過 5 處會整首重唱 |
| 分軌 | `audio-stems-create` | `two` 10 點、`twelve` 50 點；分出的軌也會進歌曲庫 |
| 轉 MIDI | `audio-midi` | 10 點、需 Studio 方案；轉過的再取免費 |
| 照 MIDI 演奏 | `midi-upload-*` → `audio-create` 帶 `midi_upload_id` | 只能用 `v6-wild`；要先過著作權檢查 |
| 進階滑桿 | `controls`（`weirdness`、`style_influence`、`variety`…） | 需 `controls.advanced` |
| 語音、音效、聲音 | `speech-create`、`sounds-create`、`voices-*` | |
| 封面圖、影片 | `image-create`、`video-create`、`visuals-*` | 扣 visuals 點數 |
| 音訊分析 | `audio-analysis` | 免費（0 點數）；從音訊實測 BPM、調性、拍號、分段（`sections`）、拍點與小節拍位（`bar_position`）、標籤（已實測） |
| 歌詞時間碼 | `audio-lyrics-alignment` | 免費（0 點數）；取得字／詞起迄時間碼。首度讀取先回 `processing`，實測中文歌數秒內完成（最長可到 10 分鐘，回 `unavailable` 即停） |

**時間碼補充**：`audio-retrieve` 只回傳純文字 `metadata.lyrics`，下載的 WAV 不含歌詞與時間碼、MP3 也只含純文字 `USLT`（無同步 `SYLT`），要時間碼需呼叫 `audio-lyrics-alignment`。在 3 首中文饒舌歌實測中，字元序列與歌詞一致、起點與本地 `Qwen3-ForcedAligner` 中位差 49–59 ms 且不被前奏和聲（yeah）拉歪，也已濾除方括號標籤；但仍有三點限制：(1) 約 4–6% 為 2–3 字詞塊且夾帶 `\n`／標點；(2) 跨段空檔前偶發尾字吸附到下一段開頭（0 秒或數十毫秒）；(3) 模型唱錯字時仍回傳 `success: true`、`p_align: 1`，**只能輔助或替代強制對齊，不能取代 ASR 聽寫或人耳試聽來抓唱錯／漏字**。

**需要每個漢字的起迄時，先取官方時間碼，再補有問題的區間。** 歌曲完成後，直接用歌曲 ID 呼叫 `audio-lyrics-alignment`（0 點，無需先下載音檔），並保存原始 JSON。沿用可用的官方單字時間。遇到多字詞塊、缺碼或時間明顯異常的字，用實際採用的音訊與核對過的歌詞跑 `Qwen3-ForcedAligner`，補入對應字的時間，再檢查前後順序、重疊和實際起音。依字數均分只適合估算。Whisper／faster-whisper 可輔助聽寫或核對起音，字幕採用前要確認每個字都有各自的時間。官方資料無法使用或音檔已剪接時，對實際採用的音檔重跑強制對齊。

**重試要帶 `idempotency_key`**：同一個 key 在 24 小時內重送只會拿回原本的結果，不會重複扣點。

## 依你的 Agent

| Agent | 註冊 | 登入 | 實測 |
|---|---|---|---|
| Claude Code | `claude mcp add --transport http --scope user suno https://api.suno.com/mcp` | `/mcp` | ✅ 2026-11-23（local 範圍） |
| Claude 桌面版／網頁版（一般對話） | 自訂 → 連接器 → ＋ → 新增自訂連接器，名稱 `Suno`、填網址 | 按「連接」 | 未測 |
| Codex | `codex mcp add suno --url https://api.suno.com/mcp`，或 GUI 設定 → Integrations & MCP | `codex mcp login suno` | 未測 |
| OpenCode | `opencode.json`：`"mcp": {"suno": {"type": "remote", "url": "https://api.suno.com/mcp", "enabled": true}}` | `opencode mcp auth suno` | 未測 |
| Antigravity 2.0 桌面 App | `~/.gemini/config/mcp_config.json`：`"mcpServers": {"suno": {"serverUrl": "https://api.suno.com/mcp"}}` | Customizations → Installed → MCP Servers → Authenticate | ✅ 2026-11-28（連線、`account-usage`、唯讀查詢／分析工具） |

Suno 官方說明另列了 Gemini、ChatGPT、Cursor 的做法，見
[How do I connect Suno MCP to an AI assistant?](https://help.suno.com/en/articles/14551425)。

## 完成回報格式

```
✅ Suno MCP 連接完成
- Agent：<名稱>，server 名 suno，範圍 <user/local>
- 登入：已連線
- 方案：<方案名>，生成點數剩 <N>／<月上限>，下載額度剩 <N>
- 可用模型：<allowed_models>
- 功能測試：<未執行／已執行，花費 N 點，song_url 可播放>
- 下載檔：<output/suno/... 或無>
- 仍需你完成：<無／…>
```

## 如果失敗，如何重來

1. 移除設定：Claude Code `claude mcp remove suno -s <user|local>`、Codex `codex mcp remove suno`、
   OpenCode／Antigravity 刪掉設定檔中 `suno` 那一段（先備份、刪完驗證 JSON 合法）
2. 撤銷授權：到 suno.com 帳號設定移除已連線的應用
3. 回到步驟一重新註冊

## 常見問題

| 問題 | 原因與解法 |
|---|---|
| 狀態一直是 `Needs authentication` | 還沒完成步驟二；Claude Code 要在 session 裡跑 `/mcp` |
| 登入完還是看不到工具 | 開新 session，MCP 工具清單在 session 開始時載入 |
| 403 `feature_not_on_plan` | 方案沒有這個功能（例如 MIDI 需要 Studio） |
| 402 `insufficient_credits` | 點數用完，等月初重置或升級方案 |
| 429 `rate_limited` | 呼叫太快，放慢；`daily_limit_exceeded` 要等隔天 |
| 下載回 `requires_credit` | 這首下載要扣額度，確認後帶 `confirm: true` 再呼叫 |
| 用 API Key 不行嗎？ | 部分功能（歌曲庫、下載、分軌）只接受 suno.com 帳號登入，API Key 會 403 |

## 更新紀錄

| 日期 | 版本 | 內容 |
|---|---|---|
| 2026-11-23 | v0.1 | 初版：依 Suno 官方說明與 MCP 工具描述撰寫；Claude Code 實測註冊、登入與 `account-usage` |
| 2026-11-28 | v0.2 | 依外部實測資料補入免費分析工具 `audio-analysis` 與 `audio-lyrics-alignment`，並註記下載檔不含逐字時間碼（中文歌待實測） |
| 2026-11-28 | v0.3 | Antigravity 2.0 實測連線與 `account-usage`、`audio-retrieve`、`audio-analysis`、`audio-lyrics-alignment`；補入中文歌對齊實測（粒度、段尾吸附、唱錯字仍回 `p_align: 1`） |
| 2026-11-28 | v0.4 | 明定逐字時間碼優先採用 Suno 官方對齊，多字詞塊或異常區間用 Qwen 強制對齊補齊，Whisper 用於輔助核對 |
