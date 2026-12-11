---
name: draw
description: 生圖與封面技能。當使用者要求「畫一張」、「生一張圖」、「做一張圖」、「產生圖片」、「畫個封面」、「畫插圖」、「畫示意圖」、「畫分鏡」，或要「改這張圖」、「把背景換成 XX」等任何需要 AI 生成或修改圖像的情境時，請一定要使用此技能。優先執行本 Skill 同目錄的 draw.py 以 gpt-image-2 生圖（預設 quality low），其次 gemini.py 以 Google Gemini API（Nano Banana）生圖，都不可用時才依序交由本機已登入、具生圖能力的 agent 命令列程式代為生圖。使用者說「用 Gemini 生圖」「用 Nano Banana」時也使用此技能。圖片存到當前專案的 output/。也負責把底圖或影片的某一格做成 YouTube 縮圖、Reels 封面與貼文圖（同目錄的 cover.py：裁切、選用疊 6 字內大字、清 metadata）：使用者說「做封面」「做縮圖」「YouTube 封面」「Reels 封面」「幫這支片加封面字」「封面字要華麗一點」時也使用此技能。
---

# 生圖與封面

完整教學見 `guides/05-生圖.md`（含 OpenAI 與 Google AI Studio 儲值、API Key 取得）。

## 先選路線

依下列順序，**前一順位可用就走前一順位**（四個 agent 都一樣，包含 Codex 本身）：

1. **路線 B：OpenAI API + 同目錄的 `draw.py`** —— 已設定 `OPENAI_API_KEY` 時走這條。
2. **路線 D：Google Gemini API（Nano Banana）+ 同目錄的 `gemini.py`** —— 路線 B 不可用，且已設定 `GEMINI_API_KEY` 時走這條；
   使用者點名 Gemini／Nano Banana 時直接走。
3. **路線 A：呼叫 Antigravity CLI（`agy`）代為生圖** —— 路線 B、D 都不可用，且這台電腦裝了 `agy` 並已登入時走這條：
   扣的是 Antigravity 帳號的 Gemini 額度，不需要 API Key。
4. **路線 C：呼叫 Codex CLI 代為生圖** —— 上面三條都不可用，且這台電腦裝了 Codex、以 ChatGPT 帳號登入、
   `image_generation` 為 `true` 時才走：扣的是 ChatGPT 訂閱額度，不需要 API Key。

前一順位不可用時，**回報原因並詢問是否改走下一順位**，不要自動切換（路線 B、D 會產生 API 費用）；使用者指定路線就照指定。

> ⚠️ 訂閱額度（Antigravity、ChatGPT）與 API 帳單是**分開的兩套帳**。CLI 能生圖不代表 API 已開通。

## 附屬檔

| 情況 | 讀這個檔（相對於本技能資料夾） |
|---|---|
| 走路線 D（Gemini API） | `references/gemini-api.md`：前置檢查、`gemini.py` 指令與參數、費用、錯誤處理 |
| 走路線 A（Antigravity CLI 代為生圖） | `references/antigravity-cli.md`：找 `agy`、確認額度、`agy -p` 指令與取圖 |
| 走路線 C（Codex CLI 代為生圖） | `references/codex-cli.md`：找 `codex.exe`、確認登入、`exec` 指令與逾時 |
| 做封面（裁切、疊字、輸出） | `references/cover.md`：上字方式怎麼選、`cover.py` 參數、錯字檢查關卡 |

## 路線 B 流程（OpenAI API）

**前置檢查**：本 Skill 同目錄的 `draw.py` 存在；`uv --version` 可用（或 `python --version` ≥ 3.10）；
`OPENAI_API_KEY` 環境變數存在，或家目錄的 `.openai.env` 含該變數——**只回報「已設定／未設定」**，不可輸出金鑰內容。

先確認本 Skill 的實際目錄，再執行同目錄的 `draw.py`：

```powershell
uv run --with openai python "<本 Skill 目錄>/draw.py" "<完整提示詞>" --name <簡短名稱> --quality low
```

沒有 uv 時先 `pip install openai`（macOS/Linux 加 `--break-system-packages`），改用 `python` 直接執行。
各 agent 的安裝位置（名稱都是 `draw`）：`~/.claude/skills/draw/`、`~/.agents/skills/draw/`、`~/.config/opencode/skills/draw/`、`~/.gemini/config/skills/draw/`。

**參數**：`prompt`（必填）、`--size`（`1024x1024` 預設 / `1536x1024` 橫 / `1024x1536` 直）、
`--quality`（`low` 預設 / `medium` / `high` / `auto`）、`--n`（1–8）、`--name`（檔名前綴）、
`--outdir`（輸出目錄）、`--edit <圖片路徑>`（改圖）、`--mask <遮罩路徑>`（搭配 `--edit`）。
輸出 `<name>_<YYYYMMDD_HHMMSS>.png`，預設在當前專案的 `output/`。Key 讀取順序：shell 環境變數 → 當前目錄 `.env` → `~/.openai.env`。

## 路線 D 流程（Gemini API）

**先讀 `references/gemini-api.md` 再動手**。不論附屬檔讀到哪裡，以下三點一律遵守：

1. 預設 `gemini-nano-banana-3`、`--size 1K`、`--n 1`；張數或尺寸往上加時先說明估計金額並取得同意。
2. 金鑰由使用者自己寫進 `~/.gemini.env`，**不得請使用者把金鑰貼進對話**。
3. **親自開圖檢查**後才回報。

## 路線 A 流程（Antigravity CLI 代為生圖）

**先讀 `references/antigravity-cli.md` 再動手**。不論附屬檔讀到哪裡，以下三點一律遵守：

1. `agy usage` 列不出額度或 Gemini 額度用完時，回報現況並改問是否走路線 C（下一順位）。
2. 只叫 `agy` 生圖並回報路徑，**由你自己把圖複製到 `output/`**；**不加** `--dangerously-skip-permissions`。
3. **親自開圖檢查**後才回報，不要只信 `agy` 的文字回報。

## 路線 C 流程（Codex CLI 代為生圖）

**先讀 `references/codex-cli.md` 再動手**，照它找 `codex.exe` 並執行。不論附屬檔讀到哪裡，以下三點一律遵守：

1. 未顯示 `Logged in using ChatGPT`、或 `image_generation` 不是 `true` 時，回報現況：四條路線都不可用，請使用者設定 API Key 或改用其他工具。
2. 只用 `--sandbox workspace-write`，**不加** `--dangerously-bypass-approvals-and-sandbox`；
   只找到要核准的 `canva_generate_image` 時**不要改用 Canva、不要加核准繞過**，回報現況、停止。
3. **親自開圖檢查**後才回報，不要只信 Codex 的文字回報。

## 做封面

要把底圖或影片做成 YouTube／Reels／貼文封面時，**先讀 `references/cover.md` 再動手**，用同目錄的 `cover.py`（需要 Pillow，影片另需 ffmpeg）。
需要新底圖就照上面的路線生；字預設後製疊字（`--text`），改用生圖畫字（`--no-text`）時必過錯字檢查關卡。

## 品質等級

**預設永遠 `low`**，不確定就 `low`，**不要自作主張升級**（封面要生圖畫字時至少 `medium`）：

- **low** — 99% 情境。簡報、教學插圖、封面、demo 都夠。
- **medium** — low 細節明顯不足時才用。
- **high** — 實體印刷、跨語言文字要零錯才用。
- **auto** — 不要用，費用不可預測。

## 代理工具隔離規則

- 本 Skill **只能執行自己目錄下的 `draw.py`、`gemini.py` 與 `cover.py`**。
- **不得**搜尋、載入、複製、修改或改用其他 agent 的生圖 Skill（不要因為在別的目錄找到同名的 `draw/` 就改用那一份，
  尤其是舊 repo 留下的 `claude-draw`／`codex-draw`／`opencode-draw`／`antigravity-draw`，以及已併入本技能的舊 `cover`）。
- 同目錄缺少 `draw.py`、`gemini.py` 或 `cover.py` 時，**立即停止並回報安裝不完整**，用 `scripts/install.ps1` 從本 repo 重新安裝。**不得刪除或簡化本 Skill。**

## 安全規則

- **不印出、不回報 API Key**；不可用 `type`／`cat`／`Get-Content` 顯示 `.openai.env`、`.gemini.env` 全文。
- 不把 Key 寫進腳本、Skill、Markdown、`AGENTS.md`／`CLAUDE.md`、對外筆記或 Git。
- 專案 `.gitignore` 必須忽略 `.openai.env`、`.gemini.env`。
- **不在終端輸出完整 prompt。**
- API 失敗時只回報狀態碼、原因與 request ID，**不傾印完整回應**。
- 不把暫存圖片全部 commit；刪除暫存檔前先詢問使用者。

## 錯誤處理（路線 B；路線 D 見 `references/gemini-api.md`）

`403 Organization must be verified` → 到 platform.openai.com/settings/organization/general 做 Individual 驗證；
`401 Invalid API key` → 檢查環境變數與 `~/.openai.env`；`429 Rate limit` → 額度用完，到 Billing 儲值。

## 驗收與回報

確認圖片存在、可開啟、尺寸與格式符合需求。**中文文字需人工檢查**，重要文字建議後製。

回報：使用路線（B／D／A／C；A 另報 `agy` 版本，C 另報 `codex.exe` 路徑與版本）、API Key 已設定／未設定（不顯示內容）、腳本是否存在、
模型、品質（D 為 `1K`／`2K`／`4K`）、尺寸、測試結果、**完整輸出檔案路徑**。
