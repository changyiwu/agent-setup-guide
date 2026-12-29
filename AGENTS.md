# agent-setup-guide

> 跨 Agent 的專案藍圖（AGENTS.md 開放標準），每個 session 都會讀。Claude Code 由 `CLAUDE.md` 的 `@AGENTS.md` 載入本檔。

## 專案簡介

給初學者的 AI Agent 懶人包，Claude Code／Codex／OpenCode／Antigravity 四家共用一份：`guides/` 是人看的教學（#00–#11 與附錄 A、B），`skills/` 是 12 個全域技能的正本（`setup-*`、`draw`、`comfyui`、`blender`）。四家的差異只記在 `agents.json`，`scripts/install.ps1` 照它把同一份技能原樣裝到各家的全域目錄。別的專案直接依賴這裡的 `setup-*` 技能。

## 待辦

- [ ] 逐項實機驗證各主題流程：#06 仍標「初版（未實測）」，#09～#11 的生成與另外幾家 agent 還沒測（各主題現況看 `agents.json` 的 `status`）

## 動手前先讀

以下規則不在本檔、不會自動載入。做到哪一塊，就先整份讀完那一份再動手；符合好幾列就每一份都讀。

| 要做的事 | 先讀 |
|---|---|
| 新增或修改主題，改 `skills/`、`guides/`、`agents.json`、`TEMPLATE.md` | `docs/rules/技能與主題.md` |
| 改附錄 A、B（`guides/附錄*.md`） | `docs/rules/附錄.md`，加上 `docs/rules/技能與主題.md` |
| 改 `skills/comfyui/` 或 guide 07、新增 ComfyUI 模型 | `docs/rules/ComfyUI.md`，加上 `docs/rules/技能與主題.md` |
| 改 `scripts/*.ps1`、測其他 agent 的技能行為、在 agent 裡裝工具 | `docs/rules/腳本與實測.md` |

## 專案專屬規則

**命名與結構**

- 根目錄不可出現 `SKILL.md`：`npx skills` 會把整個 repo 當成單一 Skill，`skills/` 底下的項目列不出來。入口固定是 `INSTALL.md`。
- 本專案改編自原作者三師爸（`mathruffian-dot`）的 `claude-code-lazy-packs`（MIT），致謝與上游連結須保留在 `README.md`，`LICENSE` 的原始著作權行不可刪。

**授權、登入與扣點**

- 涉及對外發布的步驟，必須有使用者涵蓋本次發布的明確授權。#06 可在授權後由 agent 執行 `wrangler deploy`，或推送會觸發自動部署的 production branch；其他主題維持手動。
- 需要瀏覽器 OAuth 的登入一律標 🖐️ 手動（`wrangler login`、`gh auth login`、`firebase login`…）。四家 agent 的內建執行環境都不是互動式終端，代跑會卡住；也不得改用「請把 token 貼給我」的做法。
- #09 Suno 會扣使用者的點數：每次生成、翻唱、延長、混搭、分軌、轉 MIDI 前都要說明次數與成本並取得同意；`max_mode` 只在使用者點名時開；下載回 `requires_credit` 先問。這些同意點必須留在 `SKILL.md` 本文。
- #10 ElevenLabs 會扣點數／字元額度：MCP 與 REST API 兩條路線的生成、轉錄、強制對齊前，都要說明操作、模型、份數／字數與計費方式並取得本次同意；驗收只用不扣點的查詢（`account_get_usage`、`elevenlabs_api.py check`）。API Key 由使用者自己寫進本機設定檔，不得請使用者貼進對話。這些同意點必須留在 `SKILL.md` 本文。
- #11 Fish Audio 會扣 API credit 或方案點數：付費配音、轉錄與 MCP 的生成前，都要說明操作、模型、用量與費用並取得本次同意；腳本的付費請求必須帶 `--confirm-cost` 才送出，這道關卡不可拿掉。API Key 由使用者自己寫進本機設定檔，不得請使用者貼進對話。這些同意點必須留在 `SKILL.md` 本文。

**各主題的取捨**（改動前先確認取捨還成立）

- #04 Firebase 預設「完全不碰線上安全規則」。規則部署流程是需明確同意的進階章節。
- #06 Cloudflare 預設純靜態站，D1 只在使用者要求存資料時才做，不主動提議。
  - 建立資料庫與正式遷移，由 agent 在使用者當下同意後執行（不算對外發布）。刪除資料庫與 time-travel 還原一律由使用者自己執行，也不得改用 MCP 的刪除工具。
  - 建立資源與改資料表結構走 Wrangler，Cloudflare MCP 只用來查看：兩者各自授權、帳號可能不同，結構不走遷移檔會讓本機與正式對不起來。（「MCP 會繞過同意點」這個說法是錯的，不要沿用。）
  - agent 的非互動環境會讓 `d1 migrations apply --remote` 自動跳過 Wrangler 的確認，同意必須由技能本文要求 agent 先問。
  - D1 的執行細節在 `skills/setup-cloudflare/references/d1.md`，但建立與正式遷移兩個同意點仍要在 `SKILL.md` 步驟 11 與〈安全規則〉點名。
- #08 Blender 使用已安裝的 Blender 執行檔＋`bpy`，不以 `pip install bpy` 取代。即時查看、參考圖對形與多輪微調走 Blender Lab 官方 MCP；一次性、批次與 CI 走背景 runner。
  - MCP 只綁 `localhost:9876`，不可改成區網或公開介面。安裝／啟用前必須說明它會執行 LLM 產生的 Python 並取得同意。
  - 原始 `.blend` 只當輸入，結果另存專案的 `blender/`；兩種模式都停用 autoexec。

**驗證與測試**

- 改動 repo 後跑 `scripts/validate.ps1 -Strict`（CI 跑的就是它，警告也算失敗）。腳本一切讀 `agents.json`，新增主題不必改它。它只驗 git 追蹤中的檔，新檔要先 `git add`。
- 全域技能目錄不在雲端硬碟，每台電腦要各自安裝或同步；它也會被其他 session 或 `skill-sync` 同時改動。要回報目錄狀態就當場重列一次，不要引用記憶或 `handoff.md` 的舊紀錄。
- `.git` 也跟著雲端硬碟跨機同步，`.git/FETCH_HEAD` 的時間戳可能是別台留下的。開工時不可依它跳過 `git fetch`，一律實跑。

## 工作約定

- 同步：GitHub `changyiwu/agent-setup-guide`（公開）；Obsidian 筆記 `agent-setup-guide/專案工作流程.md`。
- 開工先讀 `handoff.md`，收工整份重寫。它不進 git，只放下一個 session 要用的事。
- 本檔只放長期有效的規則。歷史、決策理由、踩坑經過寫 Obsidian 筆記，或看 `git log`。
- 回應與文件用繁體中文。產出放 `output/`，不進 git。
