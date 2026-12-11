# 路線 A：呼叫 Antigravity CLI（`agy`）代為生圖

> `SKILL.md`〈先選路線〉決定走路線 A 後才讀本檔：路線 B、D 都不可用，且這台電腦裝了 Antigravity CLI 並已登入。
> 扣的是 Antigravity 帳號的 Gemini 模型額度，不需要 API Key。四個 agent 都一樣（包含 Antigravity 桌面 App 本身）。

1. **找 `agy`**：`Get-Command agy`（Windows 預設 `%LOCALAPPDATA%/agy/bin/agy.exe`；macOS／Linux：`which agy`）。
   找不到就回報「沒有 Antigravity CLI」，改問是否走路線 C。
2. **確認可用**：`agy --version` 有版本號；`agy usage` 列得出額度，且 `Gemini Models` 那兩行的剩餘百分比不是 0%。
   列不出額度（未登入）或額度用完就回報現況，改問是否走路線 C。登入由使用者自己做，不代跑。
3. **生圖**：在專案的 `output/` 裡執行，提示詞結尾固定要求「不複製、不跑 shell、只回報路徑」：

   ```powershell
   $out = agy -p "用內建生圖工具生成一張圖：<完整提示詞>。不要複製或轉檔，不要執行任何 shell 指令，生成後只回報圖片檔的絕對路徑一行。" --print-timeout 300s 2>&1
   $src = ($out | Select-String '[A-Za-z]:\\\S+\.(png|jpe?g|webp)' -AllMatches).Matches | Select-Object -Last 1 -ExpandProperty Value
   Copy-Item $src "output/<簡短名稱>_$(Get-Date -Format yyyyMMdd_HHmmss)$([IO.Path]::GetExtension($src))"
   ```

   macOS／Linux 的路徑不是磁碟代號開頭，改抓輸出最後一個以 `/` 開頭、以圖片副檔名結尾的字串。
4. **由呼叫端自己複製**。`agy -p` 在 print 模式下要執行沒有沙箱的 shell 指令時會被權限檢查擋下，
   叫它自己複製或轉檔會失敗（實測錯誤 `permission check failed for unsandboxed`）。
   **不要加 `--dangerously-skip-permissions`** 繞過，也不要叫它轉成 PNG。
5. **親自開圖檢查**後才回報，不要只信 `agy` 的文字回報。

## 實測紀錄

2026-12-12，Windows、agy 1.5.22：主代理（Gemini 4 Neon High）把工作交給 `image-generator` 子代理，
一張約 42–44 秒、1024×1024 的 **JPEG**，畫面符合提示詞。原圖存在
`~/.gemini/antigravity-cli/brain/<對話識別碼>/`，不會自動清掉。尺寸比例、張數參數未實測。

指令逾時至少給 5 分鐘（`--print-timeout 300s`，外層工具的逾時也要跟著放寬）。
