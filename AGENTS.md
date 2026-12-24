# agent-setup-guide

> 跨 Agent 的專案藍圖（AGENTS.md 開放標準），每個 session 都會讀。Claude Code 由 `CLAUDE.md` 的 `@AGENTS.md` 載入本檔。

## 專案簡介

給初學者的 AI Agent 懶人包，Claude Code／Codex／OpenCode／Antigravity 四家共用一份：`guides/` 是人看的教學（#00–#10 與附錄 A、B），`skills/` 是 11 個全域技能的正本（`setup-*`、`draw`、`comfyui`、`blender`）。四家的差異只記在 `agents.json`，`scripts/install.ps1` 照它把同一份技能原樣裝到各家的全域目錄。別的專案直接依賴這裡的 `setup-*` 技能。

## 待辦

- [ ] 逐項實機驗證各主題流程：#06 仍標「初版（未實測）」，#09、#10 的生成與另外幾家 agent 還沒測（各主題現況看 `agents.json` 的 `status`）

## 專案專屬規則

**命名與結構**

- 技能安裝名登記在 `agents.json` 每個 topic 的 `skillName`，**四家完全相同**：連接／安裝類 `setup-<slug>`，日常工具類不帶前綴（`draw`、`comfyui`、`blender`）。OpenCode 會同時掃 `~/.claude/skills` 與 `~/.agents/skills`，改成各家各自的前綴會讓同一主題在 OpenCode 出現三份；四家同名才會自動去重。
- `skills/<skillName>/SKILL.md` 的 frontmatter `name` 直接寫安裝名，與資料夾名、`skillName` 三者一致。`install.ps1` 只驗證、不改寫、原樣複製（`skill-sync` 以來源的 `name` 決定安裝名並逐檔比對 hash，安裝時改寫會對不起來）。description 不提特定 agent 名稱。
- 要改名得同時改 `agents.json` 的 `skillName` 與來源的 `name`，並清掉舊名稱的孤兒資料夾：名稱不同不會互相覆蓋，舊的會留在原地。別的專案依賴這些技能，名稱與觸發描述不要隨手改。
- `skills/` 的資料夾不帶編號。主題順序只記在 `agents.json` 每個 topic 的 `no`（陣列也照 `no` 排）；`guides/` 的檔名仍帶編號。新增主題給下一個 `no`。
- 根目錄不可出現 `SKILL.md`：`npx skills` 會把整個 repo 當成單一 Skill，`skills/` 底下的項目列不出來。入口固定是 `INSTALL.md`。
- 不要為了某個 agent 開新檔案。差異依序考慮：寫進 `agents.json` → 寫進該篇的「依你的 Agent」表格 → 寫進 `agents.json` 的 `notes`。不要建 `guides/02-連接-GitHub-codex.md` 這種檔案。四家的完整差異以 `agents.json` 為準，不要在別處另存一份。
- 新增或修改主題後，同步更新 `agents.json` 的 `topics`、`README.md`、`INSTALL.md` 三處清單。
- 執行必需的指令與參數一律寫在 `SKILL.md` 本文，不可只寫「見 guide」。安裝只複製 `skills/<skillName>/`，技能在其他專案載入時讀不到 `guides/`；guide 只放背景、原因與常見問題。
- `SKILL.md` 超過 120 行時，把只在特定情況才走的分支搬到 `references/`（見 `TEMPLATE.md`〈附屬檔〉），不要放任警告。安全規則與同意點仍要留在 `SKILL.md` 本文。
- 合併既有內容時取聯集，來源都讀完再動筆，不要挑一份當基底。
- 本專案改編自原作者三師爸（`mathruffian-dot`）的 `claude-code-lazy-packs`（MIT），致謝與上游連結須保留在 `README.md`，`LICENSE` 的原始著作權行不可刪。

**Antigravity**

- 一律指 Antigravity 2.0 桌面 App（獨立的 agent 應用），不是程式編輯器／IDE。文件與技能不得以「IDE」稱呼它，也不要沿用舊版 IDE 的行為推論（例如內建生圖）。
- `~/.gemini/antigravity-cli/` 刻意不納入技能安裝，只支援桌面 App。要把技能裝進 CLI，先查證它讀哪個技能／MCP 路徑再補，不得沿用桌面 App 的 `~/.gemini/config/`。例外：#05 路線 A 把 Antigravity CLI（`agy`）當生圖工具呼叫，不涉及安裝。

**附錄**

- 附錄（`guides/附錄*.md`）只有教學、沒有技能，登記在 `agents.json` 的 `extraGuides`，README 要有連結（`validate.ps1` 會查）。不要為附錄補 `SKILL.md`，也不要把該進技能的執行步驟放進附錄。附錄 A、B 由 `agent-tools-map`、`agent-second-brain` 併入，那兩個 repo 已不存在，不要再引用。
- 附錄 A 的服務快查表每一列都要有查證日期與來源；沒重查過的標「未查證」，不可用推測補齊。各 agent 的 MCP 設定寫法只放各篇的〈依你的 Agent〉，不在附錄 A 再寫一份。
- 附錄 B 的 agent 對照表只收查證過的（規則檔放錯位置不會報錯，寫錯比留白糟）。vault 結構全 repo 只用一套說法：五個資料夾，其中 `01`→`02`→`03` 是三層。vault 的筆記規則只維護 `AGENTS.md` 一份，其他檔名一律是只有 import 的橋接檔。Antigravity 讀不讀 vault 根的 `AGENTS.md` 仍是「待實測」，實測前不要把話說死。

**授權、登入與扣點**

- 涉及對外發布的步驟，必須有使用者涵蓋本次發布的明確授權。#06 可在授權後由 agent 執行 `wrangler deploy`，或推送會觸發自動部署的 production branch；其他主題維持手動。
- 需要瀏覽器 OAuth 的登入一律標 🖐️ 手動（`wrangler login`、`gh auth login`、`firebase login`…）。四家 agent 的內建執行環境都不是互動式終端，代跑會卡住；也不得改用「請把 token 貼給我」的做法。
- #09 Suno 會扣使用者的點數：每次生成、翻唱、延長、混搭、分軌、轉 MIDI 前都要說明次數與成本並取得同意；`max_mode` 只在使用者點名時開；下載回 `requires_credit` 先問。這些同意點必須留在 `SKILL.md` 本文。
- #10 ElevenLabs 會扣點數／字元額度：MCP 與 REST API 兩條路線的生成、轉錄、強制對齊前，都要說明操作、模型、份數／字數與計費方式並取得本次同意；驗收只用不扣點的查詢（`account_get_usage`、`elevenlabs_api.py check`）。API Key 由使用者自己寫進本機設定檔，不得請使用者貼進對話。這些同意點必須留在 `SKILL.md` 本文。

**各主題的取捨**（改動前先確認取捨還成立）

- #04 Firebase 預設「完全不碰線上安全規則」。規則部署流程是需明確同意的進階章節。
- #06 Cloudflare 預設純靜態站，D1 只在使用者要求存資料時才做，不主動提議。
  - 建立資料庫與正式遷移，由 agent 在使用者當下同意後執行（不算對外發布）。刪除資料庫與 time-travel 還原一律由使用者自己執行，也不得改用 MCP 的刪除工具。
  - 建立資源與改資料表結構走 Wrangler，Cloudflare MCP 只用來查看：兩者各自授權、帳號可能不同，結構不走遷移檔會讓本機與正式對不起來。（「MCP 會繞過同意點」這個說法是錯的，不要沿用。）
  - agent 的非互動環境會讓 `d1 migrations apply --remote` 自動跳過 Wrangler 的確認，同意必須由技能本文要求 agent 先問。
  - D1 的執行細節在 `skills/setup-cloudflare/references/d1.md`，但建立與正式遷移兩個同意點仍要在 `SKILL.md` 步驟 11 與〈安全規則〉點名。
- #07 ComfyUI 一律走官方 `comfy-cli`，不走 MCP，也不執行 `comfy skills install`（它會寫入 `~/.claude/` 與家目錄的 `AGENTS.md`，繞過本 repo 的安裝規則）。需要官方深入資料時用 `comfy skills show` 臨時讀。
- #07 的模型專屬內容（版本選擇、欄位地址、提示詞要點、實測數據）寫在 `skills/comfyui/models/<模型>.md`，`SKILL.md` 只留通用流程與〈模型筆記〉索引表。新增模型就新增一份筆記並補進索引表。給人看的原因與量測方式放 guide。
- #08 Blender 使用已安裝的 Blender 執行檔＋`bpy`，不以 `pip install bpy` 取代。即時查看、參考圖對形與多輪微調走 Blender Lab 官方 MCP；一次性、批次與 CI 走背景 runner。
  - MCP 只綁 `localhost:9876`，不可改成區網或公開介面。安裝／啟用前必須說明它會執行 LLM 產生的 Python 並取得同意。
  - 原始 `.blend` 只當輸入，結果另存專案的 `blender/`；兩種模式都停用 autoexec。

**驗證與測試**

- 改動 repo 後跑 `scripts/validate.ps1 -Strict`（CI 跑的就是它，警告也算失敗）。腳本一切讀 `agents.json`，新增主題不必改它。它只驗 git 追蹤中的檔，新檔要先 `git add`。
- `scripts/*.ps1` 必須保留 UTF-8 BOM（`validate.ps1` 會擋下沒 BOM 的）。它們是給只有 Windows PowerShell 5.1 的初學者跑的，5.1 會把無 BOM 的 UTF-8 當成 ANSI，中文全部亂碼、解析階段就失敗。兩支已列在 `.platform-ok`，用編輯器另存時確認 BOM 還在。
- 改動 `install.ps1` 後先用沙箱實測：複製 `scripts/`＋`skills/` 到暫存區，把 `agents.json` 的 `detectDir`／`skillsDir` 改指向假目錄再跑。不要對真實的全域技能目錄直接測。
- 全域技能目錄不在雲端硬碟，每台電腦要各自安裝或同步；它也會被其他 session 或 `skill-sync` 同時改動。要回報目錄狀態就當場重列一次，不要引用記憶或 `handoff.md` 的舊紀錄。
- 用指令測其他 agent 的技能行為時，一律在空資料夾跑，並要求回報讀到的檔案路徑（才分得出讀的是技能副本還是 repo 原始檔）。
  - Codex：用 App 附帶的 `~/.codex/.sandbox-bin/codex.exe exec --skip-git-repo-check --ephemeral -s read-only`，預設模型不被支援就加 `-m`，不改使用者設定。
  - OpenCode：`opencode run` 會自動拒絕權限為 ask 的技能，用環境變數 `OPENCODE_CONFIG_CONTENT` 只對該次允許所需技能，不要用 `--auto`（會核准所有未明確禁止的權限）。有沒有載到技能看 `opencode run --format json` 的 tool 事件，不要以模型的回覆為準。`opencode debug skill` 列出掃到的技能與來源路徑，`opencode debug agent build` 看實際生效的權限。
  - Antigravity：只有桌面 App，要用畫面操作。
- 新裝工具後，已開著的終端機與 agent 要重開；agent 內可先用 `$env:Path = [Environment]::GetEnvironmentVariable('Path','Machine') + ';' + [Environment]::GetEnvironmentVariable('Path','User')` 臨時刷新。
- 在 Claude 桌面版（MSIX）裡不要 `npm install -g`：寫入會被導向桌面版自己的 AppData 副本，其他 agent 看不到。改用 `npx` 或完整路徑。
- `.git` 也跟著雲端硬碟跨機同步，`.git/FETCH_HEAD` 的時間戳可能是別台留下的。開工時不可依它跳過 `git fetch`，一律實跑。

## 工作約定

- 同步：GitHub `changyiwu/agent-setup-guide`（公開）；Obsidian 筆記 `agent-setup-guide/專案工作流程.md`。
- 開工先讀 `handoff.md`，收工整份重寫。它不進 git，只放下一個 session 要用的事。
- 本檔只放長期有效的規則。歷史、決策理由、踩坑經過寫 Obsidian 筆記，或看 `git log`。
- 回應與文件用繁體中文。產出放 `output/`，不進 git。
