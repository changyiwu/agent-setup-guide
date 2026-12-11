# 路線 D：Google Gemini API（Nano Banana）+ `gemini.py`

> `SKILL.md`〈先選路線〉決定走路線 D 後才讀本檔：路線 C、B 都不可用且已設定 `GEMINI_API_KEY`，
> 或使用者點名要用 Gemini／Nano Banana。每張圖都會從使用者的 Google AI Studio 帳單扣錢。

## 前置檢查

1. 確認**本 Skill 同目錄**的 `gemini.py` 存在。
2. 確認 `uv --version` 可用（或 `python --version` ≥ 3.10）。
3. 確認 `GEMINI_API_KEY` 環境變數存在，或使用者家目錄的 `.gemini.env` 含該變數。
   **只回報「已設定／未設定」**，不可輸出金鑰內容：

   ```powershell
   if ($env:GEMINI_API_KEY -or (Select-String -Path "$HOME/.gemini.env" -Pattern '^\s*GEMINI_API_KEY\s*=\s*\S' -Quiet -ErrorAction SilentlyContinue)) { 'GEMINI_API_KEY 已設定' } else { '未設定' }
   ```

   未設定時**請使用者自己**建立 `~/.gemini.env`（內容一行 `GEMINI_API_KEY=<金鑰>`，金鑰在 aistudio.google.com/api-keys 取得），
   **不得請使用者把金鑰貼進對話**，也不要代寫這個檔案。

## 執行

```powershell
uv run --with google-genai python "<本 Skill 目錄>/gemini.py" "<完整提示詞>" --name <簡短名稱>
```

沒有 uv 時先 `pip install google-genai`（macOS/Linux 加 `--break-system-packages`），改用 `python` 直接執行。
一張約 10–30 秒；逾時給 3 分鐘。

## 參數

| 參數 | 預設 | 說明 |
|---|---|---|
| `prompt` | （必填） | 提示詞 |
| `--model` | `gemini-nano-banana-3` | 也可用 `gemini-nano-banana-2.1`、`gemini-3.1-flash-image`（Nano Banana 2）、`gemini-3-pro-image`（Nano Banana Pro）；**使用者點名才換** |
| `--aspect` | `1:1` | `16:9` 橫、`9:16` 直、`4:3`、`3:4` 等 |
| `--size` | `1K` | `2K`、`4K`；大寫 K。**預設永遠 `1K`，不要自作主張升級** |
| `--n` | `1` | 1–8，每張各送一次請求、各自計費 |
| `--edit` | — | 來源圖片（png／jpg／webp），可重複指定多張，用來改圖或合成 |
| `--name`／`--outdir` | `image`／專案 `output/` | 輸出 `<name>_<YYYYMMDD_HHMMSS>.jpg`（v1 API 只回 JPEG，不能指定 PNG） |

Key 讀取順序：shell 環境變數 → 當前目錄 `.env` → `~/.gemini.env`。只讀 `GEMINI_API_KEY`，不讀 `GOOGLE_API_KEY`。

## 費用（付費層級，2026-12 官方價目）

| 模型 | 1K | 2K | 4K |
|---|---|---|---|
| `gemini-nano-banana-3`／`-2.1` | 約 $0.034 | 約 $0.050 | 約 $0.113 |
| `gemini-3.1-flash-image` | 約 $0.067 | 約 $0.101 | 約 $0.151 |
| `gemini-3-pro-image` | 約 $0.134 | 約 $0.134 | 約 $0.24 |

`--n` 大於 1、或尺寸高於 `1K` 時，先跟使用者說明張數與估計金額再執行。

## 錯誤處理

`gemini.py` 失敗時只印狀態碼、status 與訊息，照下表回報：

| 回應 | 意思與處理 |
|---|---|
| `400 INVALID_ARGUMENT：API key not valid` | 金鑰錯或沒寫對，請使用者檢查 `~/.gemini.env` |
| `402` | 預付餘額用完，請使用者到 aistudio.google.com/billing 按 Buy credits |
| `403 PERMISSION_DENIED` | 可能是專案還沒開帳單或地區不支援，請使用者到 AI Studio 的 Projects 頁面確認 Billing Tier |
| `404 NOT_FOUND` | 模型名稱打錯或已下架，改回預設 `gemini-nano-banana-3` |
| `429 RESOURCE_EXHAUSTED` | 超過速率或花費上限，稍後再試，或到 aistudio.google.com/spend 看上限 |
| 「沒有回傳圖片」 | 多半是安全過濾擋下，換個描述再試，不要反覆重送同一句 |

## 注意

- 所有輸出都帶 Google 的 SynthID 隱形浮水印。
- 中文字同樣可能寫錯，重要文字照 `SKILL.md` 建議後製。
- 2026-12-11 實測：預設參數（`gemini-nano-banana-3`、1:1、1K）生一張水彩插畫，輸出 1024×1024 JPEG，畫面與提示詞相符；改圖（`--edit`）尚未實測。
- v1 API 的 `response_format.mime_type` 只收 `image/jpeg`，指定 `image/png` 會回 400（要 v1beta 才有），所以 `gemini.py` 不指定格式。
