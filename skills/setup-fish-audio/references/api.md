# Fish Audio REST API 操作說明

本檔隨 `setup-fish-audio` 安裝，由 `SKILL.md` 路線 A 指向。內容依官方文件整理（2026-12-29 查），標「未實測」的部分以實際回應為準。

## 端點

| 指令 | 端點 | 費用 |
|---|---|---|
| `check` | `GET /apikey/self`、`GET /wallet/self/api-credit` | 免費 |
| `voices` | `GET /model`（公開聲音不帶 Key 也能查） | 免費 |
| `tts` | `POST /v1/tts/stream/with-timestamp` | 依模型 |
| `stt` | `POST /v1/asr` | 收費 |

驗證標頭是 `Authorization: Bearer <Key>`；模型寫在 `model` **標頭**，不在 JSON 裡。寫錯模型名不會報錯，配音會改用 `s3-pro`、轉錄會改用 `transcribe-1` 計費，所以腳本遇到價格表沒有的名稱會標成價格未知，沒加 `--confirm-cost` 就不送出。

## 模型與價格（美元）

這是 2026-12-29 的內容，每次使用先照 `SKILL.md` 步驟 7 查官方有沒有更新。

| 用途 | 模型 | 價格 |
|---|---|---|
| 配音 | `s3-pro-free`（腳本預設） | 0，有合理使用上限；不能改語速 |
| 配音 | `s3-pro`（官方推薦） | 15／百萬 UTF-8 位元組 |
| 配音 | `s2.1-pro`、`s2-pro`（舊款） | 15／百萬位元組 |
| 配音 | `drama-3`（用方括號指示演出、多人對話） | 50／百萬位元組 |
| 轉錄 | `transcribe-2-pro`（腳本預設、官方推薦） | 每小時 0.06，2027-01-01 起 0.16 |
| 轉錄 | `transcribe-1-pro` | 每小時 0.36 |

- 一個中文字與全形標點算 3 個位元組，`[laugh]` 這類標籤也算。1,000 個中文字用 `s3-pro` 約 0.045 美元。
- `s1` 與 `transcribe-1` 在 2026-12-31 停用，腳本不提供。
- 轉錄按整段音檔長度計費，靜音也算；回錯誤的請求不收費。

## 配音

```powershell
python "<技能目錄>/scripts/fish_audio_api.py" tts --text-file "稿.txt" --voice-id "<reference_id>" --language zh-TW --name demo
```

- 不給 `--voice-id` 會用預設聲音。`--format` 可選 `mp3`、`wav`、`opus`；`--speed 0.5`～`2.0` 只有付費模型能用。
- `--language` 只影響數字、日期的念法與時間碼對齊，不會改口音；口音由聲音決定。
- `.alignment.json` 的 `segments[]` 有 `text`、`start`、`end`（秒），已換算成整段音檔的時間。中文是**逐字**、英文是逐詞，保留繁體、不含標點（2026-12-29 用 `s3-pro-free` 預設聲音實測一句 3.4 秒短句）；含數字的文稿未實測。

## 轉錄

```powershell
python "<技能目錄>/scripts/fish_audio_api.py" stt --file "錄音.mp3" --language zh --keyterm "專有名詞" --confirm-cost
```

- `segments[]` 是時間碼（中文為一字或數字一組，沒有標點），`speaker_turns[]` 是分講者的段落，`text` 會夾 `<|speaker:0|>` 與 `[laughter]` 這類標記，做字幕前要去掉。
- 中文輸出是繁體或簡體未實測，拿到結果先檢查。

## 錯誤排查

| 狀態碼 | 原因 | 處理 |
|---|---|---|
| `400` | `reference_id` 不存在，或免費模型帶了 `--speed` | 用 `voices` 重查；拿掉 `--speed` |
| `401` | Key 錯誤、過期或已撤銷 | 請使用者核對金鑰檔或重建 Key |
| `402` | API credit 不足，或 Key 達到花費上限 | 用 `check` 看餘額；測試改用 `s3-pro-free` |
| `403` | Key 缺少該操作的權限 | 對照 `check` 的 `effective_scopes` 補權限 |
| `429` | 同時請求數或速率超過限制 | 等一下再送，不要並行重試 |
