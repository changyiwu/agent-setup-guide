# 背景以 API 模式啟動 ComfyUI（不開 Desktop 視窗）

> `SKILL.md` 步驟 1 使用者選「由 agent 在背景啟動」時讀本檔。適用 Windows 的 ComfyUI Desktop 安裝；
> **Desktop 開著時不要啟動**（會搶同一個埠與同一份模型）。

## 找路徑（依這台讀，不要照抄）

- `%APPDATA%\Comfy Desktop\installations.json`：取 `sourceId` 不是 `cloud` 那筆的 `installPath`、`id`。
- 同資料夾 `settings.json`：`inputDir`、`outputDir`。
- 模型路徑設定檔：同資料夾的 `instance-model-paths\<id>.yaml`。
- Python **一定要用 `ComfyUI\.venv\Scripts\python.exe`**（直接跑 `standalone-env\python.exe` 沒有 torch）。

## 啟動

**Windows（PowerShell）**

```powershell
$p = Start-Process "<installPath>\ComfyUI\.venv\Scripts\python.exe" -WorkingDirectory "<installPath>\ComfyUI" -WindowStyle Hidden -PassThru -ArgumentList "main.py --listen 127.0.0.1 --port 8188 --disable-auto-launch --extra-model-paths-config `"<yaml>`" --output-directory `"<outputDir>`" --input-directory `"<inputDir>`""
```

**macOS / Linux**

```bash
cd "<installPath>/ComfyUI" && nohup .venv/bin/python main.py --listen 127.0.0.1 --port 8188 --disable-auto-launch --extra-model-paths-config "<yaml>" --output-directory "<outputDir>" --input-directory "<inputDir>" >/tmp/comfyui.log 2>&1 & echo $!
```

venv 直譯器在 `.venv/bin/python`；`%APPDATA%` 對應 `~/Library/Application Support/Comfy Desktop/`（**未在 mac 實測**）。

- **必須用 `Start-Process`**（`&` 會佔住指令到逾時、拿不到 PID）；含空白的路徑要用 `` `" `` 包住。
- 輪詢 `http://127.0.0.1:8188/system_stats` 有回應再繼續（實測 6 秒到 71 秒不等，要給足時間）。
- 只綁 `127.0.0.1`；**刻意不帶** Desktop 的 `launchArgs`（`--enable-manager`）。
- 記下 `$p.Id`（macOS／Linux 記下 `echo $!` 的 PID），停止時要用。

## 停止（復原）

- Windows：`Stop-Process -Id $p.Id`，再確認 `Get-NetTCPConnection -LocalPort 8188 -State Listen` 已無結果。
- macOS / Linux：`kill <PID>`，再確認 `lsof -nP -iTCP:8188 -sTCP:LISTEN` 已無結果。

`$p.Id` 是 `.venv` 的啟動器，監聽的是它帶起的子行程，實測停啟動器會一起結束；仍在監聽時，
先確認 `OwningProcess` 的 `ParentProcessId` 是 `$p.Id` 才停，不是就不要動（可能是 Desktop 的）。
