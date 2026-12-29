---
title: 'AI Agent 懶人包 #11：連接 Fish Audio'
date: '2026-12-29'
type: 懶人包
version: v0.1
status: 初版（API 金鑰驗收、聲音查詢與免費模型配音已實測；付費模型、轉錄與 MCP 待實測）
tags:
  - 懶人包
  - Fish-Audio
  - 語音生成
  - 語音轉錄
  - MCP
  - API
---

# AI Agent 懶人包 #11：連接 Fish Audio

> v0.1｜2026-12-29｜Claude Code、Codex、OpenCode、Antigravity 2.0 桌面 App

## 這份懶人包會幫你做什麼？

讓 agent 用 Fish Audio 找聲音、把文字變成配音（附時間碼）、把錄音轉成文字。

## 連接方式有哪些？

| 方式 | 登入 | 適合誰 |
|---|---|---|
| **REST API**（路線 A） | API Key | 已經有 Key、要時間碼或批次處理。本篇附現成腳本 |
| **官方 Account MCP**（路線 B） | 瀏覽器 OAuth | 想在對話裡找聲音、克隆聲音、做圖片影片與有聲書。[官方說明](https://docs.fish.audio/overview/mcp) |
| 官方命令列工具 `fa` | OAuth 或 API Key | 習慣終端機的人。[官方說明](https://docs.fish.audio/cli/quickstart) |
| Python／JavaScript／Go SDK、WebSocket | API Key | 要寫自己的程式或即時語音。[官方說明](https://docs.fish.audio/developer-guide/sdk-guide/quickstart) |
| 官方外掛與技能、文件 MCP | 文件部分免登入 | 要 agent 正確寫出 Fish Audio 程式碼。[官方說明](https://docs.fish.audio/developer-guide/resources/coding-agents) |

**錢分兩邊算**：API 用美元儲值（API credit）；MCP 先扣方案點數，配音與轉錄在點數不足時可能改扣 API credit。App 的 Plus／Pro 點數不能付 API。

## 先備條件

- [ ] 有 Fish Audio 帳號。
- [ ] 路線 A：有 API Key、Python 3.10 以上或 `uv`。
- [ ] 路線 B：能開瀏覽器登入。

## 完成標準

- [ ] 路線 A：`check` 回傳 `ok: true`、`verified: true`。
- [ ] 路線 B：`list_my_workspaces` 回傳你選的團隊。

## 步驟一：安裝技能

```powershell
powershell -ExecutionPolicy Bypass -File ./scripts/install.ps1 -Agent all -Topic fish-audio
```

## 路線 A：REST API

### 步驟二：🖐️ 把 API Key 存進本機

1. 沒有 Key 的話，到 [API Keys](https://fish.audio/app/api-keys) 建立一組。
2. 用記事本打開家目錄的 `.fish-audio.env`（Windows：`C:\Users\<你>\.fish-audio.env`，沒有就新增），內容只要一行：

```text
FISH_API_KEY=你的金鑰
```

3. 存檔。**不要把 Key 貼進對話**：對話會留下紀錄。貼過的 Key 請到後台撤銷重建。

### 步驟三：驗收（不扣款）

```powershell
python "<技能目錄>/scripts/fish_audio_api.py" check
python "<技能目錄>/scripts/fish_audio_api.py" voices --language zh --page-size 5
```

### 步驟四：第一段配音

預設模型 `s3-pro-free` 免費，有合理使用上限。先加 `--estimate` 看字數與費用，再送出：

```powershell
python "<技能目錄>/scripts/fish_audio_api.py" tts --text-file "稿.txt" --voice-id "<reference_id>" --language zh-TW --estimate
```

每次使用時，agent 會先查官方有沒有更新的模型，有的話先問你要不要換。

付費模型與轉錄要多加 `--confirm-cost` 才會真的送出，避免不小心扣款。1,000 個中文字用 `s3-pro` 約 0.045 美元。[官方價格](https://docs.fish.audio/developer-guide/models-pricing/pricing-and-rate-limits)

## 路線 B：官方 MCP

伺服器網址是 `https://api.fish.audio/mcp`。註冊後在瀏覽器選團隊、按 **Allow**，可能還要輸入寄到信箱的 6 位數驗證碼。完成後開新 session。

## 依你的 Agent

| Agent | 註冊 MCP（全域） | 🖐️ 登入 | 實測 |
|---|---|---|---|
| Claude Code | `claude mcp add --scope user --transport http fish-audio https://api.fish.audio/mcp` | 輸入 `/mcp` 選 `fish-audio` | 待測 |
| Codex | `codex mcp add fish-audio --url https://api.fish.audio/mcp` | `codex mcp login fish-audio` | 待測 |
| OpenCode | V1：`opencode.json` 的 `mcp` 加入 `"fish-audio": {"type": "remote", "url": "https://api.fish.audio/mcp", "enabled": true}`；V2 放在 `mcp.servers`，不寫 `enabled` | `opencode mcp auth fish-audio` | 待測（官方沒有 OpenCode 教學，寫法比照 #10） |
| Antigravity 2.0 桌面 App | `~/.gemini/config/mcp_config.json` 的 `mcpServers` 加入 `"fish-audio": {"serverUrl": "https://api.fish.audio/mcp"}` | Customizations → Installed → MCP Servers → **Authenticate** | 待測（官方只有 Antigravity CLI 教學，寫法比照 #10） |

路線 A 四個 agent 用同一支腳本、同一個金鑰檔，沒有差異。

## 如果失敗，如何重來

- **API**：刪掉 `~/.fish-audio.env`，到後台撤銷 Key，再從步驟二開始。
- **MCP**：Claude Code `claude mcp remove fish-audio -s user`、Codex `codex mcp remove fish-audio`，其他兩家從設定檔移除 `fish-audio`。

## 常見問題

| 狀況 | 處理方式 |
|---|---|
| `check` 顯示未設定 | 檔名要是 `.fish-audio.env`，記事本可能存成 `.fish-audio.env.txt` |
| `401` | Key 打錯、過期或已撤銷 |
| `check` 出現 `api_credit_error` | Key 有效，只是沒有 `billing:read` 權限，讀不到餘額（2026-12-29 實測） |
| `402` | API 餘額不足。測試先用 `s3-pro-free` |
| 免費模型回 `400` | 免費模型不能改語速，拿掉 `--speed` |
| MCP 連到錯的團隊 | 登出 `fish-audio` 後重新登入並改選團隊 |

## 更新紀錄

| 日期 | 版本 | 內容 |
|---|---|---|
| 2026-12-29 | v0.1 | 初版：REST API 腳本與官方 MCP 兩條路線。 |
