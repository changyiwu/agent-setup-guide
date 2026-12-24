# agent-setup-guide（專案藍圖）

> 本檔為跨 Agent 通用的專案藍圖（AGENTS.md 開放標準）。任何 Agent 的每個 session 都應先讀本檔＋`handoff.md`。
> Claude Code 預設只在沒有 `CLAUDE.md` 時才讀 `AGENTS.md`，故由 `CLAUDE.md` 的 `@AGENTS.md` import 本檔（`CLAUDE.md` 只有這一行）；Claude 專屬規範寫在本檔〈Claude Code 專屬〉一節。

## 專案簡介

把原本四份各自維護的 AI Agent 懶人包（`agent-setup-claude`、`agent-setup-codex`、
`agent-setup-opencode`、`agent-setup-antigravity`）合併成**一份通用版本**，同時適用
Claude Code / Codex / OpenCode / Antigravity 四個 agent，不用再維護四份。

**核心設計**：內容只留一份，agent 差異全部集中在 `agents.json`，
技能名稱**四個 agent 完全相同**：連接／安裝類用 `setup-` 前綴（`setup-github`、`setup-obsidian`…），
日常工具類不帶前綴（`draw`、`comfyui`、`blender`）——關鍵是四家同名，OpenCode 多路掃描時才會自動去重。
`scripts/install.ps1` 依 `agents.json` 把同一份原始檔原樣裝到各 agent 的正確目錄，
並驗證 frontmatter `name` 與資料夾名一致。

## 關鍵時程

- 2026-08-02：六個主題全部搬移完成、專案初始化、切換上線，技能命名定案為 `agent-<slug>`
- 2026-08-03：前綴改由來源 `SKILL.md` 直接帶（不再安裝時改寫），`install.ps1` 改為驗證＋原樣複製
- 2026-08-03：Antigravity 正名為 **Antigravity 2.0 桌面 App**（非 IDE），全 repo 相關描述改寫
- 2026-08-18：新增 #06 連接 Cloudflare
- 2026-09-10：新增 #07 連接 ComfyUI，定案走官方 `comfy-cli`（不走 MCP）
- 2026-09-14：#06 加入 D1 資料庫與 API Worker；`TEMPLATE.md` 的 SKILL 行數放寬為目標 120／上限 150
- 2026-09-15：#07 實測 MiniMax H3 影片與 Music 3 音樂；技能加入附屬檔結構（#07 `models/`、#06 `references/`），實測 Codex、OpenCode、Antigravity 都讀得到，通則寫入 `TEMPLATE.md`〈附屬檔〉
- 2026-09-15：#07 H3 在 16GB RTX 50 系列的預設由 NVFP4＋8 步 LoRA 改為 NVFP4 20 步；步驟九加入官方撰寫指南的台詞格式（guide v0.9）
- 2026-09-15：#07 實測 Z-Image 在圖中寫繁體中文（48 張招牌），結論是限制在字形不在字數，寫入 `models/z-image-turbo.md`〈畫面中的中文字〉（guide v0.10）；海報實測確認猜不到哪些繁體字會錯，海報與資訊圖表改用無字底圖＋疊字（v0.11）
- 2026-09-16：#07 補上「產出物內嵌完整工作流程」——PNG 的 `tEXt`、MP4 的容器 metadata 都帶提示詞全文與模型 seed，發布前要提醒使用者清除（guide v0.12）
- 2026-09-16：#07 實測 MiniMax H3 **Ref2VA**（PC-YI-FY 下載全套 ref2va 五檔約 44 GB）——一張人物照＋文字就能把人放進全新場景；4 步 turbo LoRA 會崩、深度與機位由 seed 決定、特效要寫起點路徑終點，寫入 `models/minimax-h3.md`（guide v0.13）
- 2026-09-18：#07 實測 H3 **多段短片**（四段約 23 秒）——定妝照、去人的場景版、參考聲音統一各段；大特寫會禿、雙人對話推近擋不住、視線約 4 秒衰減、段落接點要換機位；FL2VA 首尾幀接縫無痕但較不像；comfy-cli 讀不了 0.36.0 的 i2v 範本改走 `POST /prompt`；新增 `models/qwen-image-edit.md`（guide v0.14）
- 2026-09-20：#07 實測 H3 **參考影片**（四組對照，含刪掉機位句的 C／D）——不控制機位、不搬運內容（不必去人）、成本 3.5 倍，只有風格偏移；`ref_video_0` 型別是 IMAGE 要 `LoadVideo → GetVideoComponents` 轉接；「Blender 灰模 previz」是 Seedance 2.5 的玩法不可搬用（guide 步驟九加警告，版號未升）
- 2026-09-21：新增 #08 Blender 背景 `bpy` runner；2026-09-22 升級 v0.3，以 Blender Lab 官方 MCP 作即時主線、runner 作可重現備援
- 2026-10-11：#05 生圖新增**路線 C**——沒有內建生圖的 agent（Claude Code、OpenCode）以 `codex exec` 借用 Codex 內建生圖，不需 API Key；Windows MSIX 版 `codex.exe` 不在 PATH，以 `Get-AppxPackage OpenAI.Codex` 現查（guide v1.2）
- 2026-10-11：#07 補 Windows on ARM（RTX Spark，未實機驗證）注意事項，放 `skills/comfyui/references/windows-arm.md`；#07 `SKILL.md` 剛好 150 行，之後新增內容一律放附屬檔
- 2026-10-12：#07 實測 H3 **動作參考**——Blender 灰模動作片接 `<Video 1>`，兩個 seed 都照做舉手、轉身、蹲下且時間逐格對齊，主體大小位置也跟參考；推翻 09-20「灰模 previz 不可搬用」的警告（只對機位成立），寫入 `models/minimax-h3.md`〈動作參考〉（guide v0.15）
- 2026-10-12：#07 補測 H3 動作參考三項——人物照＋灰模動作片可同時用（指定的人做指定的動作）；灰模片的**運鏡會跟且壓過文字**；動作句不提 `<Video 1>` 時參考片幾乎無效但照樣慢 3.5 倍（guide v0.16）
- 2026-10-13：#07 測完 H3 動作參考剩下三項——同一句裡又照參考片又寫別的動作會兩邊各做一半（局部替換要指名哪一段）；手指會逐根照做，但人偶臉上的色塊五官會被貼到真人臉上，改成同色浮雕即可；10 秒照做、每步 3.2 倍（guide v0.17）
- 2026-10-13：#07 H3 動作參考第四輪——同色浮雕臉換 seed 仍會被貼上五官，改成同材質挖凹陷（嘴、眼窩）兩個 seed 都沒貼且表情對時；多段參考影片可同時接但成本疊加，兩人同框一支片即可；參考片的音軌接了就被原樣搬進成品、提示詞不提也一樣（guide v0.18）
- 2026-10-20：repo 由 `agents-lazy-guide` 改名 `agent-setup-guide`；技能安裝名改為 `setup-*`／`draw`／`comfyui`／`blender`，`agents.json` 改用每個 topic 的 `skillName`（取代 `prefix`）
- 2026-10-27：第一台 RTX Spark（LT-YI-RS）上機——Codex 改以 `~/.codex` 偵測；Claude 桌面版 MSIX 會導向 AppData 寫入、智慧型應用程式控制會擋 uv 下載的 Python，寫進 #00；ComfyUI Desktop ARM64 版直接用到 CUDA、`vram_total` 高估，改寫 #07 `references/windows-arm.md`；#01 釘 `cryptography` 46.0.3；#05 路線 C 在 Codex 0.164 的 `exec` 沒有內建生圖
- 2026-10-28：#07 實測保留旋律換曲風——YuE2 cover（官方內建）中文會被唱成粵語、旋律不逐音照譜，ACE-Step 1.5 參考音訊旋律跑掉；結論是生成模型做不到逐音照譜，新增 `models/yue2.md`、`models/ace-step.md`（guide v0.19）
- 2026-10-29：#07 修正上一條結論——YuE2 前段照得不錯，當初的「旋律跑掉」可能只是後段錯位，能否逐音照譜改為**未確定**，ACE-Step 1.5 參考音訊 cover 也改為未確定；中文被唱成粵語仍確定（guide v0.20）

- 2026-11-01：#06 參考上游 `agent-connect-lazy-pack` 加入資源名稱自動產生與可中斷續跑（guide v0.5）；上游無授權條款，文字與腳本皆重寫，名稱完全不用 Email（`cf-` 加隨機數字），以免帳號名稱進公開網址與 repo
- 2026-11-23：新增 #09 連接 Suno——官方遠端 MCP（`https://api.suno.com/mcp`、瀏覽器登入），Claude Code 實測註冊與 `account-usage`；生成、Codex／OpenCode／Antigravity 未實測
- 2026-11-27：新增 #10 連接 ElevenLabs——官方遠端 MCP（`https://api.elevenlabs.io/v1/mcp`、OAuth）；11-28 加入 REST API 路線（API Key、`scripts/elevenlabs_api.py`），逐字時間碼優先用 API（guide v0.4）
- 2026-11-30：`install.ps1 -Force` 改為先刪整個目標技能資料夾再複製（不留已刪除的附屬檔）；`validate.ps1` 改以 `git ls-files` 列檔並檢查 `skillName` 必填、合法、不重複
- 2026-11-30：#05、#06、#07 的 `SKILL.md` 把只在特定情況才走的分支搬到 `references/`，三份都降到 120 行內（#07 150 → 120）；CI 改跑 `validate.ps1 -Strict`，之後超過 120 行目標就會被擋下
- 2026-12-06：新增 #11 連接 Google Flow——Flow 沒有公開 API，改用官方 `chrome-devtools-mcp@1.15.0 --autoConnect` 操作使用者的 Chrome；本機實測連線、上傳（`upload_file` 對「上傳」選單項目、只准系統暫存資料夾、同專案第一次跳使用權確認）、用檔名掛素材都沒觸發異常活動；生成下載與 Codex／OpenCode／Antigravity 待實測。做法參考 mathruffian-dot/shanshiba-workflow-flow，由 media-video-specs 的影片流程拆出連接部分
- 2026-12-09：移除 #11 Google Flow（`setup-flow` 技能與教學），主題回到 #00–#10；內容留在 git 歷史（`0aef7e7`）
- 2026-12-11：`skills/` 的資料夾由 `<編號>-<slug>` 改為等於 `skillName`（`skills/02-github` → `skills/setup-github`），順序只記在 `agents.json` 的 `no`；`validate.ps1` 加檢查
- 2026-12-07：#05 生圖路線順序改為 C（Codex CLI）→ B（OpenAI API）→ A（內建），四個 agent 一律適用，前一順位不可用時詢問才切換（guide v1.3）
- 2026-12-11：#05 新增**路線 D：Google Gemini API（Nano Banana）**——`skills/draw/gemini.py` 走 google-genai 的 Interactions API、預設 `gemini-nano-banana-3`＋1K，金鑰放 `~/.gemini.env`（`GEMINI_API_KEY`）；順序改為 C → B → D → A，點名 Gemini／Nano Banana 直接走 D；v1 API 只回 JPEG，生圖已實測、改圖未實測（guide v1.5）
- 2026-12-12：#05 生圖路線順序改為 B（OpenAI API）→ D（Gemini API）→ A（內建）→ C（Codex CLI），Codex CLI 代為生圖降為最後順位；路線 A 由「agent 內建生圖」改為呼叫 **Antigravity CLI**（`agy -p`）代畫，實測 1024×1024 JPEG 約 42 秒，`agy` 自己複製會被權限檢查擋下、改由呼叫端複製（guide v1.6）

## 目標與路線圖

- [x] 階段一：建立差異表（`agents.json`）、寫作規範（`TEMPLATE.md`）、安裝腳本（`scripts/install.ps1`）
- [x] 階段二：#02 GitHub 試作並驗證四個 agent 都能正確安裝
- [x] 階段三：搬移其餘五個主題（#00 環境建置、#01 Gemini Notebook、#03 Obsidian、#04 Firebase、#05 生圖），並加入批次安裝入口
- [x] 階段四：**一次切換上線** —— 四個 agent 各裝 7 個技能，並清除舊 repo 留下的 24 個各自前綴技能
- [x] 階段五：查證四家官方文件，確立命名規則（見「技能命名規則」）並回寫 `agents.json` 的 `skillDiscovery`
- [x] 階段六：`agent-setup-antigravity` 編號對齊其他三份（03 Obsidian／04 Firebase／05 生圖）
- [x] 階段七：來源 `SKILL.md` 的 `name` 直接帶 `agent-` 前綴，`install.ps1` 停止改寫（相容 `skill-sync`）
- [ ] 階段八：舊四個 repo 的 README 改成指向本 repo 的 stub（不刪除）
- [ ] 階段九：實機驗證各主題流程（目前內容為文件整併，尚未逐項重跑實測）

## 技能命名規則（定案）

安裝名登記在 `agents.json` 每個 topic 的 **`skillName`**，**四個 agent 完全相同**。兩條規則不可違反：

1. **名稱必須四家相同。** OpenCode 會同時掃描 `~/.claude/skills` 與 `~/.agents/skills`，
   改成各自的 `claude-`／`codex-` 會讓同一主題在 OpenCode 出現三份；四家同名才會自動去重。
   實測：切換前載入 35 個技能、六主題佔 18 份；切換後 23 個、六主題各 1 份。
2. **來源 `SKILL.md` 的 `name` 直接寫安裝名**（`setup-github`）。
   2026-08-03 從「安裝時加前綴」改為「來源就帶前綴」：`skill-sync` 以來源 frontmatter 的
   `name` 決定安裝名並逐檔比對 hash，安裝時改寫會讓來源（`github`）與副本（`setup-github`）
   對不起來而報錯。`install.ps1` 現在只**驗證** `name == skillName`，不改寫、原樣複製。

2026-10-20 全 `agents/` 改名時，安裝名由統一的 `agent-<slug>` 改為：連接／安裝類 `setup-<slug>`（`setup-env`、`setup-github`）、
日常工具類不帶前綴（`draw`、`comfyui`、`blender`）。名稱不再能由 slug 推出，所以 `agents.json` 改為每個 topic 各自寫 `skillName`。

## 資料夾結構

```
agent-setup-guide/
├── .github/workflows/
│   └── validate.yml     CI：每次 push 與 PR 用 Windows PowerShell 5.1 跑 validate.ps1
├── README.md            人看的索引
├── INSTALL.md           AI Agent 讀的安裝入口（★ 不可改名為 SKILL.md）
├── agents.json          ★ 四個 agent 的差異表，唯一的差異來源
├── TEMPLATE.md          懶人包寫作規範
├── AGENTS.md            本檔（專案藍圖）
├── handoff.md           交接檔
├── CLAUDE.md            橋接檔（@AGENTS.md）
├── guides/              人看的完整教學，一主題一份
│   ├── 00-環境建置.md
│   ├── 01-連接-Gemini-Notebook.md
│   ├── 02-連接-GitHub.md
│   ├── 03-連接-Obsidian.md
│   ├── 04-連接-Firebase.md
│   ├── 05-生圖.md
│   ├── 06-連接-Cloudflare.md
│   ├── 07-連接-ComfyUI.md
│   ├── 08-連接-Blender.md
│   ├── 09-連接-Suno.md
│   ├── 10-連接-ElevenLabs.md
│   ├── 附錄A-外部工具選路.md     沒有技能的附錄，登記在 agents.json 的 extraGuides
│   └── 附錄B-建置第二大腦.md
├── skills/              agent 執行的精簡步驟，一主題一份（資料夾名＝安裝名，以下照章號 00–10 列出）
│   ├── setup-env/SKILL.md
│   ├── setup-gemini-notebook/SKILL.md
│   ├── setup-github/SKILL.md
│   ├── setup-obsidian/SKILL.md
│   ├── setup-firebase/SKILL.md
│   ├── draw/SKILL.md ＋ draw.py、gemini.py（路線 D：Gemini API）、cover.py（封面裁切與疊字）、references/（antigravity-cli.md：路線 A；codex-cli.md：路線 C；gemini-api.md：路線 D；cover.md：做封面）
│   ├── setup-cloudflare/SKILL.md ＋ references/（D1、自動部署比較與路線 A、路線 B，隨技能安裝）、scripts/resource-name.mjs（資源名稱）
│   ├── comfyui/SKILL.md ＋ models/（各模型筆記）、references/（背景啟動、補模型、腳本與批次、發布前清除、Windows on ARM），隨技能安裝
│   ├── blender/SKILL.md ＋ scripts/、templates/、references/（官方 MCP＋背景 runner）
│   ├── setup-suno/SKILL.md     Suno 官方遠端 MCP（api.suno.com/mcp）
│   └── setup-elevenlabs/SKILL.md ＋ references/（REST API）、scripts/elevenlabs_api.py（ElevenLabs 官方遠端 MCP＋REST API）
└── scripts/
    ├── install.ps1      讀 agents.json，裝到各 agent 的正確目錄
    └── validate.ps1     讀 agents.json，驗證結構、命名、編碼與三處清單一致（-Strict 連警告都當失敗）
```

## 同步層級（本專案初始化至第三層級）

| 層級 | 平台 | 位置 | 讀取時機 |
|------|------|------|---------|
| L1 | 本地（GDrive） | `AGENTS.md`＋`handoff.md`＋`CLAUDE.md`（橋接） | 每個 session |
| L2 | GitHub | [changyiwu/agent-setup-guide](https://github.com/changyiwu/agent-setup-guide)（**公開**） | 指定時 |
| L3 | Obsidian | `agent-setup-guide/專案工作流程.md` | 有需要時 |

## 四個 Agent 差異對照

| | 全域技能目錄 | 是否多路掃描 |
|---|---|---|
| Claude Code | `~/.claude/skills/` | 否 |
| Codex | `~/.agents/skills/` | 否 |
| OpenCode | `~/.config/opencode/skills/` | **是**，另讀 `~/.claude/skills`、`~/.agents/skills` |
| Antigravity | `~/.gemini/config/skills/` | 否 |

> **Antigravity 一律指 Antigravity 2.0 桌面 App**（獨立的 agent 應用），**不是程式編輯器／IDE**。
> 文件與技能都不得再以「IDE」稱呼它，也不要沿用舊版 IDE 的行為推論（例如內建生圖）。
>
> `~/.gemini/antigravity-cli/` 目前**刻意不納入技能安裝**，只支援桌面 App。要把技能裝進 CLI 時，先查證它讀哪個技能／MCP 路徑再補，
> **不得沿用桌面 App 的 `~/.gemini/config/`**。例外：#05 路線 A 把 Antigravity CLI（`agy`）當成生圖工具呼叫，這不涉及安裝。

完整差異（安裝指令、各 agent 注意事項）以 `agents.json` 為準，**不要在別處另存一份**。

## 專案專屬規則

- **不要為了某個 agent 開新檔案。** 差異依序考慮：能不能寫進 `agents.json` →
  能不能寫進該篇的「依你的 Agent」表格 → 才考慮在 `agents.json` 的 `notes` 說明。
  任何情況都不要建 `guides/02-連接-GitHub-codex.md` 這種檔案。
- **`skills/*/SKILL.md` 的 frontmatter `name` 一律等於 `agents.json` 該 topic 的 `skillName`**（例如 `setup-github`），
  與安裝後的資料夾名一致（OpenCode 硬性要求）。`install.ps1` 只驗證不改寫。
  description 也不要提到特定 agent 名稱。
  **名稱必須四家相同** —— 改成各自的 `claude-`／`codex-` 前綴會讓 OpenCode 同時看到三份同主題技能。
- **`skills/` 的資料夾名一律等於 `skillName`，不帶編號**（`skills/setup-github`）。主題順序只記在 `agents.json`
  每個 topic 的 `no`（陣列也照 `no` 排）；`guides/` 的檔名仍帶編號。新增主題時給下一個 `no`，不要在資料夾名加編號。
- **附錄（`guides/附錄*.md`）只有教學、沒有技能**，登記在 `agents.json` 的 `extraGuides`，README 要有連結（`validate.ps1` 會查）。
  不要為附錄補 `SKILL.md`，也不要把該進技能的執行步驟放進附錄。2026-12-24 由 `agent-tools-map`、`agent-second-brain` 併入，那兩個 repo 已不存在，不要再引用。
- **附錄 A 的服務快查表每一列都要有查證日期與來源**；沒重查過的標「未查證」，不可用推測補齊。各 agent 的 MCP 設定寫法只放各篇的〈依你的 Agent〉，不在附錄 A 再寫一份。
- **附錄 B 的 agent 對照表只收查證過的**（規則檔放錯位置不會報錯，寫錯比留白糟）。vault 結構全 repo 只用一套說法：五個資料夾，其中 `01`→`02`→`03` 是三層；
  vault 的筆記規則只維護 `AGENTS.md` 一份，其他檔名一律是只有 import 的橋接檔。Antigravity 讀不讀 vault 根的 `AGENTS.md` 仍是「待實測」，實測前不要把話說死。
- **根目錄不可出現 `SKILL.md`** —— `npx skills` 會把整個 repo 當成單一 Skill，
  導致 `skills/` 底下的項目列不出來。入口固定用 `INSTALL.md`。
- **執行必需的指令與參數一律寫在 `SKILL.md` 本文**，不可只寫「見 guide」。安裝只複製 `skills/<skillName>/`，
  技能在其他專案載入時讀不到 `guides/`；guide 只放背景、原因與常見問題。
- **新增或修改主題後**，同步更新 `agents.json` 的 `topics`、`README.md`、`INSTALL.md` 三處清單。
- 合併既有內容時**取聯集**，四份來源都要讀完再動筆，不要挑一份當基底。
- 舊四個 repo 保留不刪（`agent-setup-claude` 是公開 repo，刪除會斷他人連結）。
- 本專案改編自原作者三師爸的 `claude-code-lazy-packs`（MIT），**致謝須保留於 README.md**。
- **`agents.json` 的 `skillName` 與來源 `name` 必須一致**，否則 `install.ps1` 會擋下。要改名得**同時改兩處**，並清掉舊名稱的孤兒資料夾——名稱不同不會互相覆蓋，舊的會留在原地。
- **涉及對外發布的步驟，必須有使用者涵蓋本次發布的明確授權。** #06 Cloudflare 可在授權後由 agent 執行 `wrangler deploy`，或推送會觸發自動部署的 production branch；OAuth 登入仍由使用者操作。其他主題維持原本的手動要求。
- **需要瀏覽器 OAuth 的登入一律標 🖐️ 手動**（`wrangler login`、`gh auth login`、`firebase login`…）。四家 agent 的內建執行環境都不是互動式終端，agent 代跑會卡住；也不得改用「請把 token 貼給我」的替代做法。
- **技能目錄會被其他 session 或 `skill-sync` 同時改動**。要回報目錄狀態就**當場重列一次**，不要引用記憶或 `handoff.md` 的舊紀錄。
- **#04 Firebase 的預設是「完全不碰線上安全規則」**（採 Claude 版最新做法）；Codex 舊版的規則部署流程已降級為需明確同意的進階章節。改動這段前先確認這個取捨還成立。
- **#07 ComfyUI 一律走官方 `comfy-cli`，不走 MCP，也不執行 `comfy skills install`**（它會寫入 `~/.claude/` 與家目錄的 `AGENTS.md`，繞過本 repo 的安裝規則）。需要官方深入資料時用 `comfy skills show` 臨時讀。改動這段前先確認這個取捨還成立。
- **#07 的模型專屬內容（版本選擇、欄位地址、提示詞要點、實測數據）寫在 `skills/comfyui/models/<模型>.md`**，
  `SKILL.md` 只留通用流程與〈模型筆記〉索引表。新增模型就新增一份筆記並補進索引表，不要再寫進 `SKILL.md` 本文。
  筆記隨技能安裝（`install.ps1`、`skill-sync` 都遞迴複製），可以放執行必需的內容；給人看的原因與量測方式仍放 guide。
  這是 `TEMPLATE.md`〈附屬檔〉通則的一例（#06 的 `references/` 同理）。
- **#08 Blender 使用已安裝的 Blender 執行檔＋`bpy`**，不以 `pip install bpy` 取代。即時查看、參考圖對形與
  多輪微調走 Blender Lab 官方 MCP；一次性、批次與 CI 走背景 runner。MCP 只綁 `localhost:9876`，安裝／啟用前
  必須說明其會執行 LLM 產生的 Python 並取得同意；不可改成區網或公開介面。
  原始 `.blend` 只當輸入、結果另存專案 `blender/`；兩種模式都停用 autoexec。
- **#06 預設是純靜態站，D1 只在使用者要求存資料時才做，不主動提議。**
  **建立與正式資料庫遷移由 agent 在使用者當下同意後執行**（不算對外發布，故不比照 `wrangler deploy`）；
  **刪除資料庫與 time-travel 還原一律由使用者自己執行**，也不得改用 MCP 的刪除工具。
  **建立資源與改資料表結構走 Wrangler，Cloudflare MCP 只用來查看**——兩者各自授權、帳號可能不同，
  且結構不走遷移檔會讓本機與正式對不起來（並非 MCP 會繞過同意點，這個說法是錯的）。
  agent 的非互動環境會讓 `d1 migrations apply --remote` 自動跳過 Wrangler 的確認，同意必須由技能本文要求 agent 先問。
  D1 的執行細節放在 `skills/setup-cloudflare/references/d1.md`，但建立與正式遷移這兩個同意點仍要在 `SKILL.md` 步驟 11 與〈安全規則〉點名。
  改動這段前先確認這個取捨還成立。

- **#09 Suno 會扣使用者的 Suno 點數**：每次生成、翻唱、延長、混搭、分軌、轉 MIDI 前都要說明次數與成本並取得同意；
  `max_mode` 只在使用者點名時開；下載回 `requires_credit` 先問。這些同意點必須留在 `SKILL.md` 本文。

- **#10 ElevenLabs 會扣使用者的點數／字元額度**：MCP 與 REST API 兩條路線的生成、轉錄、強制對齊前，都要說明操作、模型、
  份數／字數與計費方式並取得本次同意；驗收只用不扣點的查詢（`account_get_usage`、`elevenlabs_api.py check`）。
  API Key 由使用者自己寫進本機設定檔，不得請使用者貼進對話。這些同意點必須留在 `SKILL.md` 本文。

## 三個檔案的職責（依「時效性」分家，不是依「詳細程度」）

| 檔案 | 時效 | 寫入方式 | 放什麼 |
|------|------|---------|--------|
| `handoff.md` | **只對下一個 session 有效**，過期即丟 | 每次收工整份重寫 | 做到哪、下一步、**這次**的暫時 workaround |
| `AGENTS.md`（本檔） | **長期有效**，每個 session 都適用 | 只有規則本身變了才改 | 目標、路線圖、常設規則、結構 |
| Obsidian／`git log` | **歷史**：發生過什麼、為什麼 | 只增不刪 | 決策紀錄、踩坑完整版、逐次進度 |

驗收標準：**`handoff.md` 整份刪掉，不應損失任何長期資訊**——會的話代表該升級進本檔卻沒升級。

**本檔不要出現的東西**：❌ `## 最近進度`／逐次工作紀錄、❌ 決策理由與踩坑完整版。歷史寫 L3 筆記的〈🗓️ 最近更動紀錄〉〈🧠 決策紀錄〉〈🕳️ 踩坑筆記〉；踩過的坑只把**結論**收斂成一條祈使句寫進〈工作約定〉，原因留 L3。

## 工作約定

- 任何 Agent、任何電腦：**開工先讀 `handoff.md`，收工必更新 `handoff.md`**
- 修改共用檔案前先讀最新內容，避免覆蓋其他 Agent 的變更
- 所有回應與文件使用繁體中文
- 修改前先確認計畫，優先保留原有資料結構
- 改動安裝腳本後，**先用沙箱實測**（複製 `scripts/` + `skills/` 到暫存區、
  改寫 `agents.json` 的 `detectDir`/`skillsDir` 指向假目錄再跑），不要直接動真實技能目錄
- **改動 repo 後跑 `scripts/validate.ps1`**（新增主題、改 `SKILL.md`、改 `agents.json` 都算）。
  CI 每次 push 與 PR 都會跑同一支，本機先跑可省一輪來回。腳本一切讀 `agents.json`，
  不硬編碼任何主題名或 agent 名，**新增主題不必改它**；`-Strict` 會把警告也當失敗，**CI 跑的就是 `-Strict`**，本機也用它驗。
  `SKILL.md` 超過 120 行時把只在特定情況才走的分支搬到 `references/`（見 `TEMPLATE.md`〈附屬檔〉），不要放任警告
- **`scripts/*.ps1` 必須保留 UTF-8 BOM**（`validate.ps1` 會擋下沒 BOM 的）。它們宣告 `#Requires -Version 5.1`，
  好讓沒裝 PowerShell 7 的電腦也能直接跑；但 Windows PowerShell 5.1 讀「無 BOM 的 UTF-8」
  會當成 ANSI，檔內中文全部亂碼、解析階段就失敗。用編輯器另存時要確認 BOM 沒被拿掉
- **全域技能目錄不在雲端硬碟，每台電腦都要各自跑一次安裝。** 換電腦接手時先確認
  `~/.claude/skills` 等四個目錄裝的是現行名稱（`setup-*`、`draw`…）還是舊名（`agent-*`），不要以 `handoff.md` 的記錄為準
- **用指令測其他 agent 的技能行為時，一律在空資料夾跑，並要求回報讀到的檔案路徑**（才分得出讀的是技能副本還是 repo 原始檔）。
  Codex 用 App 附帶的 `~/.codex/.sandbox-bin/codex.exe exec --skip-git-repo-check --ephemeral -s read-only`，
  預設模型不被支援就加 `-m` 指定，不改使用者設定；OpenCode 的 `opencode run` 會自動拒絕權限為 ask 的技能，
  用環境變數 `OPENCODE_CONFIG_CONTENT` 只對該次允許所需技能，**不要用 `--auto`**（會核准所有未明確禁止的權限）；
  Antigravity 只有桌面 App，要用畫面操作
- **判斷 OpenCode 有沒有載到技能，看 `opencode run --format json` 的 tool 事件，不要以模型的回覆為準**——
  預設模型可能是本機小模型，實測會照叫 Skill 工具但回覆完全偏題。`opencode debug skill` 列出掃到的技能與來源路徑
  （同名多路只留一份），`opencode debug agent build` 看實際生效的權限（沒有 `permission` 區塊時走內建的 `"*": allow`）
- **新裝工具後，已開著的終端機與 agent 要重開**；agent 內可先用
  `$env:Path = [Environment]::GetEnvironmentVariable('Path','Machine') + ';' + [Environment]::GetEnvironmentVariable('Path','User')` 臨時刷新
- **在 Claude 桌面版（MSIX）裡不要 `npm install -g`**：寫入會被導向桌面版自己的 AppData 副本，其他 agent 看不到；改用 `npx` 或完整路徑（例：`C:\Program Files\nodejs\npx.cmd`）
- **repo 在雲端硬碟，`.git` 本身也跨機同步**：`.git/FETCH_HEAD` 的時間戳可能是別台留下的，
  開工時不可依它跳過 `git fetch`，一律實跑
- **產出一律放 `output/`**：本專案產生的檔案或資料夾（成品、匯出、報表、生成圖、渲染等）預設放專案根目錄的 `output/`，不另開 `outputs/`、`exports/`、`generated/`、`out/` 之類的資料夾，方便找；`output/` 不進 git。部署工具指定的建置目錄（`dist/`、`build/`）不在此限

## Claude Code 專屬

- 動 `scripts/install.ps1` 前先用沙箱驗證，不要對真實的 `~/.claude/skills/` 直接測試。
