---
title: 'AI Agent 懶人包 附錄 A：外部工具選路'
date: '2026-12-26'
type: 懶人包
tags:
  - 懶人包
  - MCP
  - 外部工具
---

# 附錄 A：外部工具選路

> 更新日期：2026-12-26
> 適用：Claude Code / Codex / OpenCode / Antigravity
> 本篇沒有對應的技能。要接的服務在[懶人包清單](../README.md#懶人包清單)裡有專篇時，直接照那一篇做；沒有專篇時才用本篇決定怎麼接。

---

## 這份附錄會幫你做什麼？

使用者說「幫我把 ○○ 接起來」，而 ○○ 沒有專篇時，照這裡的順序訪談、選路、授權、驗收、記錄。

各 agent 的 MCP 設定檔位置與寫法不在本篇，見各篇的〈依你的 Agent〉（例如 [#03 Obsidian](03-連接-Obsidian.md#依你的-agent)）。

---

## 執行原則（給 AI Agent）

- 一次只接一個服務，完成驗收後再接下一個。
- 優先官方或產品內建方案；社群工具要說明來源、維護狀態與風險。
- 能只讀就不開寫入，能限定專案就不開整個帳號。
- 畫面與本篇不同時，以官方文件和目前實際畫面為準。
- 寫入、寄信、刪除、發作業、部署及修改正式資料前，再次取得同意。
- 需要瀏覽器登入的授權由使用者操作，不要求使用者把 token 貼進對話。

---

## 步驟一：訪談

1. **服務**：要接哪一個。
2. **動作**：只讀、建立、修改、刪除，還是管理權限。
3. **範圍**：單一檔案、資料夾、專案，還是整個帳號。
4. **Agent 與介面**：哪一家、桌面版還是命令列。
5. **基礎工具**：依實際方案檢查 Node.js、Git、Python／uv 或官方 CLI。不是每個 MCP 都需要 Node.js。

---

## 步驟二：選路

連接是兩個獨立的問題：

- **通道**（怎麼接）：產品內建的連接器、MCP、CLI、直接操控畫面。
- **授權**（以什麼身分、多大權限）：本機權限、既有登入、OAuth、API Key／PAT、Service Account。

API Key 不一定全權，實際能力看服務端的權限、scope 與安全規則。

依序判斷，符合就用：

1. **產品內已有官方連接器？** 先看它實際提供的工具與讀寫權限，夠用就直接用。不要假設連接器只能讀。
2. **有官方或可信的遠端 MCP？** 優先 OAuth，並限定專案、工具群與唯讀模式（服務有提供時）。
3. **有官方 CLI？** 用官方登入流程，例如 `gh auth login`、`firebase login`。
4. **需要 Google Workspace 的自訂能力？** Gmail、Drive、Calendar、Classroom 的個人資料不能只靠一般 API Key 存取。現成連接器缺少必要動作或 scope 時，才評估 GCP＋OAuth 或 Service Account。
5. **以上都沒有？** 最後才操控瀏覽器或桌面，借用使用者已登入的狀態。這條路慢、容易受改版影響，高風險操作要逐一確認。

---

## 常見服務快查

| 服務 | 優先通道 | 授權與注意事項 | 查證 |
|------|----------|----------------|------|
| Gemini Notebook、GitHub、Obsidian、Firebase、Cloudflare、Suno、ElevenLabs、Fish Audio | 見各自專篇 | 見各自專篇 | 各篇自己的日期 |
| Supabase | 官方遠端 MCP `https://mcp.supabase.com/mcp` | 預設 OAuth，不需要 PAT（PAT 留給 CI）。網址加 `project_ref=<id>` 限定單一專案、`read_only=true` 唯讀。正式專案只在任務需要時才接，接之前先限定專案並開唯讀 | 2026-12-24 官方文件 |
| Notion | 官方遠端 MCP `https://mcp.notion.com/mcp` | 一般走 OAuth，各方案都能用，訪客帳號不行。**權限等同你本人**：你看得到的它都能存取，也能建立、修改、刪除頁面；官方文件沒提到唯讀或限定頁面的設定，所以要在 agent 端開啟寫入前確認。Business／Enterprise 的工作區擁有者可以在 Developer portal 建 MCP token，免瀏覽器登入 | 2026-12-26 官方文件 |
| Padlet | 官方 Public API（`https://api.padlet.dev`） | 需要付費訂閱；金鑰放 `x-api-key` 標頭，綁個人帳號。端點只有讀看板、建立貼文、讀附件與使用者資訊，**沒有建立看板**；建板用產品介面 | 2026-12-24 官方文件 |
| Google Drive／Gmail／Calendar | 產品內建的官方連接器 | 通常走 OAuth；先看實際工具是否支援需要的讀寫動作 | 未查證（2026-08-01 的說法） |
| Google Classroom | 官方或可信整合；必要時自建 OAuth | 寫入與學生資料權限要特別確認；學校的 Workspace 管理政策可能限制授權 | 未查證（2026-08-01 的說法） |

---

## 安全守則

1. **最小權限**：只開需要的 scope、專案與工具。
2. **分清憑證類型**：API Key／PAT 通常是長效憑證；OAuth 可撤銷且能限制 scope；Service Account 是機器身分。
3. **秘密不進 repo**：token、PAT、Service Account 私鑰、OAuth client secret 放環境變數、系統憑證庫或不進版控的設定檔。
4. **Firebase 的金鑰要分清楚**：前端用的 Firebase Config 可以公開，資料安全靠 Security Rules；Gemini API 金鑰與 Service Account 私鑰都不可公開（見 [#04](04-連接-Firebase.md)）。
5. **學生資料去識別化**：只用必要欄位；測試資料不放真實姓名、信箱或成績。
6. **來路不明的 MCP 不裝**：優先官方或可審查、持續維護的來源。外部內容仍可能夾帶給 agent 的指令。
7. **資料庫不直接接正式環境**：優先開發專案、唯讀模式與專案限定。

---

## 驗收與記錄

1. 先測一個最小讀取，例如列出一個資料夾或查一張測試表。
2. 寫入先用測試資料夾、測試看板或開發資料庫。
3. 確認 agent 實際看得到預期的工具，不能只看「已安裝」。
4. 在專案的 `AGENTS.md` 或筆記寫下：服務、通道、授權、scope、設定位置、驗證方式、日期與撤銷方式。

---

## 常見問題

| 問題 | 解法 |
|------|------|
| 加入 MCP 後看不到工具 | 先看 server 狀態與錯誤，再依產品重新載入、重啟或開新對話 |
| 遠端 MCP 回 401／403 | 重跑 OAuth；檢查帳號、scope 與工作區的管理政策 |
| 工具太多、agent 答非所問 | 停用不需要的 MCP，或依專案縮小範圍 |

---

## 相關連結

- [Supabase MCP](https://supabase.com/docs/guides/ai-tools/mcp)
- [Notion MCP](https://developers.notion.com/guides/mcp/overview)
- [Padlet Public API](https://docs.padlet.dev/reference/introduction)
- [Google Workspace 授權](https://developers.google.com/workspace/guides/create-credentials)
- [懶人包索引](../README.md)
