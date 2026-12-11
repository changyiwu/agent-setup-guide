---
name: comfyui
description: 用官方 comfy-cli 操作本機 ComfyUI：套用範本或使用者自己的工作流程、改提示詞與參數、送出並取回生成的圖片（音樂、影片同一套流程）。使用者提到 ComfyUI，或說「連接 ComfyUI」「用 ComfyUI 生圖」「跑 ComfyUI 工作流程」時載入。
---

# 連接 ComfyUI

完整教學見 `guides/07-連接-ComfyUI.md`。以下是通用執行流程；**特定模型的版本選擇、欄位地址、提示詞要點與實測數據**
放在本技能資料夾的 `models/`，用到該模型時先讀（見〈模型筆記〉）。

## 觀念

- **走官方 `comfy-cli`，不走 MCP。** 四個 agent 都在 shell 跑同一套指令，不必各自設定 MCP；
  官方的本機 MCP（`comfy-mcp`）本身也依賴它。指令一律加 `--json`，看回傳的 `ok` 與 `error.hint`。
- 使用者**沒提到 ComfyUI** 的一般生圖需求，交給 `draw`，不要搶用本技能。
- comfy-cli 自帶一套官方技能，**不安裝**。遇到本檔沒寫的情境，用 `comfy skills show comfy`
  （只印出、不寫入任何檔案）臨時查閱。

## 步驟

1. **檢查環境**：`uv --version`；確認 `http://127.0.0.1:8188/system_stats` 有回應。連不上 → 問使用者選哪一種：
   - 🖐️ 使用者自己開啟 ComfyUI Desktop（新版實測用 8188 埠；用其他埠時設 `COMFY_LOCAL_URL=http://127.0.0.1:<埠>`）。
   - **不開 Desktop 視窗，由 agent 在背景以 API 模式啟動**：**先讀 `references/background-launch.md`**，照它找路徑與啟動。
     不論讀到哪裡都遵守：Desktop 開著時不要啟動、只綁 `127.0.0.1`、記下 PID（停止方式也在同檔）。
2. **安裝 comfy-cli**（先詢問）：`uv tool install comfy-cli`，再 `comfy --version`。
   不想安裝時，把後面的 `comfy` 一律換成 `uvx --from comfy-cli comfy`（兩種方式都實測過，1.20.0）。
   **不要**執行 `comfy install`／`launch`／`update`／`stop`——Desktop 自己管理安裝與更新。
3. **關閉使用統計**：`comfy tracking disable`（隱私優先，使用者想開再開）。
4. **連線驗收**：`comfy --json system-stats`，回報 ComfyUI 版本、GPU 與 VRAM（`devices[0].vram_total`，步驟 5 選版本用）。
   `comfy which` 對 Desktop 會指到不存在的 `Documents\comfy\ComfyUI`，**這是正常的，忽略它**。
   **Windows on ARM（RTX Spark 等）多驗一項**：`devices[0].type` 必須是 `cuda`；是 `cpu` 代表 GPU 沒用上，先讀
   `references/windows-arm.md`，不要直接往下做。手動改裝 GPU 版 PyTorch 是開發者預覽，**說明風險並取得同意才做**。
   **只要求「連接 ComfyUI」時，做到這裡就結束。**
5. **選工作流程**（先問使用者要做什麼）：
   - 官方範本：`comfy --json templates ls --type image`（或 `audio`／`video`）→
     `comfy --json templates check <名稱>` 看 `verdict`、缺哪些模型、`api.dependent` 是否為 true（付費節點）→
     `comfy --json templates fetch <名稱> -o <檔>`。`templates check` 要 ComfyUI 在線（否則回 `server_not_running`），`fetch` 不用。
     名稱以 `api_` 開頭的範本是付費雲端節點。
   - **依步驟 4 的 VRAM 選版本**：該模型有〈模型筆記〉就先讀再選。沒有筆記時，模型檔總大小超過 VRAM 就先找量化版範本或量化檔，
     不要讓它靠系統記憶體硬跑。統一記憶體的機器（RTX Spark）`vram_total` 會高估，改看 `nvidia-smi`，見 `references/windows-arm.md`。
   - 使用者自己的：🖐️ 請使用者在 ComfyUI 把工作流程存成 JSON（UI 或 API 格式都可以）。
     或直接取使用者在 ComfyUI 生過的 PNG：它的 `prompt` 文字區塊就是完整的 API 格式工作流程
     （`json.loads(Image.open(p).info["prompt"])`；ComfyUI 的 `.venv` 裡就有 Pillow）。工作流程檔放專案的 `comfyui/`。
6. **補模型**（`verdict` 為 `missing-models` 時）：⚠️ 列出檔名、資料夾、大小、來源，**取得同意才下載**。
   同意後讀 `references/model-download.md`，照它查大小、找位置、以 `.part` 下載並比對 SHA256（不要用 `comfy model download`）。
7. **改參數**：`comfy --json workflow slots <檔>` 列出可調欄位，**地址照抄**（例如 `57.text`、
   `57.seed`，是節點 id 不是標題）→ `comfy --json workflow set-slot <檔> "57.text=..." "57.seed=42"`。
   `comfy run --set` **不能搭配 `--workflow`**，只適用 comfy-cli 內建的預設流程。
   **長提示詞（尤其中文）、`slots` 沒列出的欄位、批次產生多個工作檔**：改用腳本直接改 API 格式 JSON（指令列會被引號與 cp950 弄壞），見 `references/scripted-runs.md`。
8. **送出前預檢**：`comfy --json run --workflow <檔> --print-prompt`（不會送出），把回傳的
   `data.prompt` 存成 `<檔>.api.json`，再 `comfy --json workflow validate --workflow <檔>.api.json`
   （只吃 API 格式，而且一定要帶 `--workflow`）。`valid` 不是 true 就停下回報。
   **不可盲目套用 `suggestions`**：缺 VAE 時它會建議換成 `pixel_space`，那不是修正，是換成別的東西。
   Windows 上 `--json` 輸出是 cp950（路徑含中文時），解析要用 cp950 解碼。**`--print-prompt` 輸出空字串、exit 0**，或要加範本沒有的節點時，
   照 `references/scripted-runs.md` 改寫 API 格式 JSON、`validate` 通過後直接 `POST /prompt`。
9. **送出與取回**：

   ```
   comfy --json run --workflow <檔> --no-watch     # 立刻回傳 data.prompt_id
   comfy --json jobs watch <prompt_id>              # 完成才 exit 0，失敗 exit 1
   comfy --json download <prompt_id> -o output      # 與 draw 一致，放專案的 output/
   ```

   `jobs watch` 逾時或 agent 的指令時限到了，**工作仍在 ComfyUI 上跑**：重跑 `jobs watch` 接回，
   **不要重新送出**。影片與音樂單次常超過 2 分鐘，送出後放背景輪詢。各模型參考速度見〈模型筆記〉。
   **一次排很多個工作、或使用者要比較速度時**，讀 `references/scripted-runs.md`（看佇列批次取回、讀 log 與 `/history` 計時）。
10. **呈現結果**：圖片直接開給使用者看，並回報完整路徑。影片、音樂在輸出資料夾的子資料夾（依 `filename_prefix`，例如 `video\`、`audio\`）。
    影片用 ComfyUI `.venv` 的 python 以 PyAV 抽幀：`c = av.open(p)`、`[f.to_image() for f in c.decode(video=0)]`，
    取首、1/3、2/3、末幀用 Pillow 拼成一張再看。**agent 聽不到聲音**（影片音軌與音樂），請使用者自己聽。
11. **產出物內嵌完整工作流程**：PNG、MP4、**mp3** 都帶提示詞全文、模型檔名與 seed，音樂連**歌詞全文**都在。
    好處是拖回 ComfyUI 就能還原（步驟 5 靠的就是它），**但對外發布等於連提示詞一起送出**。使用者說要發布（社群、給別人）時
    **主動提醒一次**，同意後才照 `references/publish-cleanup.md` 清，且**另存新檔、不要覆蓋原檔**。

## 模型筆記

| 檔案 | 範本 | 內容 |
|---|---|---|
| `models/z-image-turbo.md` | `image_z_image_turbo`、`image_z_image_turbo_int8` | 依 VRAM 選範本、欄位地址、參考速度、提示詞要點 |
| `models/minimax-h3.md` | `video_minimax_h3_i2v`、`_r2v` 等 | 依顯卡選主模型與步數（含 NVFP4 下載資訊）、清快取、欄位地址、加速 LoRA 開關、台詞提示詞格式、實測數據、Ref2VA（多參考圖、參考聲音）、多段影片的一致性與剪接、FL2VA 首尾幀 |
| `models/qwen-image-edit.md` | `image_qwen_image_edit_2511_int8` | 照指令改圖：真人照換裝成定妝照、畫格去人做場景版（給 H3 當參考圖）、欄位、速度 |
| `models/minimax-music3.md` | `audio_minimax_music_3` | 檔案、欄位地址、風格描述要點（更高、更有力）、實測數據 |
| `models/yue2.md`、`models/ace-step.md` | `audio_yue2_music_cover`、`audio_ace_step_1_5_*` | 保留旋律換曲風（cover）：適用範圍、檔案、欄位、中文被唱成粵語的對策、實測。**要求逐音照譜、照詞唱時先讀**（兩者能否照譜都未確定；YuE2 中文確定被唱成粵語） |

實測出新模型的設定或數據時，新增一份 `models/<模型>.md` 並補進這張表，不要寫進本檔。

## 附屬檔（流程分支，新的分支放 `references/` 並補進此表）

| 檔案（相對於本技能資料夾） | 什麼時候讀 |
|---|---|
| `references/background-launch.md` | 步驟 1 選由 agent 背景啟動；〈復原〉停止背景 ComfyUI |
| `references/model-download.md` | 步驟 6 使用者同意下載缺少的模型後 |
| `references/scripted-runs.md` | 步驟 7 長提示詞或批次改檔、步驟 8 comfy-cli 送不出、步驟 9 大量排隊或比較速度 |
| `references/publish-cleanup.md` | 步驟 11 使用者同意發布前清除內嵌工作流程後 |
| `references/windows-arm.md` | Windows on ARM／RTX Spark：Desktop ARM64 版、統一記憶體的 VRAM 判讀、智慧型應用程式控制 |

## 安全規則

- **預設只跑本機的免費模型。** `--allow-spend`、`--where cloud`、`comfy generate`、`comfy cloud login`
  都會花 Comfy 點數或連到雲端，須取得當次明確同意。遇到 `spend_consent_required` 錯誤，
  **不可**自行加 `--allow-spend` 讓錯誤消失。
- 下載模型、安裝擴充節點（`comfy node install` 會執行第三方程式碼）、改裝 PyTorch（Windows on ARM）前都要先問，並列出名稱、大小、來源。
- **不執行 `comfy skills install`**：它會寫入 `~/.claude/`、`~/.cursor/` 與家目錄的 `AGENTS.md`，
  繞過本 repo 的安裝規則。
- 不主動送出 `comfy feedback`／`comfy agent-review`（官方技能會教 agent 這麼做），除非使用者自己要求。
- 不把 `COMFY_API_KEY` 寫進檔案、指令列或對話。
- 刪除模型、輸出檔、工作流程前再次確認。
- 「安裝 Skill」不等於「授權執行它」：步驟 1、2 與上面各條要逐項確認；改參數、預檢、送出本機免費工作不必再問。

## 復原

`uv tool uninstall comfy-cli` 移除工具；Windows 上的設定與工作狀態檔在 `%LOCALAPPDATA%\comfy-cli\`，
使用者同意後才刪。下載的模型、ComfyUI output 資料夾裡的產出，都由使用者確認後再刪。
agent 在背景啟動的 ComfyUI：照 `references/background-launch.md`〈停止〉以記下的 PID 停止並確認 8188 已無監聽；
**只停自己啟動的那一個**，監聽者的父行程不是記下的 PID 就不要動（可能是 Desktop 的）。

## 回報

ComfyUI 版本與埠、由誰啟動（Desktop／agent 背景啟動，是否已停止）、GPU 與 VRAM、comfy-cli 版本、
使用的範本或工作流程、改了哪些欄位、補下載的模型（檔名、大小、SHA256 是否相符）、prompt_id、耗時、
**輸出檔完整路徑**、是否花費點數（應為否）、使用者仍需自己完成的步驟。
