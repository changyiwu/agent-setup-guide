# 路線 C：呼叫 Codex CLI 代為生圖

> `SKILL.md`〈先選路線〉決定走路線 C 後才讀本檔。路線 C 是最後順位，路線 B、D、A 都不可用時才走（四個 agent 都一樣，包含 Codex 本身），
> 條件是這台電腦裝了 Codex、以 ChatGPT 帳號登入：扣的是 ChatGPT 訂閱額度，不需要 API Key。

1. **找 `codex.exe`**（依序，找到即停；版本資料夾會隨更新改名，不可寫死）：
   - Windows Codex App 實際使用的：`~/.codex/config.toml` 裡的 `CODEX_CLI_PATH`（`%LOCALAPPDATA%\OpenAI\Codex\bin\<雜湊>\codex.exe`）
   - Windows Codex App 安裝目錄：`Join-Path (Get-AppxPackage OpenAI.Codex).InstallLocation 'app/resources/codex.exe'`
   - App 附帶的舊副本：`~/.codex/.sandbox-bin/codex.exe`（版本可能落後）
   - 獨立安裝的 CLI：`Get-Command codex`（macOS／Linux：`which codex`）
2. **確認可用**：`& $cx login status` 要顯示 `Logged in using ChatGPT`；
   `& $cx features list` 裡 `image_generation` 要是 `true`。任一不符就回報現況：四條路線都不可用。
3. **執行**（在輸出資料夾跑，預設是專案的 `output/`，要求它把圖複製進來並回報路徑）：

   ```powershell
   & $cx exec --skip-git-repo-check --cd "<輸出資料夾>" --sandbox workspace-write "用內建生圖工具生成一張圖：<完整提示詞>。生成後把圖片複製到目前工作資料夾，檔名 <名稱>.png，最後只回報檔案的絕對路徑。"
   ```

   一張約 1 分鐘，逾時至少給 5 分鐘；原圖同時留在 `~/.codex/generated_images/<工作識別碼>/`。
   不要加 `--dangerously-bypass-approvals-and-sandbox`，`workspace-write` 已足夠複製檔案。
   回報「沒有可用的內建生圖工具」或只找到要核准的 `canva_generate_image` 時，就是這台的 `exec` 沒有內建生圖
   （2026-10-27 Codex 0.164.0-alpha、App 26.1021 實測如此）：**不要改用 Canva、不要加核准繞過**，回報現況、停止。
4. **親自開圖檢查**後才回報，不要只信 Codex 的文字回報。

回報時另附 `codex.exe` 的實際路徑與版本（`& $cx --version`）。
