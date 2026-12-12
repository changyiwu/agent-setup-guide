"""
生圖腳本（Google Gemini API／Nano Banana 版，路線 D）

用法：
  python gemini.py "一隻穿西裝的龍蝦，寫實風格"
  python gemini.py "演講海報" --aspect 16:9 --name poster
  python gemini.py "把背景換成海底" --edit ./image.png --name edited
  python gemini.py "讓兩人站在一起" --edit ./a.png --edit ./b.png --name merged

會自動讀取以下來源的 GEMINI_API_KEY（依序）：
  1. 當前 shell 環境變數
  2. 當前工作目錄的 .env
  3. 使用者 home 的 ~/.gemini.env（全域備援）

輸出：
  預設放在「當前工作目錄/output/」，檔名 <name>_<YYYYMMDD_HHMMSS>.jpg
  （v1 API 只回 JPEG；副檔名依回傳的格式決定）
"""

import os
import sys
import base64
import argparse
from pathlib import Path
from datetime import datetime

# Windows 上輸出被導向（CI、管線）時 stdout 會用系統編碼（如 cp1252），中文說明會讓 --help 當掉
for _stream in (sys.stdout, sys.stderr):
    if hasattr(_stream, "reconfigure"):
        _stream.reconfigure(encoding="utf-8", errors="replace")

DEFAULT_MODEL = "gemini-nano-banana-3"
DEFAULT_ASPECT = "1:1"
DEFAULT_SIZE = "1K"
MIME_BY_SUFFIX = {".png": "image/png", ".jpg": "image/jpeg", ".jpeg": "image/jpeg",
                  ".webp": "image/webp"}


def load_env_from_file(path: Path):
    if not path.exists():
        return
    with open(path, encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if line and not line.startswith("#") and "=" in line:
                key, value = line.split("=", 1)
                os.environ.setdefault(key.strip(), value.strip().strip('"').strip("'"))


def load_env():
    load_env_from_file(Path.cwd() / ".env")
    load_env_from_file(Path.home() / ".gemini.env")


def resolve_outdir(user_outdir):
    return Path(user_outdir) if user_outdir else Path.cwd() / "output"


def build_input(prompt, edit_paths):
    if not edit_paths:
        return prompt
    parts = [{"type": "text", "text": prompt}]
    for p in edit_paths:
        if not p.exists():
            print(f"錯誤：找不到來源圖片 {p}", file=sys.stderr)
            sys.exit(1)
        mime = MIME_BY_SUFFIX.get(p.suffix.lower())
        if not mime:
            print(f"錯誤：不支援的圖片格式 {p.suffix}（只收 png／jpg／webp）", file=sys.stderr)
            sys.exit(1)
        parts.append({"type": "image", "mime_type": mime,
                      "data": base64.b64encode(p.read_bytes()).decode("ascii")})
    return parts


EXT_BY_MIME = {"image/jpeg": ".jpg", "image/png": ".png", "image/webp": ".webp"}


def _as_image(obj):
    mime = getattr(obj, "mime_type", None) or "image/jpeg"
    return base64.b64decode(obj.data), EXT_BY_MIME.get(mime, ".jpg")


def extract_images(interaction):
    """回傳 [(位元組, 副檔名)]；先看 output_image，沒有再翻 steps。"""
    img = getattr(interaction, "output_image", None)
    if img is not None and getattr(img, "data", None):
        return [_as_image(img)]
    found = []
    for step in getattr(interaction, "steps", None) or []:
        if getattr(step, "type", None) != "model_output":
            continue
        for block in getattr(step, "content", None) or []:
            if getattr(block, "type", None) == "image" and getattr(block, "data", None):
                found.append(_as_image(block))
    return found


def describe_error(e):
    """只摘狀態碼、status 與訊息，不傾印完整回應。"""
    code = getattr(e, "status_code", None) or getattr(e, "code", None)
    body = getattr(e, "body", None)
    if isinstance(body, list) and body:
        body = body[0]
    err = body.get("error", {}) if isinstance(body, dict) else {}
    status = err.get("status") or getattr(e, "status", "")
    message = err.get("message") or str(getattr(e, "message", e)).splitlines()[0][:200]
    return f"{code} {status}：{message}".strip()


def main():
    load_env()
    parser = argparse.ArgumentParser()
    parser.add_argument("prompt", nargs="+")
    parser.add_argument("--model", default=DEFAULT_MODEL)
    parser.add_argument("--aspect", default=DEFAULT_ASPECT, help="例：1:1、16:9、9:16、4:3、3:4")
    parser.add_argument("--size", default=DEFAULT_SIZE, choices=["1K", "2K", "4K"])
    parser.add_argument("--n", type=int, default=1, help="張數（每張各送一次請求、各自計費）")
    parser.add_argument("--edit", action="append", default=[], help="來源圖片，可重複指定多張")
    parser.add_argument("--name", default="image")
    parser.add_argument("--outdir", default=None)
    args = parser.parse_args()

    if not 1 <= args.n <= 8:
        print("錯誤：--n 要在 1–8 之間", file=sys.stderr)
        sys.exit(1)
    api_key = os.getenv("GEMINI_API_KEY")
    if not api_key:
        print("錯誤：找不到 GEMINI_API_KEY（環境變數、.env 或 ~/.gemini.env）", file=sys.stderr)
        sys.exit(1)

    from google import genai

    prompt = " ".join(args.prompt)
    request_input = build_input(prompt, [Path(p) for p in args.edit])
    outdir = resolve_outdir(args.outdir)
    outdir.mkdir(parents=True, exist_ok=True)
    client = genai.Client(api_key=api_key)

    mode = f"改圖（{len(args.edit)} 張來源）" if args.edit else "生圖"
    print(f"{mode}中（{args.model}, {args.aspect}, {args.size}, n={args.n}） -> {outdir}",
          file=sys.stderr)
    stamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    saved = []
    for i in range(args.n):
        try:
            interaction = client.interactions.create(
                model=args.model,
                input=request_input,
                response_format={"type": "image", "aspect_ratio": args.aspect,
                                 "image_size": args.size},
            )
        except Exception as e:  # SDK 的生圖錯誤類別分散在多個模組，統一摘要
            print(f"錯誤：API 回應 {describe_error(e)}", file=sys.stderr)
            sys.exit(1)
        images = extract_images(interaction)
        if not images:
            print(f"錯誤：第 {i + 1} 次請求沒有回傳圖片（狀態：{getattr(interaction, 'status', '?')}，"
                  f"可能被安全過濾擋下，換個描述再試）", file=sys.stderr)
            sys.exit(1)
        for data, ext in images:
            idx = len(saved) + 1
            suffix = f"_{idx}" if args.n > 1 or len(images) > 1 else ""
            out_path = outdir / f"{args.name}_{stamp}{suffix}{ext}"
            out_path.write_bytes(data)
            saved.append(out_path)
            print(f"  [OK] {out_path}")


if __name__ == "__main__":
    main()
