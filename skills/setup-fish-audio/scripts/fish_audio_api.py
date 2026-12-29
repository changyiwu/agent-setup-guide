#!/usr/bin/env python3
"""Fish Audio REST API helper (zero external dependencies).

Commands: check, voices (read-only) / tts, stt (generation, with word-level timestamps).
Paid requests are only sent with --confirm-cost; without it the cost estimate is printed.

Key lookup order (first non-empty wins):
  1. Shell environment variable FISH_API_KEY
  2. Current working directory .env
  3. User home directory ~/.fish-audio.env
"""

from __future__ import annotations

import argparse
import base64
from datetime import datetime
import http.client
import json
import os
from pathlib import Path
import sys
import urllib.error
import urllib.parse
import urllib.request
import uuid

BASE_URL = "https://api.fish.audio"
KEY_NAME = "FISH_API_KEY"
HOME_ENV = Path.home() / ".fish-audio.env"
DEFAULT_TTS_MODEL = "s3-pro-free"
DEFAULT_STT_MODEL = "transcribe-2-pro"

# USD per million UTF-8 bytes, checked 2026-12-29:
# https://docs.fish.audio/developer-guide/models-pricing/pricing-and-rate-limits
TTS_PRICES = {
    "s3-pro-free": 0.0,
    "s3-pro": 15.0,
    "s2.1-pro": 15.0,
    "s2-pro": 15.0,
    "drama-3": 50.0,
}
STT_PRICES = {
    "transcribe-2-pro": "USD 0.06 / audio hour through 2026-12-31, USD 0.16 from 2027-01-01",
    "transcribe-1-pro": "USD 0.36 / audio hour",
}


def emit(payload: dict, stream=None) -> None:
    """Emit ASCII-safe JSON to avoid Windows cp950 encoding errors."""
    print(json.dumps(payload, ensure_ascii=True, indent=2), file=stream or sys.stdout)


def read_key_from(path: Path) -> str | None:
    """Return FISH_API_KEY from a dotenv file (tolerates the BOM some editors add)."""
    if not path.is_file():
        return None
    for raw_line in path.read_text(encoding="utf-8-sig").splitlines():
        name, sep, value = raw_line.strip().partition("=")
        if sep and name.strip() == KEY_NAME:
            value = value.strip().strip('"').strip("'")
            if value:
                return value
    return None


def detect_api_key() -> tuple[str | None, str]:
    """Return (key, source_label). The key itself must never be printed."""
    key = os.environ.get(KEY_NAME, "").strip()
    if key:
        return key, "env"
    key = read_key_from(Path.cwd() / ".env")
    if key:
        return key, ".env"
    key = read_key_from(HOME_ENV)
    if key:
        return key, "~/.fish-audio.env"
    return None, "missing"


def require_key() -> str:
    key, _ = detect_api_key()
    if not key:
        raise RuntimeError(f"{KEY_NAME} is not set in env, ./.env, or ~/.fish-audio.env")
    return key


def open_request(method: str, path: str, key: str | None, body: bytes | None = None,
                 headers: dict | None = None, timeout: int = 60):
    """Open an API request; turn failures into short messages without request headers."""
    all_headers = {"User-Agent": "fish-audio-helper/1.0", **(headers or {})}
    if key:
        all_headers["Authorization"] = f"Bearer {key}"
    req = urllib.request.Request(BASE_URL + path, data=body, headers=all_headers, method=method)
    try:
        return urllib.request.urlopen(req, timeout=timeout)
    except urllib.error.HTTPError as exc:
        try:
            parsed = json.loads(exc.read().decode("utf-8", errors="replace"))
            detail = str(parsed.get("message") or parsed.get("reason") or exc.reason)
        except (ValueError, AttributeError):
            detail = str(exc.reason)
        raise RuntimeError(f"HTTP {exc.code}: {detail[:300]}") from None
    except urllib.error.URLError as exc:
        raise RuntimeError(f"Network error: {exc.reason}") from None


def get_json(path: str, key: str | None) -> dict:
    with open_request("GET", path, key, timeout=30) as resp:
        return json.loads(resp.read().decode("utf-8"))


def output_base(outdir: str | None, name: str) -> Path:
    """Return a unique output path without extension, creating its folder."""
    folder = Path(outdir) if outdir else Path.cwd() / "output" / "fish-audio"
    folder.mkdir(parents=True, exist_ok=True)
    stamp = datetime.now().strftime("%Y%m%d_%H%M%S_%f")
    return folder / f"{name}_{stamp}"


def save_json(path: Path, payload: dict) -> None:
    path.write_text(json.dumps(payload, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def cmd_check(args: argparse.Namespace) -> int:
    """Verify the key with GET /apikey/self and read the API credit balance (both free)."""
    key, source = detect_api_key()
    if not key:
        emit({"ok": False, "key_configured": False, "source": source})
        return 1
    if args.no_network:
        emit({"ok": True, "key_configured": True, "source": source, "verified": False})
        return 0
    info = get_json("/apikey/self", key)
    result = {
        "ok": True,
        "key_configured": True,
        "source": source,
        "verified": True,
        "key_type": info.get("key_type"),
        "effective_scopes": info.get("effective_scopes"),
        "expires_at": info.get("expires_at"),
        "spend_limit_usd": info.get("spend_limit_usd"),
        "spend_remaining_usd": info.get("spend_remaining_usd"),
    }
    try:
        wallet = get_json("/wallet/self/api-credit", key)
        result["api_credit_usd"] = wallet.get("credit")
        result["balance_status"] = wallet.get("balance_status")
    except RuntimeError as exc:  # A scoped key without billing:read is still valid.
        result["api_credit_error"] = str(exc)
    emit(result)
    return 0


def cmd_voices(args: argparse.Namespace) -> int:
    """List public voices, or the workspace's own with --mine, via GET /model (free)."""
    key = require_key() if args.mine else detect_api_key()[0]
    params = {"page_size": args.page_size, "sort_by": args.sort}
    if args.search:
        params["title"] = args.search
    if args.language:
        params["language"] = args.language
    if args.mine:
        params["self"] = "true"
    if args.licensed:
        params["licensed"] = "true"
    data = get_json("/model?" + urllib.parse.urlencode(params), key)
    fields = ("title", "languages", "tags", "visibility", "licensed", "task_count")
    voices = [
        {"reference_id": item.get("_id"), **{name: item.get(name) for name in fields}}
        for item in data.get("items", [])
    ]
    emit({"ok": True, "count": len(voices), "has_more": data.get("has_more"), "voices": voices})
    return 0


def parse_tts_stream(lines) -> tuple[bytes, list[dict]]:
    """Join audio chunks; keep only the latest alignment snapshot of each text chunk."""
    audio = bytearray()
    snapshots: dict[int, tuple[float, list[dict]]] = {}
    for raw_line in lines:
        line = raw_line.decode("utf-8").rstrip("\r\n")
        if not line.startswith("data:"):
            continue
        event = json.loads(line[5:])
        if "audio_base64" not in event:
            raise RuntimeError(f"Unexpected stream event: {str(event.get('message', 'no audio'))[:300]}")
        audio += base64.b64decode(event["audio_base64"] or "")
        alignment = event.get("alignment")
        if alignment is not None:
            offset = event.get("chunk_audio_offset_sec") or 0.0
            snapshots[event["chunk_seq"]] = (offset, alignment["segments"])
    segments = [
        {
            "text": seg["text"],
            "start": round(seg["start"] + offset, 3),
            "end": round(seg["end"] + offset, 3),
        }
        for _, (offset, segs) in sorted(snapshots.items())
        for seg in segs
    ]
    return bytes(audio), segments


def cmd_tts(args: argparse.Namespace) -> int:
    """Synthesize speech with timestamps via POST /v1/tts/stream/with-timestamp."""
    text = args.text if args.text is not None else Path(args.text_file).read_text(encoding="utf-8-sig")
    if not text.strip():
        raise RuntimeError("Text is empty")
    size = len(text.encode("utf-8"))
    price = TTS_PRICES.get(args.model)  # None: newer than this table, so treat it as paid.
    cost = None if price is None else round(size * price / 1_000_000, 6)
    estimate = {"model": args.model, "utf8_bytes": size, "estimated_cost_usd": cost}
    if args.estimate or (cost != 0 and not args.confirm_cost):
        emit({"ok": True, "sent": False, **estimate,
              "note": "Nothing was sent. Paid models need --confirm-cost after the user agrees."})
        return 0

    key = require_key()
    payload: dict = {"text": text, "format": args.format, "latency": "normal"}
    if args.voice_id:
        payload["reference_id"] = args.voice_id
    if args.language:
        payload["language"] = args.language
    if args.speed is not None:
        payload["prosody"] = {"speed": args.speed}
    base = output_base(args.outdir, args.name)
    with open_request(
        "POST", "/v1/tts/stream/with-timestamp", key,
        body=json.dumps(payload).encode("utf-8"),
        headers={"Content-Type": "application/json", "Accept": "text/event-stream", "model": args.model},
        timeout=300,
    ) as resp:
        audio, segments = parse_tts_stream(resp)
    if not audio:
        raise RuntimeError("The stream returned no audio")

    audio_path = base.with_name(f"{base.name}.{args.format}")
    align_path = base.with_name(f"{base.name}.alignment.json")
    audio_path.write_bytes(audio)
    save_json(align_path, {"model": args.model, "reference_id": args.voice_id, "text": text, "segments": segments})
    emit({"ok": True, "sent": True, **estimate, "audio_path": str(audio_path),
          "alignment_path": str(align_path), "segments_count": len(segments)})
    return 0


def encode_multipart(fields: list[tuple[str, str]], file_path: Path) -> tuple[bytes, str]:
    """Encode form fields plus the `audio` file part."""
    boundary = f"----fish-audio-{uuid.uuid4().hex}"
    body = bytearray()
    for name, value in fields:
        body += f'--{boundary}\r\nContent-Disposition: form-data; name="{name}"\r\n\r\n{value}\r\n'.encode("utf-8")
    # The API detects the format from the contents, so the local file name is not sent.
    body += (
        f'--{boundary}\r\nContent-Disposition: form-data; name="audio"; filename="audio"\r\n'
        "Content-Type: application/octet-stream\r\n\r\n"
    ).encode("utf-8")
    body += file_path.read_bytes() + f"\r\n--{boundary}--\r\n".encode("utf-8")
    return bytes(body), f"multipart/form-data; boundary={boundary}"


def cmd_stt(args: argparse.Namespace) -> int:
    """Transcribe a recording with timestamps via POST /v1/asr."""
    audio_file = Path(args.file)
    if not audio_file.is_file():
        raise RuntimeError(f"Audio file not found: {audio_file}")
    if not args.confirm_cost:
        emit({"ok": True, "sent": False, "model": args.model, "price": STT_PRICES.get(args.model, "unknown: check the official pricing page"),
              "file_bytes": audio_file.stat().st_size,
              "note": "Nothing was uploaded. Transcription is paid: add --confirm-cost after the user agrees."})
        return 0

    key = require_key()
    fields = [("ignore_timestamps", "false")]
    if args.language:
        fields.append(("language", args.language))
    fields += [("keyterms", term) for term in args.keyterm]
    body, content_type = encode_multipart(fields, audio_file)
    base = output_base(args.outdir, args.name or audio_file.stem)
    with open_request("POST", "/v1/asr", key, body=body,
                      headers={"Content-Type": content_type, "model": args.model}, timeout=600) as resp:
        data = json.loads(resp.read().decode("utf-8"))
    out_path = base.with_name(f"{base.name}.stt.json")
    save_json(out_path, data)
    emit({"ok": True, "sent": True, "model": args.model, "output_path": str(out_path),
          "duration_sec": data.get("duration"), "language_code": data.get("language_code"),
          "segments_count": len(data.get("segments") or []), "text_preview": (data.get("text") or "")[:120]})
    return 0


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="Fish Audio REST API helper (check, voices, tts, stt).")
    sub = parser.add_subparsers(dest="command", required=True)

    p = sub.add_parser("check", help="Verify FISH_API_KEY and read the API credit balance (free).")
    p.add_argument("--no-network", action="store_true", help="Only check that a key is configured.")
    p.set_defaults(func=cmd_check)

    p = sub.add_parser("voices", help="Search voices (free; public voices need no key).")
    p.add_argument("--search", help="Match title, description and tags.")
    p.add_argument("--language", help="Voice language, e.g. zh.")
    p.add_argument("--mine", action="store_true", help="List the workspace's own voices.")
    p.add_argument("--licensed", action="store_true", help="Only voices licensed by Fish Audio.")
    p.add_argument("--sort", default="score", choices=["score", "task_count", "created_at"])
    p.add_argument("--page-size", type=int, default=10, help="Results, 1-100 (default 10).")
    p.set_defaults(func=cmd_voices)

    p = sub.add_parser("tts", help="Generate speech with timestamps.")
    source = p.add_mutually_exclusive_group(required=True)
    source.add_argument("--text", help="Text to speak.")
    source.add_argument("--text-file", help="UTF-8 text file (recommended for Chinese on Windows).")
    p.add_argument("--voice-id", help="reference_id from `voices`; omit for the default voice.")
    p.add_argument("--model", default=DEFAULT_TTS_MODEL,
                   help=f"Default {DEFAULT_TTS_MODEL} (free). Known: {', '.join(TTS_PRICES)}.")
    p.add_argument("--language", help="BCP-47 tag used for number reading and alignment, e.g. zh-TW.")
    p.add_argument("--speed", type=float, help="0.5-2.0; the free model rejects custom speed.")
    p.add_argument("--format", default="mp3", choices=["mp3", "wav", "opus"])
    p.add_argument("--name", default="speech", help="Output filename prefix.")
    p.add_argument("--outdir", help="Default ./output/fish-audio.")
    p.add_argument("--estimate", action="store_true", help="Print size and cost without sending.")
    p.add_argument("--confirm-cost", action="store_true", help="Send a paid request the user agreed to.")
    p.set_defaults(func=cmd_tts)

    p = sub.add_parser("stt", help="Transcribe a recording with timestamps (paid).")
    p.add_argument("--file", required=True, help="Audio or video file.")
    p.add_argument("--model", default=DEFAULT_STT_MODEL,
                   help=f"Default {DEFAULT_STT_MODEL}. Known: {', '.join(STT_PRICES)}.")
    p.add_argument("--language", help="Language hint, e.g. zh.")
    p.add_argument("--keyterm", action="append", default=[], help="Term to spell as given; repeatable.")
    p.add_argument("--name", help="Output filename prefix.")
    p.add_argument("--outdir", help="Default ./output/fish-audio.")
    p.add_argument("--confirm-cost", action="store_true", help="Send a paid request the user agreed to.")
    p.set_defaults(func=cmd_stt)
    return parser


def main() -> int:
    args = build_parser().parse_args()
    try:
        return args.func(args)
    except (RuntimeError, OSError, ValueError, KeyError, http.client.HTTPException) as exc:
        emit({"ok": False, "error": f"{type(exc).__name__}: {exc}"}, stream=sys.stderr)
        return 1


if __name__ == "__main__":
    sys.exit(main())
