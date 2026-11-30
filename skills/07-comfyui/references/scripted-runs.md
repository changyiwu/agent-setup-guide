# 腳本改工作流程、直接打 API、批次送出與速度比較

> `SKILL.md` 步驟 7、8、9 遇到以下情況時讀本檔：長提示詞（尤其中文）、要改 `slots` 沒列出的欄位、
> comfy-cli 讀不了範本或要加範本沒有的節點、一次產生或送出很多個工作、使用者要比較速度。只限本機 ComfyUI。

## 用腳本直接改 API 格式 JSON（步驟 7）

長中文放指令列會被引號與 cp950 弄壞，改用腳本改 API 格式 JSON：

- 常改的欄位：`inputs.text`、`inputs.seed`、`EmptySD3LatentImage` 的 `width`／`height`、
  `SaveImage` 的 `filename_prefix`（帶名稱與 seed，步驟 9 才對得回每一張）。
- UTF-8、一個工作存一個檔，中文直接寫字面。
- 子圖裡的節點 id 形如 `105:126`，依 `_meta.title` 找比猜 id 可靠。
- 批次產生多個工作檔時，抽一個檔跑 `SKILL.md` 步驟 8 的預檢。

## comfy-cli 送不出時直接打 API（步驟 8）

`comfy --json run --workflow <檔> --print-prompt` **輸出空字串、exit 0**，代表 comfy-cli 讀不了這個範本
（0.36.0 的 `video_minimax_h3_i2v` 就是）；要加範本沒有的節點時也一樣：

1. 依上一節改寫 API 格式 JSON。
2. `comfy --json workflow validate --workflow <檔>.api.json` 的 `valid` 為 true 才繼續。
3. `POST http://127.0.0.1:<埠>/prompt`，body 是 `{"prompt": <API JSON>}`，記下回傳的 `prompt_id`。
4. 用 `GET /history/<prompt_id>` 追結果；也可以接回 `comfy --json jobs watch <prompt_id>`。

## 一次排很多個工作（步驟 9）

不必逐個 `jobs watch`／`download`：

1. 每個 `comfy --json run --workflow <檔> --no-watch` 都要回 `ok: true`，記下 `prompt_id`。
2. 送完後在背景輪詢 `http://127.0.0.1:<埠>/queue`，`queue_running`、`queue_pending` 都空了才繼續。
3. 直接讀輸出資料夾（`system-stats` 的 `--output-directory`），依 `filename_prefix` 找檔。
4. 佇列清空不代表都成功：輸出檔數要等於送出數，少的用 `comfy --json jobs watch <prompt_id>` 查錯。

## 比較速度（使用者要求時）

- 每步秒數、模型佔用（`… MB Staged`）、原生運算格式（`Native ops`）：看 `GET /internal/logs/raw` 的
  `entries[].m`。緩衝有筆數上限，長工作要邊跑邊存。
- 單一工作耗時：`GET /history/<prompt_id>` 裡 `execution_start` 與 `execution_success` 的 timestamp 相減。
- 提示詞編碼被快取時總耗時會偏短，比較版本看每步秒數。
