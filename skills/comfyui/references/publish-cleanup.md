# 發布前清除內嵌的工作流程

> `SKILL.md` 步驟 11：使用者說要發布（社群、給別人），且**同意清除**後才讀本檔照做。

## 內嵌了什麼

- PNG：`tEXt` 區塊的 `prompt`。
- MP4 與 mp3：容器 metadata 的 `prompt`，用 `ffprobe -v error -show_entries format_tags -of json <檔>` 查看。
- 內容包含提示詞全文、模型檔名與 seed；音樂連**歌詞全文**都在。

## 清除（一律另存新檔，不要覆蓋原檔）

- 影片與 mp3：`ffmpeg -i <輸入> -map_metadata -1 -c copy <輸出>`（不重新編碼）。
- 圖片：用 Pillow 重存一份不帶 `info` 的 PNG，或轉成 JPG。

清完用同一個 `ffprobe` 指令（圖片看 Pillow 的 `Image.open(p).info`）確認 `prompt` 已不存在，再交給使用者。
原檔保留，日後拖回 ComfyUI 仍可還原工作流程。
