# 懶人包安裝入口

> 這是給 AI Agent 讀的安裝流程。使用者只要說「安裝懶人包」，agent 就從這裡開始。

> ⚠️ **本檔不可改名為 `SKILL.md`。** 根目錄若存在 `SKILL.md`，`npx skills` 會把整個 repo
> 視為單一 Skill，導致 `skills/` 底下的項目無法被列出。

---

## 步驟一：辨識目前的 Agent

讀取 `agents.json`，依你自己是哪一個 agent 取得對應設定：

| Agent | 全域技能目錄 |
|---|---|
| Claude Code | `~/.claude/skills/` |
| Codex | `~/.agents/skills/` |
| OpenCode | `~/.config/opencode/skills/` |
| Antigravity | `~/.gemini/config/skills/` |

> **Antigravity 指 Antigravity 2.0 桌面 App**（獨立的 agent 應用），不是程式編輯器／IDE。

技能名稱**四個 agent 完全相同**：連接／安裝類用 `setup-` 前綴（`setup-github`、`setup-obsidian`…），日常工具類不帶前綴（`draw`、`comfyui`、`blender`）。

**目錄不存在＝這台電腦沒裝那個工具**，略過即可，不要建目錄、不要當成錯誤。

無法自我辨識時，直接問使用者。

---

## 步驟二：列出可安裝項目

| 編號 | 來源資料夾 | 安裝後名稱 | 說明 | 前置需求 |
|------|-----------|-----------|------|---------|
| 00 | `skills/setup-env` | `setup-env` | Node.js LTS、uv、agent 本體與登入 | 無 |
| 01 | `skills/setup-gemini-notebook` | `setup-gemini-notebook` | Gemini Notebook（原 NotebookLM）MCP | uv |
| 02 | `skills/setup-github` | `setup-github` | Git、GitHub CLI 與登入 | 無 |
| 03 | `skills/setup-obsidian` | `setup-obsidian` | Obsidian vault 連接 | Node.js、vault |
| 04 | `skills/setup-firebase` | `setup-firebase` | Firebase / Firestore MCP | Node.js、Google 帳號 |
| 05 | `skills/draw` | `draw` | 生圖（依序 gpt-image-2 API → Gemini API → Antigravity CLI → Codex CLI），含 `draw.py`、`gemini.py`；封面裁切與疊字（`cover.py`） | uv；做封面另需 Pillow（影片另需 ffmpeg） |
| 06 | `skills/setup-cloudflare` | `setup-cloudflare` | Wrangler 登入、部署靜態網站到 Workers，可選加 D1 資料庫與 API | Node.js 20+、Cloudflare 帳號 |
| 07 | `skills/comfyui` | `comfyui` | 用 comfy-cli 操作本機 ComfyUI：改參數、送出、取回生成結果 | uv、已安裝的 ComfyUI、NVIDIA 顯卡 8GB 以上 |
| 08 | `skills/blender` | `blender` | 用 Blender Lab 官方 MCP 即時建模，並以 bpy runner 批次重現 | uv、已安裝的 Blender 5.1 以上 |
| 09 | `skills/setup-suno` | `setup-suno` | Suno 官方 MCP：生成歌曲、翻唱、分軌、轉 MIDI、下載，優先取官方歌詞時間碼 | suno.com 帳號 |
| 10 | `skills/setup-elevenlabs` | `setup-elevenlabs` | ElevenLabs 官方 MCP（OAuth）與 REST API（API Key）。逐字時間碼優先用 API，附 `elevenlabs_api.py` | ElevenLabs 帳號（走 API 路線需另備 API Key 與 Python 3.10+） |
| 11 | `skills/setup-fish-audio` | `setup-fish-audio` | Fish Audio REST API（API Key）與官方 MCP（OAuth）：配音附時間碼、轉錄、查聲音，附 `fish_audio_api.py` | Fish Audio 帳號（走 API 路線需另備 API Key 與 Python 3.10+） |

以 Claude Code 為例，02 安裝後就是 `~/.claude/skills/setup-github/SKILL.md`。

> 來源的 `SKILL.md` 裡 `name` 就是安裝名（`setup-github`）。
> `install.ps1` 原樣複製、不改寫，只驗證 `name` 等於 `agents.json` 的 `skillName`。

---

## 步驟三：讓使用者選擇

問：「你要安裝哪些？輸入全部，或編號組合（例如 00, 02, 03）。」

> 安裝 Skill **不等於**授權執行它。裝完後每一項要不要實際執行（登入、建立遠端資源、寫入檔案），
> 都要逐項再確認。不可把一次「全部安裝」擴張成登入或建立資源的授權。

---

## 步驟四：安裝

在 repo 根目錄執行（四個 agent 都用同一個腳本）：

```powershell
powershell -ExecutionPolicy Bypass -File "scripts/install.ps1" -Agent <agent> -Topic <slug>
```

例：

```powershell
powershell -ExecutionPolicy Bypass -File "scripts/install.ps1" -Agent claude -Topic github
```

全部安裝：

```powershell
powershell -ExecutionPolicy Bypass -File "scripts/install.ps1" -Agent claude
```

先看會做什麼而不寫入：

```powershell
powershell -ExecutionPolicy Bypass -File "scripts/install.ps1" -Agent all -ListOnly
```

更新已存在的項目要加 `-Force`（預設不覆蓋，只回報「已存在」）。

四家的技能名稱相同，是為了讓會多路掃描的 OpenCode 自動去重成一份（原因見 `README.md`〈Agent 差異對照〉）。安裝時不要替任何一家加自己的前綴。

腳本會驗證來源 frontmatter 的 `name` 等於 `agents.json` 的 `skillName`，不一致就報錯要求改來源，
然後原樣複製整個資料夾（副本與原始檔逐位元組相同，`skill-sync` 的 hash 比對才會過）。
各 agent 的原生安裝指令記錄在 `nativeInstall`，僅作為腳本無法執行時的參考。

---

## 步驟五：驗收並回報

逐項確認 `<全域技能目錄>/<安裝名>/SKILL.md` 存在，且 frontmatter `name` 與資料夾名稱一致。

若只看到 `02-github` 這種帶編號的資料夾，視為命名錯誤，不得回報成功。

**舊版技能處理**：舊 repo 裝的是帶前綴的名稱（`claude-github`、`codex-github`、
`opencode-github`、`antigravity-github`…），與本 repo 的同名技能**不會互相覆蓋**，
會變成孤兒留在原地。另外還可能有已退役的 `codex-notebooklm`、`opencode-browser`、
`opencode-second-brain`、`antigravity-notebooklm`。
一律**先回報完整清單並取得使用者同意**，才處理。**不得自行覆蓋或刪除。**

每項回報 ✅／⚠️／❌，列出實際全域路徑，最後給總表，並註明：
安裝狀態、驗證結果、使用者仍需完成的互動步驟、建立的檔案或遠端資源、未執行或跳過的項目。
