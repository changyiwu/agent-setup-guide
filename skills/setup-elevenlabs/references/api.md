# ElevenLabs REST API 連線與逐字時間碼

本檔隨 `setup-elevenlabs` 安裝，由 `SKILL.md` 路線 B 指向。**需要逐字元時間碼時優先使用 REST API。** 新配音用 `tts` 同時取得音檔與原生時間碼，已有音檔和定稿用 `align`，只有音檔用 `stt --granularity character`。日常配音或 Flow 可走路線 A（官方 MCP）。

標 ⚠️ 的步驟每次扣點前都要**當下**取得同意。

## 金鑰設定與安全檢查

`scripts/elevenlabs_api.py` 依序讀取 **`ELEVENLABS_API_KEY`**（先讀先贏）：

1. 目前 shell 環境變數 `ELEVENLABS_API_KEY`
2. 目前工作目錄的 `.env`
3. 使用者家目錄 `~/.elevenlabs.env`（Windows：`C:\Users\<你>\.elevenlabs.env`）

### 🖐️ 由使用者自行建立與存放

請使用者到 ElevenLabs 後台 → **Developers / API Keys** 建立一組 Key（若啟用權限限制 / Scoped Key，依需求勾選對應 scope：**唯讀驗收**需 `user_read` 與 `voices_read`，**配音／轉錄／對齊**另需 `text_to_speech`、`speech_to_text`、`forced_alignment`），再自行建立 `~/.elevenlabs.env`：

```text
ELEVENLABS_API_KEY=你的金鑰
```

- **Windows 建議加隱藏屬性**：`attrib +h "$HOME\.elevenlabs.env"`
- **macOS / Linux 建議鎖權限**：`chmod 600 ~/.elevenlabs.env`
- **獨立資料駐留工作區**：另外在 `~/.elevenlabs.env` 加一行 `ELEVENLABS_BASE_URL=https://api.sg.residency.elevenlabs.io`（歐盟用 `https://api.eu.residency.elevenlabs.io`、印度用 `https://api.in.residency.elevenlabs.io`），或於指令加 `--base-url`。

> 🔒 agent **不得**要求把 Key 貼進對話、**不得**使用 `type`／`cat`／`Get-Content` 印出 `.elevenlabs.env`，檢查是否存在一律只用 `check --no-network`。

## 唯讀驗收（不扣點）

確認 `ELEVENLABS_API_KEY` 已設定（僅離線檢查，不送請求）：

```powershell
python "<技能目錄>/scripts/elevenlabs_api.py" check --no-network
```

向 ElevenLabs 驗證金鑰並查訂閱額度（打 `GET /v1/user/subscription`，不扣點）：

```powershell
python "<技能目錄>/scripts/elevenlabs_api.py" check
```

列出可用聲音與 `voice_id`（打 `GET /v2/voices`，不扣點）：

```powershell
python "<技能目錄>/scripts/elevenlabs_api.py" voices --search "chinese" --page-size 20
```

若本機有裝 `uv` 但無系統 Python 3.10+，也可改以 `uv run python "<技能目錄>/scripts/elevenlabs_api.py" ...` 執行；本腳本只用 Python 標準函式庫，不需額外安裝套件。

## 時間碼操作（⚠️ 執行前須取得本次同意）

### 1. 配音同時取得逐字元時間碼（TTS `/with-timestamps`）

打 `POST /v1/text-to-speech/{voice_id}/with-timestamps`，同時存下音檔與 `.alignment.json`（含 `alignment` 與 `normalized_alignment` 的 `characters`、`character_start_times_seconds`、`character_end_times_seconds`；中文每個漢字對應一個字元）：

```powershell
python "<技能目錄>/scripts/elevenlabs_api.py" tts --voice-id "<voice_id>" --text "你好，這是測試旁白。" --model eleven_v4 --name demo
```

- 預設模型 `eleven_v4`（可改 `eleven_v4_turbo`、`eleven_v3`、`eleven_multilingual_v2`、`eleven_flash_v2_5`；`eleven_turbo_v2_5` 已棄用，官方以 `eleven_flash_v2_5` 取代。[模型清單](https://elevenlabs.io/docs/overview/models)，2026-12-29 查）。若使用 `eleven_v4`／`eleven_v4_turbo`／`eleven_v3` 的 `[laughing]` 等 audio tags，後製字幕時注意過濾對齊陣列中的標籤字元。
- 可用 `--text-file <文字檔.txt>` 傳入 UTF-8 長稿（Windows PowerShell 下比直接 `--text` 更能避免中文編碼失真）、用 `--language zh` 指定語言碼、用 `--output-format mp3_44100_128` 指定音質。
- 預設輸出至 `./output/elevenlabs/<name>_<時間戳>.mp3` 與 `.alignment.json`。
- **繁中實測發現（`eleven_v4`，`Chen - Warm & Clear`）**：每個漢字都有獨立起迄秒數；但遇「空白＋阿拉伯數字」（如 ` 3 `）時數字本體時長會變 `0`、發音區間吸附進前一個空白，且 `normalized_alignment` 未將 `3` 展開成「三」，句尾標點亦可能略超出音檔結尾。若要做逐字高亮字幕，含數字文稿建議先寫成中文數字或改跑 `align` 校正。
- **數學變數送小寫（`eleven_v4`，`Chen - Warm & Clear`）**：數字後面緊接大寫 `X`（「五 X」「負五 X」）會被當成乘號念成「叉」，送小寫 `x`（「五 x」）就念成字母。文稿裡的代數變數一律送小寫，字幕照常寫；換聲音或模型時先試聽一句含「數字＋變數」的句子（media-video-specs〈解一元一次不等式〉，2026-12-14）。

### 2. 語音轉錄並切到逐字元時間碼（STT `scribe_v3`）

打 `POST /v1/speech-to-text`，腳本預設將 `timestamps_granularity` 設為 `character`（可改 `word` 或 `none`），取得 `words[]` 與每個詞底下的 `characters[]`（`text`、`start`、`end`）：

```powershell
python "<技能目錄>/scripts/elevenlabs_api.py" stt --file "<音訊路徑>" --model scribe_v3 --granularity character --language zh
```

- 需要區分多講者時加 `--diarize`；輸出存至 `./output/elevenlabs/<檔名>_<時間戳>.stt.json`。
- **繁中實測發現（`scribe_v3`）**：會跳過開頭靜音並準確切出數字（如 `3`）的時間碼；但即使帶 `--language zh`，輸出仍會自動轉成**簡體中文**（`language_code: "zho"`）且省略句中逗號。

### 3. 既有音訊與逐字稿強制對齊（Forced Alignment）

已有音檔與確定文稿時，打 `POST /v1/forced-alignment`，取得逐字元 `characters[]`、逐詞 `words[]`（含各詞 `loss`）與整段 `loss`：

```powershell
python "<技能目錄>/scripts/elevenlabs_api.py" align --file "<音訊路徑>" --text-file "<逐字稿.txt>"
```

- 輸出存至 `./output/elevenlabs/<檔名>_<時間戳>.align.json`。輸入需為純文字逐字稿（勿夾雜講者標籤），Windows 下建議用 `--text-file`（UTF-8）。
- **繁中實測發現**：在三條路線中最乾淨——完整保留繁體中文與原標點，準確切出數字發音時間並能把字音與逗號停頓切開。惟對齊仍照文稿硬對，**不能替代人耳試聽或 ASR 來抓唸錯／漏字**。

### 4. 音樂歌詞詞級時間碼（Music API）

若需音樂歌詞對齊，MCP 的 `eleven_music_v2_5` 尚未暴露時間碼開關；直接呼叫 `POST /v1/music/detailed` 並帶 `"with_timestamps": true`，從同一次回應保存音檔與詞級 `words_timestamps`。

## 常見錯誤排查

| 狀態碼 | 常見原因 | 處理方式 |
|---|---|---|
| `401` | Key 錯誤／過期、工作區屬於獨立資料駐留區域卻打到全球端點，或 Scoped Key 缺少對應權限（實測回 `missing_permissions`，如缺 `user_read`、`voices_read`） | 請使用者核對 `~/.elevenlabs.env`、`ELEVENLABS_BASE_URL`，或於後台補勾所需權限後儲存 |
| `403` | 訂閱方案不支援該 `output_format`／功能，或資源權限遭拒 | 降低 `--output-format` 規格（如 `mp3_44100_128`）或核對工作區方案 |
| `422` | 模型與參數不相容或 `voice_id` 無效 | 先跑 `voices` 取得正確 `voice_id`，或更換 `--model` |
| `429` | 額度用罄或呼叫頻率超過方案併發限制 | 用 `check` 確認剩餘字元額度並放慢請求節奏 |
