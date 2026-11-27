---
title: 'AI Agent 懶人包 #10：連接 ElevenLabs'
date: '2026-11-27'
type: 懶人包
version: v0.1
status: 初版（依官方文件，四家 OAuth 待實測）
tags:
  - 懶人包
  - ElevenLabs
  - 語音生成
  - MCP
---

# AI Agent 懶人包 #10：連接 ElevenLabs

> v0.1｜2026-11-27｜Claude Code、Codex、OpenCode、Antigravity 2.0 桌面 App

## 這份懶人包會幫你做什麼？

- 讓四個 agent 使用同一個 ElevenLabs 官方遠端 MCP，各自登入並選擇要連的工作區。
- 生成旁白與角色配音、音效，或轉錄音訊。創意工具也支援聲音設計、音樂、圖片和影片，實際工具依權限而定。
- 查閱已有的 ElevenAgents，連線後可依需求使用工作區授權的管理功能。[ElevenLabs MCP 文件](https://elevenlabs.io/docs/eleven-api/resources/mcp-server)

## 先備條件

- [ ] 有 ElevenLabs 帳號，並有權存取要連線的工作區。
- [ ] 使用的 agent 支援遠端 Streamable HTTP MCP 與 OAuth。
- [ ] 可以在瀏覽器開啟 ElevenLabs 登入頁面。

## 完成標準

- [ ] 要使用的 agent 可以載入 `elevenlabs` 工具清單，連線狀態已通過驗證。
- [ ] 若工作區授權讀取 ElevenAgents，「列出 ElevenAgents」能回傳結果，空清單也算成功。

## 執行原則（給 AI Agent）

- 合併 `elevenlabs` 設定項目至指定範圍，同名伺服器先比對網址與狀態。
- 🖐️ 瀏覽器登入、工作區選擇及 OAuth 授權由使用者操作。憑證與授權碼留在官方登入頁面及對應的 App。
- 測試只查連線及唯讀資料。正式使用前確認要生成的份數與用量，並確認素材可上傳到 ElevenLabs。生成扣選定工作區的點數。
- 修改 ElevenAgents 時，先查看該工具是否直接更新上線版本。需要發布時，先確認目標分支及本次發布授權。[ElevenAgents 外部助理文件](https://elevenlabs.io/docs/eleven-agents/operate/architect/external-assistants)

## 步驟零：環境檢查

1. 確認作業系統及 agent 版本。若 OpenCode 仍在 V1，使用下表 V1 的設定結構。
2. 確認能連到 `https://api.elevenlabs.io/v1/mcp`。未登入時收到 HTTP 401 屬正常。如果連線逾時，先確認網路能到達該網域。
3. 依下表檢查已存在的 `elevenlabs` 設定及授權狀態。如果已連了正確的工作區，可直接走步驟三。

## 步驟一：安裝技能與註冊 MCP

Windows 在本專案根目錄執行下列指令，將共用的 `setup-elevenlabs` 技能裝到這台電腦已安裝的 agent。

```powershell
powershell -ExecutionPolicy Bypass -File .\scripts\install.ps1 -Agent all -Topic elevenlabs
```

裝完後在要使用的 agent 說「連接 ElevenLabs」，依下表完成註冊。端點是 `https://api.elevenlabs.io/v1/mcp`，採 OAuth，免 API Key。有獨立資料駐留的工作區要換成對應區域端點。[ElevenLabs 區域端點](https://elevenlabs.io/docs/eleven-agents/operate/hosted-mcp#data-residency-regions)

## 步驟二：🖐️ 登入並選擇工作區

從各 agent 開啟登入，在 ElevenLabs 選擇工作區並核對授權權限。想讓四家使用同一份聲音資源時，每次都選同一個工作區。完成後若工具還沒出現，試著在該 agent 開新 session。

## 步驟三：唯讀驗證

開啟 agent 的 MCP 清單，確認 ElevenLabs 已連線且出現工具。若有 ElevenAgents 讀取權限，可以說「用 ElevenLabs 列出這個工作區的 ElevenAgents」。這一步不耗生成點數。

可在正式使用時說「用我選的 ElevenLabs 聲音，試配這段繁體中文旁白」。先確認選用的聲音、生成份數與成本再送出。創意生成結果可從 ElevenLabs Flow 開啟。MCP 回傳的簽名下載連結約兩小時到期，屆時重新取得同一成品的連結即可。[ElevenLabs 成品與權限說明](https://elevenlabs.io/docs/eleven-api/resources/mcp-server#generated-files)

## 依你的 Agent

| Agent | 註冊（全域範圍） | 🖐️ 登入與檢查 |
|---|---|---|
| Claude Code | `claude mcp add --transport http --scope user elevenlabs https://api.elevenlabs.io/v1/mcp` | `claude mcp list` 查設定。進入聊天輸入 `/mcp`，選 `elevenlabs` 完成授權。[官方操作](https://elevenlabs.io/mcp) |
| Codex | 在 `~/.codex/config.toml` 加入 `[mcp_servers.elevenlabs]`，下一行填 `url = "https://api.elevenlabs.io/v1/mcp"`。 | 在互動終端機執行 `codex mcp login elevenlabs`。用 `codex mcp list` 或 `/mcp` 查看。[Codex MCP 文件](https://learn.chatgpt.com/docs/extend/mcp?surface=cli) |
| OpenCode | V2 執行 `opencode mcp add elevenlabs --global --url https://api.elevenlabs.io/v1/mcp`。V1 在 `~/.config/opencode/opencode.json` 或現用的 `opencode.jsonc` 的 `mcp` 底下加入 `"elevenlabs": {"type": "remote", "url": "https://api.elevenlabs.io/v1/mcp", "enabled": true}`。 | `opencode mcp auth elevenlabs`，完成後用 `opencode mcp list` 確認。[OpenCode MCP 文件](https://opencode.ai/docs/mcp-servers/) |
| Antigravity 2.0 桌面 App | Customizations → Installed → MCP Servers → **Copy Config File Path**。在該設定檔的 `mcpServers` 加入 `"elevenlabs": {"serverUrl": "https://api.elevenlabs.io/v1/mcp"}`。 | 在同一頁選 **Authenticate**，完成瀏覽器授權後把授權碼貼回 App 的欄位，確認連線。[Antigravity MCP 文件](https://antigravity.google/docs/mcp#authenticate-a-server) |

## 完成回報格式

```text
Agent／範圍：<名稱與範圍>
ElevenLabs MCP：<已註冊／已授權／工具清單已載入>
唯讀驗證：<成功／未授權／待測>
生成與用量：<未執行／費用與成品路徑>
待完成：<步驟>
```

## 如果失敗，如何重來

1. Claude Code 用 `claude mcp remove elevenlabs -s user` 移除全域註冊。Codex 用 `codex mcp remove elevenlabs`。OpenCode 可先用 `opencode mcp logout elevenlabs` 清除登入，再移除該設定項目。Antigravity 在該伺服器的 ⋮ 選 **Delete**。
2. 要撤銷對工作區的存取權，請在 ElevenLabs 帳號設定撤銷該連線。
3. 回到步驟一，用正確的端點重新註冊，再到步驟二選正確的工作區。

## 常見問題

| 狀況 | 處理方式 |
|---|---|
| 設定後顯示需要驗證 | 到步驟二重新開啟該 agent 的 OAuth，瀏覽器完成後再確認連線狀態。 |
| 登入顯示 `invalid_client` 或無法註冊 OAuth 客戶端 | 確認端點是否適用該工作區，並檢查當前版本是否支援 OAuth 的 Client ID Metadata Documents（CIMD）。[ElevenLabs OAuth 說明](https://elevenlabs.io/docs/eleven-api/resources/mcp-server#connect-from-claude) |
| 權限不足 | 核對登入時選的工作區、角色及授權權限。確認該功能是否出現在工具清單。 |
| 生成等待中，想再試一次 | 先開原本的 Flow 檢查進度。重新送出生成請求會再扣一次點數。[ElevenLabs 生成說明](https://elevenlabs.io/docs/eleven-api/resources/mcp-server#creative-tools) |

## 更新紀錄

| 日期 | 版本 | 內容 |
|---|---|---|
| 2026-11-27 | v0.1 | 四家共用官方遠端 MCP，加入 OAuth 註冊與唯讀驗收流程。OAuth 與生成待實測。 |
