---
name: setup-flow
description: 連接 Google Flow（flow.google.com）：用官方 chrome-devtools MCP 接上使用者已登入的 Chrome，讓 agent 上傳圖片、掛素材、填提示詞、送出生成並下載影片。說「連接 Flow」「連接 Google Flow」「讓 agent 操作 Flow」「Flow 上傳首幀」時載入。
---

# 連接 Google Flow

完整教學見 `guides/11-連接-Google-Flow.md`。

> Flow 沒有公開 API，agent 透過官方 `chrome-devtools-mcp`（Chrome DevTools 團隊，Apache-2.0）操作使用者的 Chrome。
> 版本鎖 `1.15.0`（2026-12-06 實測），加 `--autoConnect` 連上正在用的 Chrome（需 Chrome 144 以上）。
> **生成影片會扣 Google Flow 點數**；遠端偵錯會讓 agent 看得到整個瀏覽器的分頁與登入狀態。

## 步驟

1. **確認帳號與瀏覽器**：問使用者是否有可用 Flow 的 Google AI 方案（Plus／Pro／Ultra）。查 Chrome 版本（Windows：
   `(Get-Item "$env:ProgramFiles\Google\Chrome\Application\chrome.exe").VersionInfo.ProductVersion`），低於 144 請使用者先更新。
2. **🖐️ 專用 Chrome 設定檔**：請使用者另開一個 Chrome 設定檔，只登入 Flow 用的 Google 帳號。
   為什麼：遠端偵錯開的是整個瀏覽器，日常設定檔裡的信箱、網銀分頁 agent 都看得到。
3. **檢查是否已註冊**：Claude Code `claude mcp get chrome-devtools`、Codex `codex mcp list`、OpenCode `opencode mcp list`、
   Antigravity 讀 `~/.gemini/config/mcp_config.json`。同名已存在就顯示差異，取得同意才改。
4. **註冊 MCP**（修改 agent 設定前先說明並取得同意，只新增 `chrome-devtools` 一個 server，保留其他 server）：

| Agent | 做法 |
|---|---|
| Claude Code | `claude mcp add chrome-devtools --scope user -- npx -y chrome-devtools-mcp@1.15.0 --autoConnect` |
| Codex | `codex mcp add chrome-devtools -- npx -y chrome-devtools-mcp@1.15.0 --autoConnect`，或 `~/.codex/config.toml` 加 `[mcp_servers.chrome-devtools]`：`command = "npx"`、`args = ["-y", "chrome-devtools-mcp@1.15.0", "--autoConnect"]` |
| OpenCode | 全域 `opencode.json` 的 `mcp` 加 `"chrome-devtools": {"type": "local", "command": ["npx", "-y", "chrome-devtools-mcp@1.15.0", "--autoConnect"], "enabled": true}` |
| Antigravity | `~/.gemini/config/mcp_config.json` 的 `mcpServers` 加 `"chrome-devtools": {"command": "npx", "args": ["-y", "chrome-devtools-mcp@1.15.0", "--autoConnect"]}` |

   - Windows 上 `command` 找不到 `npx` 時改成 `npx.cmd`。Claude 桌面版 Code 分頁沒有 `claude` 在 PATH：用
     `Get-Process claude | Select-Object -ExpandProperty Path -Unique` 找附帶的 `claude.exe` 完整路徑。
   - **不要加 `--allow-unrestricted-paths`**：上傳一律經系統暫存資料夾中轉（步驟 8）。
   - 只有 Claude Code 這條寫法實測過；其他三家失敗時查官方文件的「本機 stdio MCP」欄位名，不要猜其他路徑。
   - 加完後多數 agent 要**開新 session** 工具才會出現。
5. **🖐️ 開遠端偵錯**：請使用者在專用設定檔打開 `chrome://inspect/#remote-debugging`，勾選
   **Allow remote debugging for this browser instance**，並在 `flow.google.com` 開一個專案。
6. **🖐️ 允許連線**：第一次呼叫工具時 Chrome 會跳確認視窗，請使用者按允許。**每次 MCP 重新啟動都會再跳一次**；
   沒按的話工具等 60 秒逾時，按完再呼叫一次即可。
7. **驗證（唯讀、不花點數）**：`list_pages` 找到 `flow.google.com/project/...` 分頁，`select_page` 選它，`take_snapshot`
   確認已登入。只操作這一頁，不碰其他分頁。
8. **上傳測試（不花點數）**：
   - 圖片先複製到系統暫存資料夾（MCP 只准上傳那裡的檔，專案路徑會被擋 `Access denied`），檔名取有意義的英數名稱：
     PowerShell `New-Item -ItemType Directory -Force "$env:TEMP\flow_upload"; Copy-Item <圖> "$env:TEMP\flow_upload\<名稱>.png"`；
     macOS／Linux 用 `$TMPDIR`／`/tmp`。
   - `click` 右上「新增媒體」選單，對選單裡的「上傳」項目呼叫 `upload_file`（參數 `filePaths` 是陣列）。
     **不要先 `click`「上傳」**，那會開出 agent 碰不到的系統檔案視窗。
   - ⚠️ 同一個專案第一次上傳會跳「這張圖像的使用權」，這是同意 Google 的使用限制政策：**請使用者自己按「我同意」**。
   - 等進度百分比消失，圖出現在「所有媒體」即成功。

## 操作 Flow

| 想做的事 | 做法 |
|---|---|
| 把圖掛上提示詞 | 提示詞框左下「＋」→ 素材清單的項目名稱就是檔名（`<名稱>.png 圖像`），**點一下檔名就掛上並關閉面板**；用名稱找，不靠排序位置 |
| 填提示詞 | `fill` 提示詞框；長提示詞從檔案讀入，避免長對話壓縮截斷 |
| 選模型與參數 | 提示詞框的設定：模型（2026-12-05 起剩 `Omni 1.2 Flash`、`Veo 3.1 - Lite`）、比例、片長、數量鎖 `x 1`（圖像模式預設 `x 2`） |
| 送出生成 | 「開始生成」→ 看到「這會消耗 X 點」→ ⚠️ 回報點數、取得同意後只按單次「核准」 |
| 等結果 | 隔 30–45 秒 `take_snapshot` 看進度，不要連續狂查 |
| 下載 | 影片的「下載媒體」→ `1080p 已提升畫質`（不另扣點）；一次下載一段，檔案進使用者的下載資料夾 |

- 開專案時右上角的帳戶面板可能是展開的，會擋住點擊、裡面有「登出所有帳戶」：按面板右上 ✕（`選擇帳戶面板` 按鈕），`Escape` 關不掉。
  其他展開的選單擋住按鈕時先按 `Escape`。
- 一次只送一段，生成完、下載完才送下一段；連續送出會被判「偵測到異常活動」而失敗。
- 實測點數（以介面為準）：`Omni 1.2 Flash` 約每秒 3 點（4 秒 12 點、8 秒 24 點）；Flow 內建生圖不扣點。

## 安全規則

- 註冊 MCP、修改 agent 設定前先說明並取得同意；保留其他 server，同名先比對差異。
- 🖐️ 專用設定檔、開遠端偵錯、允許連線、登入 Google 都由使用者完成；不索取密碼、cookie 或驗證碼。
- 只操作 Flow 專案分頁；不讀、不點其他分頁，不碰帳戶面板裡的升級、登出、訂閱等項目。
- **每次會扣點數的送出前，說明要做幾段、各扣幾點**，取得同意才按單次「核准」，不按「一律核准」，不改「生成前需確認」設定。
- ⚠️ 服務條款、使用權確認由使用者自己按；使用者明確授權後才可代按。
- 遇到 reCAPTCHA、登入驗證或「偵測到異常活動」立刻停手交給使用者，不嘗試繞過；不改寫網頁的檔案選擇行為。
- 只上傳使用者有權使用的圖片；不把帳號資訊、專案網址寫進 repo。
- 刪除 Flow 裡的素材或專案前必須再次確認；預設請使用者自己刪。

## 復原

1. 移除 server：Claude Code `claude mcp remove chrome-devtools -s user`、Codex `codex mcp remove chrome-devtools`、
   OpenCode／Antigravity 刪掉設定檔中那一段並驗證 JSON 合法。
2. 🖐️ 請使用者回 `chrome://inspect/#remote-debugging` 取消勾選。
3. 刪掉暫存資料夾 `flow_upload`。

## 回報

各 agent 的註冊狀態（server 名、範圍）、Chrome 版本、是否連上 Flow 分頁、上傳測試結果（有無使用權確認、異常活動）、
花了多少點數（未生成就寫 0）、仍需使用者完成的步驟（例如用完關閉遠端偵錯）。
