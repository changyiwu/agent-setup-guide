# AI Agent 通用懶人包

> 一份懶人包，四個 agent 通用：**Claude Code / Codex / OpenCode / Antigravity**。

---

## 設計

四個 agent 之間的差異其實只有兩件事：**全域技能目錄、安裝方式**。一張表就能表達，不需要四份文件。所以：

- 內容只留**一份**，放在 `guides/`（人看的教學）與 `skills/`（agent 執行的步驟）
- 差異全部集中在 **`agents.json`**
- 技能名稱四個 agent **完全相同**（連接／安裝類 `setup-*`，日常工具類 `draw`／`comfyui`／`blender`）

---

## 使用方式

### 給使用者

1. 把整個 repo 交給你的 agent
2. 說「安裝懶人包」
3. Agent 會讀 `INSTALL.md`，列出項目讓你選，然後裝到正確的全域目錄

### 給 AI Agent

讀 [`INSTALL.md`](INSTALL.md)。

### 手動安裝

```powershell
powershell -ExecutionPolicy Bypass -File "scripts/install.ps1" -Agent claude -Topic github
```

`-Agent` 可填 `claude` / `codex` / `opencode` / `antigravity` / `all`；
`-Topic` 省略即全部；加 `-ListOnly` 只看不寫；加 `-Force` 覆蓋既有安裝。

---

## 懶人包清單

| 編號 | 主題 | 教學 | 技能 |
|------|------|------|------|
| 00 | 環境建置 | [教學](guides/00-環境建置.md) | `skills/setup-env` |
| 01 | 連接 Gemini Notebook | [教學](guides/01-連接-Gemini-Notebook.md) | `skills/setup-gemini-notebook` |
| 02 | 連接 GitHub | [教學](guides/02-連接-GitHub.md) | `skills/setup-github` |
| 03 | 連接 Obsidian 第二大腦 | [教學](guides/03-連接-Obsidian.md) | `skills/setup-obsidian` |
| 04 | 連接 Firebase 資料庫 | [教學](guides/04-連接-Firebase.md) | `skills/setup-firebase` |
| 05 | 生圖 | [教學](guides/05-生圖.md) | `skills/draw`（含 `draw.py`、Gemini 用的 `gemini.py`、封面用的 `cover.py`） |
| 06 | 連接 Cloudflare | [教學](guides/06-連接-Cloudflare.md) | `skills/setup-cloudflare` |
| 07 | 連接 ComfyUI | [教學](guides/07-連接-ComfyUI.md) | `skills/comfyui` |
| 08 | 連接 Blender 做 3D 建模 | [教學](guides/08-連接-Blender.md) | `skills/blender` |
| 09 | 連接 Suno | [教學](guides/09-連接-Suno.md) | `skills/setup-suno`（歌詞時間碼優先用官方 MCP） |
| 10 | 連接 ElevenLabs | [教學](guides/10-連接-ElevenLabs.md) | `skills/setup-elevenlabs`（含 `elevenlabs_api.py`，逐字時間碼優先用 API） |
| 11 | 連接 Fish Audio | [教學](guides/11-連接-Fish-Audio.md) | `skills/setup-fish-audio`（含 `fish_audio_api.py`，配音附時間碼與轉錄） |

### 附錄（只有教學，沒有技能）

| 附錄 | 用途 |
|------|------|
| [附錄 A：外部工具選路](guides/附錄A-外部工具選路.md) | 要接的服務沒有專篇時，照這裡訪談、選通道與授權、驗收、記錄；附 Supabase、Notion、Padlet、Google Workspace 快查 |
| [附錄 B：建置第二大腦](guides/附錄B-建置第二大腦.md) | 接上 Obsidian（#03）之後，把 vault 整理成五個資料夾、兩層規則檔、模板與每週重整流程 |

> 兩份附錄於 2026-12-24 由 `agent-tools-map`、`agent-second-brain` 併入，那兩個 repo 不再維護。

---

## Repo 結構

```
agent-setup-guide/
├── README.md            # 你正在看的，人看的索引
├── INSTALL.md           # AI Agent 讀的安裝入口（不可改名為 SKILL.md）
├── agents.json          # ★ 四個 agent 的差異表，唯一的差異來源
├── TEMPLATE.md          # 懶人包寫作規範
├── docs/rules/          # 維護者改這個 repo 時讀的規則，分工作放（索引在 AGENTS.md）
├── guides/              # 人看的完整教學，一主題一份；另有不對應技能的附錄 A、B
├── skills/              # Agent 執行的精簡步驟，一主題一份
├── scripts/
│   ├── install.ps1      # 讀 agents.json，裝到各 agent 的正確目錄
│   └── validate.ps1     # 驗證結構、命名、編碼與三處清單一致（CI 跑 -Strict）
├── tests/               # cover.py 與 fish_audio_api.py 的回歸測試
└── .github/workflows/   # CI：每次 push 與 PR 用 Windows PowerShell 5.1 跑 validate.ps1 與測試
```

**兩層設計**：`guides/` 給人看（含背景、註冊引導、常見問題），`skills/` 給 agent 執行
（精簡步驟、安全規則、復原）。兩層都只有一份，不因 agent 而分岔。

---

## Agent 差異對照

| | 全域技能目錄 |
|---|---|
| Claude Code | `~/.claude/skills/` |
| Codex | `~/.agents/skills/` |
| OpenCode | `~/.config/opencode/skills/` |
| Antigravity | `~/.gemini/config/skills/` |

> 這裡的 **Antigravity 指 Antigravity 2.0 桌面 App**（獨立的 agent 應用），不是程式編輯器／IDE。

技能名稱四個 agent 相同：`setup-github`、`setup-obsidian`、
`setup-firebase`、`draw`、`setup-env`、`setup-gemini-notebook`、`setup-cloudflare`、
`comfyui`、`blender`、`setup-suno`、`setup-elevenlabs`、`setup-fish-audio`。

> **重點是「四家同名」，不是「有沒有前綴」。** OpenCode 會同時掃描 `~/.claude/skills`
> 與 `~/.agents/skills`，所以用**各自**的前綴（`claude-github`／`codex-github`／
> `opencode-github`）會讓同一主題在 OpenCode 裡出現三份；四家同名則會被自動去重成一份。
> 實測（opencode 1.17.11）：切換前載入 35 個技能、六主題佔 18 份；切換後 23 個、六主題各 1 份。
>
> 連接／安裝類加 `setup-`，是因為純 slug（`github`、`firebase`）太泛用、容易誤觸發；
> `draw`、`comfyui`、`blender` 是日常工具，名稱本身就夠明確。

完整差異（安裝指令、探索路徑、各 agent 注意事項）見 [`agents.json`](agents.json)。

---

## 重新安裝或更新

技能裝在每台電腦的家目錄裡，換一台電腦就要各自跑一次安裝：

```powershell
powershell -ExecutionPolicy Bypass -File "scripts/install.ps1" -Agent all -Force
```

> 改名要同時改 `agents.json` 的 `skillName` 與該 `SKILL.md` 的 `name`（兩者不符會被腳本擋下），
> 改完重裝，並記得清掉舊名稱的資料夾
> ——名稱不同的技能**不會互相覆蓋**，舊的會變成孤兒留在原地。

---

## 致謝與來源

本專案改編自原作者 **三師爸** 的
[claude-code-lazy-packs](https://github.com/mathruffian-dot/claude-code-lazy-packs)，
依自身使用需求整併為四 agent 通用版本。原始著作權歸原作者所有。

#06 Cloudflare 的資源名稱自動產生與可中斷續跑，構想來自三師爸的
[agent-connect-lazy-pack](https://github.com/mathruffian-dot/agent-connect-lazy-pack)。
該 repo 未附授權條款，故本專案只參考做法，文字與腳本皆為重寫。

## 授權

MIT License，歡迎自由使用與分享。
