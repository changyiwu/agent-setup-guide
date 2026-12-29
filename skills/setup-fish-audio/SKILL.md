---
name: setup-fish-audio
description: 連接 Fish Audio 的 REST API（API Key，配音附時間碼、語音轉錄、查聲音）與官方遠端 MCP（OAuth）。說「連接 Fish Audio」「設定 Fish Audio API」「用 Fish Audio 配音」「Fish Audio 轉錄」「Fish Audio MCP」時載入。
---

# 連接 Fish Audio

完整教學見 `guides/11-連接-Fish-Audio.md`。

## 先選路線

| 路線 | 適合情境 | 登入 | 扣哪一邊 |
|---|---|---|---|
| **A：REST API（已有 API Key 時預設）** | 配音同時拿時間碼、轉錄、腳本批次；有免費模型 `s3-pro-free` | `FISH_API_KEY` | API credit（美元） |
| **B：官方遠端 MCP** | 對話中找聲音、克隆聲音、圖片與影片、有聲書專案 | 🖐️ 瀏覽器 OAuth，不用 Key | 先扣方案點數；配音與轉錄在點數不足時可能改扣 API credit |

- 官方另有命令列工具 `fa`、Python／JavaScript／Go SDK，以及教 agent 寫程式的官方技能（`npx skills add fishaudio/docs`）。使用者要開發程式或點名時才用，本技能不安裝。
- App 的 Plus／Pro 點數不能付 API 請求。GitHub、npm 上的第三方 Fish Audio MCP 不是官方的，不要裝。

## 附屬檔

| 檔案 | 什麼時候讀／用 |
|---|---|
| `scripts/fish_audio_api.py` | 路線 A 的所有操作。只用 Python 標準函式庫 |
| `references/api.md` | 要配音、轉錄、挑模型，或 API 回錯誤時先讀 |

## 步驟

1. **檢查環境**。確認作業系統與目標 agent。路線 A 需要 Python 3.10 以上（沒有就用 `uv run python`）。

### 路線 A：REST API

2. **檢查金鑰（不印內容）**。執行下列指令，依序找環境變數 → 目前資料夾的 `.env` → `~/.fish-audio.env`：

   ```powershell
   python "<技能目錄>/scripts/fish_audio_api.py" check --no-network
   ```

3. **🖐️ 設定金鑰（未設定時）**。檔案不存在時，agent 可以先建立只有 `FISH_API_KEY=` 一行的 `~/.fish-audio.env`（已存在就不要覆蓋），再請使用者自己用編輯器打開、把 Key 貼在等號後面並存檔。沒有 Key 的人到 [API Keys](https://fish.audio/app/api-keys) 建立；用限定權限的 Key 時，配音要 `tts:write`、轉錄要 `stt:write`、查自己的聲音要 `models:read`、查餘額要 `billing:read`。
4. **不扣款驗收**。執行同一支腳本的 `check`（驗證金鑰、權限與 API 餘額）。`ok: true` 且 `verified: true` 才算連上；只有 `api_credit_error` 表示 Key 有效但讀不到餘額，不算失敗。

### 路線 B：官方遠端 MCP（`https://api.fish.audio/mcp`）

5. **註冊**。先查有沒有同名項目，列出要改的設定檔並取得同意，再合併寫入：

| Agent | 註冊（全域） | 🖐️ 登入 |
|---|---|---|
| Claude Code | `claude mcp add --scope user --transport http fish-audio https://api.fish.audio/mcp` | 輸入 `/mcp` 選 `fish-audio` |
| Codex | `codex mcp add fish-audio --url https://api.fish.audio/mcp` | `codex mcp login fish-audio` |
| OpenCode | V1：`~/.config/opencode/opencode.json` 的 `mcp` 加入 `"fish-audio": {"type": "remote", "url": "https://api.fish.audio/mcp", "enabled": true}`；V2 放在 `mcp.servers`，不寫 `enabled` | `opencode mcp auth fish-audio` |
| Antigravity 2.0 桌面 App | `~/.gemini/config/mcp_config.json` 的 `mcpServers` 加入 `"fish-audio": {"serverUrl": "https://api.fish.audio/mcp"}` | Customizations → Installed → MCP Servers → **Authenticate** |

6. **不扣點驗收**。登入後開新 session，呼叫 `list_my_workspaces` 與 `get_credit_balance`，核對團隊名稱。

### 使用與交付

7. **每次使用都先查有沒有更新的模型**。查 [官方模型頁](https://docs.fish.audio/developer-guide/models-pricing/models-overview.md) 與 [價格頁](https://docs.fish.audio/developer-guide/models-pricing/pricing-and-rate-limits.md)，只看這次要用的類型，跟目前預設（配音 `s3-pro-free`，付費版 `s3-pro`；轉錄 `transcribe-2-pro`）比對。
   - 有更新的，先告訴使用者改了什麼、價格有沒有不同，問要不要換；沒同意就照用預設。
   - 要用的模型已標為棄用，改提官方的替代款。價格與腳本估價不同，以官方為準並告訴使用者。
   - 查不到就明說「沒查到」，不可說成「沒有更新」。
8. **找聲音（免費）**：`voices --language zh --search "關鍵字"`，加 `--mine` 看自己的、加 `--licensed` 只看官方取得授權的聲音。把候選交給使用者選，不要替他決定。
9. **⚠️ 配音與轉錄**。送出前先說明操作、模型、字數或音檔長度、預估費用，並取得本次同意。長稿一律用 `--text-file`（UTF-8）。

   ```powershell
   python "<技能目錄>/scripts/fish_audio_api.py" tts --text-file "稿.txt" --voice-id "<reference_id>" --language zh-TW --estimate
   python "<技能目錄>/scripts/fish_audio_api.py" stt --file "錄音.mp3" --language zh
   ```

   - 第一行只估價；同意後拿掉 `--estimate` 才送出。預設模型 `s3-pro-free` 免費、有合理使用上限，用於測試與草稿。換付費模型（`--model s3-pro`）要再加 `--confirm-cost`。
   - 第二行沒有 `--confirm-cost` 時不會上傳，只顯示單價；轉錄一律收費。
   - 腳本價格表沒有的新模型也能用 `--model` 指定，會顯示價格未知，同樣要 `--confirm-cost`。名稱照官方頁逐字填，寫錯會被改用別的模型計費。
   - `--confirm-cost` 只在使用者同意這一次之後才加。失敗或逾時先查用量再決定，不要直接重送。
   - 成品在目前資料夾的 `output/fish-audio/`：音檔、`.alignment.json`（配音時間碼）、`.stt.json`（轉錄）。

## 安全規則

- API Key 與 OAuth 登入一律由使用者自己處理。**不要求把 Key 貼進對話，不用 `type`／`cat`／`Get-Content` 印出金鑰檔，不把 Key 寫進 repo 或指令列**；只回報「已設定／未設定」。Key 曾經外流就請使用者到後台撤銷重建。
- 專案的 `.gitignore` 要忽略 `.env`、`.fish-audio.env` 與 `output/`。
- 會扣款或扣點的操作（配音、轉錄、圖片、影片、有聲書、即時語音）每次都要取得同意；MCP 可先用估價工具或 `dry_run: true`。
- 只上傳使用者允許的素材。克隆聲音前確認有本人同意，並說明新聲音預設是「不公開但有 ID 就能用」；MCP 產出的連結也是任何人有網址就能開。

## 復原

- **API**：請使用者刪掉 `~/.fish-audio.env`（或環境變數 `FISH_API_KEY`），並到後台撤銷 Key。
- **MCP**：Claude Code `claude mcp remove fish-audio -s user`、Codex `codex mcp remove fish-audio`、OpenCode 與 Antigravity 從設定檔移除 `fish-audio`。

## 回報

列出使用路線、API Key「已設定／未設定」、驗收結果與餘額、是否送出付費操作與實際模型、成品路徑，以及待使用者完成的項目。
