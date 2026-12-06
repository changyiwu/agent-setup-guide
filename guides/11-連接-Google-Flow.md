---
title: 'AI Agent 懶人包 #11：連接 Google Flow'
date: '2026-12-06'
type: 懶人包
version: v0.1
status: 實測中（Claude Code 端實測連線、上傳與掛素材；生成下載與 Codex／OpenCode／Antigravity 待實測）
tags:
  - 懶人包
  - Google Flow
  - 影片生成
  - MCP
  - chrome-devtools
---

# AI Agent 懶人包 #11：連接 Google Flow

> 版本：v0.1｜更新日期：2026-12-06｜主要適用：Claude Code（已實測連線與上傳）；Codex、OpenCode、Antigravity 待實測

## 這份懶人包會幫你做什麼？

- 用 Chrome 官方的 `chrome-devtools-mcp` 把 agent 接到你已登入 Google Flow（`flow.google.com`）的 Chrome
- 讓 agent 自己上傳首幀、尾幀等圖片，不必再由你手動拖檔
- 讓 agent 把素材掛上提示詞、填提示詞、在你同意點數後送出生成、下載 1080p 影片
- 全程保留人工關卡：服務條款、扣點數、人機驗證都由你決定

## 為什麼用 chrome-devtools MCP？

Flow 沒有公開 API，只能透過瀏覽器操作。

| 做法 | 結果 |
|---|---|
| 瀏覽器擴充功能點網頁 | 上傳要走作業系統的檔案視窗，agent 點不到；改寫網頁的檔案選擇行為會被 Flow 判「偵測到異常活動」 |
| 第三方 Flow MCP（例：`google-flow-mcp` 0.2.3） | 據上游實測寫死舊網址與英文介面，繁體中文 Flow 會卡住逾時 |
| **官方 `chrome-devtools-mcp`** | `upload_file` 在檔案視窗出現前就把檔案交給網頁；2026-12-06 實測兩張圖都沒觸發異常 |

## 先備條件

- [ ] 可用 Flow 的 Google AI 方案（Plus／Pro／Ultra；Pro 每月約 1,000 點）
- [ ] Google Chrome 144 以上（`--autoConnect` 需要）
- [ ] Node.js（`npx` 叫得動；見 #00 環境建置）
- [ ] 一個**專用的 Chrome 設定檔**，只登入 Flow 用的 Google 帳號

## 完成標準

- [ ] agent 的 MCP 清單看得到 `chrome-devtools`
- [ ] `list_pages` 列得出你的 Flow 專案分頁
- [ ] 一張測試圖成功上傳到 Flow 專案的「所有媒體」，沒有出現異常活動或人機驗證

## 執行原則（給 AI Agent）

- 修改 agent 設定前先說明並取得同意；只加 `chrome-devtools` 這一個 server，保留其他設定
- 🖐️ 專用設定檔、開遠端偵錯、允許連線、同意服務條款都由使用者完成
- 只操作 Flow 專案分頁，不讀、不點其他分頁
- **每次送出生成前說明要做幾段、扣幾點**，取得同意後只按單次「核准」
- 遇到人機驗證、登入驗證或「偵測到異常活動」立刻停手交給使用者，不嘗試繞過
- 不把帳號資訊、Flow 專案網址寫進 repo

## 步驟零：環境檢查

> 開始前先自動確認以下項目。任何一項不符合，先告知使用者問題所在並引導解決後再繼續。
> **不要跳過任何一項，不要假設環境正常。**

1. **確認作業系統**（Windows / macOS / Linux）
2. **確認網路連線正常**，能開 `https://flow.google.com`
3. **確認 Node.js**：`node --version`、`npx --version`
4. **確認 Chrome 版本 ≥ 144**：Windows `(Get-Item "$env:ProgramFiles\Google\Chrome\Application\chrome.exe").VersionInfo.ProductVersion`；macOS／Linux `google-chrome --version`
5. **檢查是否已註冊過 `chrome-devtools`**（見〈依你的 Agent〉）

> 全部通過後告知：「環境檢查完成，開始執行。」

## 步驟一：🖐️ 準備專用 Chrome 設定檔

Chrome 右上角頭像 → 新增 → 建立一個新設定檔，只登入要用 Flow 的 Google 帳號。

**為什麼要另開**：遠端偵錯開放的是整個瀏覽器。2026-12-06 實測時用的是日常設定檔，連上後 MCP 列出 109 個分頁，
包括信箱、雲端硬碟、購物網站；agent 雖然只碰 Flow 那一頁，但沒必要讓它看得到。

## 步驟二：註冊 MCP

伺服器只有一個：`npx -y chrome-devtools-mcp@1.15.0 --autoConnect`。各 agent 的寫法見〈依你的 Agent〉。

- 版本鎖 `1.15.0`，升級前先照本篇重測一次上傳
- 不要加 `--allow-unrestricted-paths`：預設只准上傳系統暫存資料夾的檔案，這是保護，不是障礙
- 加完開新 session，工具清單才會出現 `chrome-devtools` 的工具（約 35 個，包括 `list_pages`、`take_snapshot`、`click`、`upload_file`）

失敗怎麼辦：

- `npx` 找不到 → Windows 把 `command` 改成 `npx.cmd`，或確認 Node.js 在 PATH
- 同名已存在 → 顯示現值與新值差異，取得同意後先移除再加

## 步驟三：🖐️ 開啟遠端偵錯並允許連線

1. 在專用設定檔打開 `chrome://inspect/#remote-debugging`，勾選 **Allow remote debugging for this browser instance**
2. 在 `flow.google.com` 開一個專案（測試時建議開空白專案）
3. agent 第一次呼叫工具時，Chrome 跳出確認視窗 → 按允許

**每次 MCP 重新啟動（例如重開 agent）都會再跳一次。** 沒按的話工具會等 60 秒後報「timed out waiting for the browser connection」，
按完請 agent 再呼叫一次就好。

## 步驟四：唯讀驗證

請 agent `list_pages`，找到 `flow.google.com/project/...` 分頁並 `select_page`，再 `take_snapshot`。
看到專案名稱、「新增媒體」按鈕、提示詞框就代表連上了。

## 步驟五：上傳測試（不花點數）

1. 圖片先複製到系統暫存資料夾的 `flow_upload/`，檔名取有意義的英數名稱
2. agent `click` 右上「新增媒體」，對選單裡的「上傳」呼叫 `upload_file`（參數 `filePaths` 是陣列）
3. 同一個專案第一次上傳會跳「這張圖像的使用權」，**由你自己按「我同意」**；第二張起不再跳
4. 進度百分比消失、圖出現在「所有媒體」就成功

**為什麼不能先點「上傳」**：直接 `click` 會開出系統檔案視窗，選單收起來、什麼都沒上傳；`upload_file` 會在檔案視窗出現前攔下並交檔。

## 步驟六：生成與下載（會扣點數）

1. 提示詞框左下「＋」打開素材面板。清單項目名稱就是檔名，點一下就掛上提示詞並關閉面板（實測不必再按「新增至提示詞」）
2. 設定模型、比例、片長、數量 `x 1`，填提示詞
3. 「開始生成」→ 看到「這會消耗 X 點」→ agent 回報點數，你同意後按單次「核准」
4. 生成完「下載媒體」→ `1080p 已提升畫質`，檔案進下載資料夾
5. 一段做完才送下一段

> 步驟六透過 MCP 送出與下載尚未實測；點數與模型以下表為 2026-12 的快照，以 Flow 介面為準。

| 項目 | 實況 |
|---|---|
| 影片模型 | `Omni 1.2 Flash`（預設）、`Veo 3.1 - Lite`（只出 720p）；2026-12-05 起停用 `Omni 1.1 Flash`、`Veo 3.1 Fast／Quality` |
| 點數 | `Omni 1.2 Flash` 約每秒 3 點（4 秒 12 點、8 秒 24 點），1080p 提升畫質不另扣點 |
| 生圖 | Flow 內建生圖不扣點；圖像模式預設一次 `x 2`，記得改 `x 1` |
| 下載 | 介面要求不要同時提升多項畫質，一次下載一段 |

## 依你的 Agent

| Agent | 註冊 | 實測 |
|---|---|---|
| Claude Code | `claude mcp add chrome-devtools --scope user -- npx -y chrome-devtools-mcp@1.15.0 --autoConnect` | ✅ 2026-12-06 以同參數的 stdio 連線實測連線、上傳、掛素材（未用 `claude mcp add` 註冊） |
| Codex | `codex mcp add chrome-devtools -- npx -y chrome-devtools-mcp@1.15.0 --autoConnect`，或 `~/.codex/config.toml`：`[mcp_servers.chrome-devtools]`、`command = "npx"`、`args = ["-y", "chrome-devtools-mcp@1.15.0", "--autoConnect"]` | 未測 |
| OpenCode | 全域 `opencode.json`：`"mcp": {"chrome-devtools": {"type": "local", "command": ["npx", "-y", "chrome-devtools-mcp@1.15.0", "--autoConnect"], "enabled": true}}` | 未測 |
| Antigravity 2.0 桌面 App | `~/.gemini/config/mcp_config.json`：`"mcpServers": {"chrome-devtools": {"command": "npx", "args": ["-y", "chrome-devtools-mcp@1.15.0", "--autoConnect"]}}` | 未測（路徑沿用上游 shanshiba-workflow-flow 的安裝腳本） |

檢查是否已註冊：Claude Code `claude mcp get chrome-devtools`、Codex `codex mcp list`、OpenCode `opencode mcp list`、
Antigravity 讀 `~/.gemini/config/mcp_config.json`。

## 完成回報格式

```
✅ Google Flow 連接完成
- Agent：<名稱>，server 名 chrome-devtools，範圍 <user/local>
- Chrome：<版本>，專用設定檔：<是／否>
- 連線：<已連上 Flow 專案分頁>
- 上傳測試：<成功／失敗>，使用權確認：<出現並由使用者同意／未出現>，異常活動：<無／有>
- 花費點數：<0 或 N>
- 仍需你完成：<用完回 chrome://inspect/#remote-debugging 取消勾選／…>
```

## 如果失敗，如何重來

1. 移除設定：Claude Code `claude mcp remove chrome-devtools -s <user|local>`、Codex `codex mcp remove chrome-devtools`、
   OpenCode／Antigravity 刪掉設定檔中那一段（先備份、刪完驗證 JSON 合法）
2. 回 `chrome://inspect/#remote-debugging` 取消勾選，關掉專用設定檔的 Chrome 再重開
3. 刪掉暫存資料夾 `flow_upload/`
4. 回到步驟二

## 常見問題

| 問題 | 原因與解法 |
|---|---|
| `timed out waiting for the browser connection` | Chrome 的允許視窗沒按，或沒勾遠端偵錯；按完再呼叫一次 |
| `Access denied` 上傳失敗 | 檔案不在系統暫存資料夾；先複製到 `flow_upload/` |
| 點了「上傳」沒反應 | 要對「上傳」呼叫 `upload_file`，不是 `click` |
| 按鈕點不到（`did not become interactive`） | 有面板或選單擋著；帳戶面板按 ✕，其他選單按 `Escape` |
| 掛錯圖 | 用檔名點選，送出前截圖確認；素材多時預覽可能停在舊圖 |
| 「偵測到異常活動」 | 停手交給使用者；之後一次只送一段 |
| 會不會被當成機器人？ | 2026-12-06 上傳兩張、掛素材都沒觸發；透過 MCP 送出生成尚未實測 |

## 更新紀錄

| 日期 | 版本 | 內容 |
|---|---|---|
| 2026-12-06 | v0.1 | 初版：參考 mathruffian-dot/shanshiba-workflow-flow 的 Flow 路線，在本機以 `chrome-devtools-mcp@1.15.0 --autoConnect` 實測連線、上傳兩張圖（使用權確認只在第一次）、用檔名掛素材；生成下載與其他三家待實測 |
