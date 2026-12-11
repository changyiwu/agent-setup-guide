# 補下載模型

> `SKILL.md` 步驟 6（`templates check` 的 `verdict` 為 `missing-models`）時讀本檔。
> ⚠️ **列出檔名、資料夾、大小、來源，取得使用者同意才下載**，本檔的步驟都在同意之後。

1. **查大小**：對 `templates check` 給的 `url` 發 HEAD 請求讀 `X-Linked-Size`；Hugging Face 的
   `X-Linked-ETag` 就是 SHA256，下載後拿來比對。
2. **找位置**：`comfy --json system-stats` 的 `argv` 裡 `--extra-model-paths-config` 指向一個 yaml，取其中
   `base_path` 加上資料夾名（Desktop 通常是 `%LOCALAPPDATA%\Comfy-Desktop\ComfyUI-Shared\models`）。
3. **下載**：先存成 `<檔名>.part`，大小與 SHA256 都相符才改名，避免 ComfyUI 讀到下載一半的檔。
   大檔放背景下載；Windows 上 `.part` 途中顯示 0 bytes 不代表卡住，看下載輸出判斷。
   不要用 `comfy model download`：它依賴 comfy-cli 自己的工作區，未驗證在 Desktop 下會寫到哪裡。
4. **確認**：`comfy --json model list-folder <資料夾>` 看得到新檔才算完成。

回報每個檔的檔名、大小、SHA256 是否相符。
