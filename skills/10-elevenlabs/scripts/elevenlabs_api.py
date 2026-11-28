#!/usr/bin/env python3
"""ElevenLabs REST API helper (zero external dependencies).

Supports read-only subscription/voice checks, TTS with character-level timestamps,
STT with configurable timestamp granularity, and forced alignment.

Key lookup order (first non-empty wins):
  1. Shell environment variable ELEVENLABS_API_KEY
  2. Current working directory .env
  3. User home directory ~/.elevenlabs.env
"""

from __future__ import annotations

import argparse
import base64
from datetime import datetime
import json
import mimetypes
import os
from pathlib import Path
import sys
import urllib.error
import urllib.parse
import urllib.request
import uuid

DEFAULT_BASE_URL = "https://api.elevenlabs.io"
DEFAULT_TTS_MODEL = "eleven_v4"
DEFAULT_TTS_FORMAT = "mp3_44100_128"
DEFAULT_STT_MODEL = "scribe_v3"


def emit(payload: dict, stream=None) -> None:
    """Emit ASCII-safe JSON to avoid Windows cp950 encoding errors."""
    print(json.dumps(payload, ensure_ascii=True, indent=2), file=stream or sys.stdout)


def load_env_file(path: Path) -> bool:
    """Load KEY=VALUE pairs from a dotenv file without overwriting existing vars."""
    if not path.is_file():
        return False
    loaded = False
    with path.open("r", encoding="utf-8") as handle:
        for raw_line in handle:
            line = raw_line.strip()
            if not line or line.startswith("#") or "=" not in line:
                continue
            key, value = line.split("=", 1)
            key = key.strip()
            value = value.strip().strip('"').strip("'")
            if key and key not in os.environ and value:
                os.environ[key] = value
                loaded = True
    return loaded


def detect_api_key() -> tuple[str | None, str]:
    """Resolve ELEVENLABS_API_KEY and return (key, source_label) without exposing key."""
    if os.environ.get("ELEVENLABS_API_KEY"):
        return os.environ["ELEVENLABS_API_KEY"], "env"

    cwd_env = Path.cwd() / ".env"
    load_env_file(cwd_env)
    if os.environ.get("ELEVENLABS_API_KEY"):
        return os.environ["ELEVENLABS_API_KEY"], ".env"

    home_env = Path.home() / ".elevenlabs.env"
    load_env_file(home_env)
    if os.environ.get("ELEVENLABS_API_KEY"):
        return os.environ["ELEVENLABS_API_KEY"], "~/.elevenlabs.env"

    return None, "missing"


def resolve_base_url(explicit: str | None) -> str:
    """Resolve API base URL from CLI flag, env var, or default global host."""
    url = explicit or os.environ.get("ELEVENLABS_BASE_URL") or DEFAULT_BASE_URL
    return url.rstrip("/")


def resolve_outdir(user_outdir: str | None) -> Path:
    """Return output directory, defaulting to ./output/elevenlabs."""
    return Path(user_outdir) if user_outdir else (Path.cwd() / "output" / "elevenlabs")


def format_extension(output_format: str) -> str:
    """Map ElevenLabs output_format prefix to a file extension."""
    prefix = output_format.split("_", 1)[0].lower()
    mapping = {
        "mp3": ".mp3",
        "pcm": ".pcm",
        "ulaw": ".ulaw",
        "alaw": ".alaw",
        "opus": ".opus",
        "wav": ".wav",
    }
    return mapping.get(prefix, ".bin")


def encode_multipart(fields: list[tuple[str, str]], file_field: str, file_path: Path) -> tuple[bytes, str]:
    """Encode multipart/form-data payload using stdlib only."""
    boundary = f"----elevenlabs-{uuid.uuid4().hex}"
    chunks: list[bytes] = []

    for name, value in fields:
        chunks.append(f"--{boundary}\r\n".encode("utf-8"))
        chunks.append(f'Content-Disposition: form-data; name="{name}"\r\n\r\n'.encode("utf-8"))
        chunks.append(value.encode("utf-8"))
        chunks.append(b"\r\n")

    mime_type, _ = mimetypes.guess_type(str(file_path))
    content_type = mime_type or "application/octet-stream"
    safe_name = file_path.name.replace('"', "_")
    chunks.append(f"--{boundary}\r\n".encode("utf-8"))
    chunks.append(
        f'Content-Disposition: form-data; name="{file_field}"; filename="{safe_name}"\r\n'.encode("utf-8")
    )
    chunks.append(f"Content-Type: {content_type}\r\n\r\n".encode("utf-8"))
    chunks.append(file_path.read_bytes())
    chunks.append(b"\r\n")
    chunks.append(f"--{boundary}--\r\n".encode("utf-8"))

    return b"".join(chunks), f"multipart/form-data; boundary={boundary}"


def api_request(
    method: str,
    url: str,
    api_key: str,
    body: bytes | None = None,
    content_type: str | None = None,
    timeout: int = 120,
) -> dict:
    """Send HTTP request to ElevenLabs API and parse JSON response safely."""
    headers = {"xi-api-key": api_key, "Accept": "application/json"}
    if content_type:
        headers["Content-Type"] = content_type
    req = urllib.request.Request(url, data=body, headers=headers, method=method)
    try:
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            raw = resp.read().decode("utf-8")
            return json.loads(raw) if raw else {}
    except urllib.error.HTTPError as exc:
        detail = ""
        try:
            raw_err = exc.read().decode("utf-8", errors="replace")
            parsed = json.loads(raw_err)
            detail = parsed.get("detail", raw_err)
        except Exception:
            detail = exc.reason
        raise RuntimeError(f"HTTP {exc.code}: {detail}") from None
    except urllib.error.URLError as exc:
        raise RuntimeError(f"Network error: {exc.reason}") from None


def require_key() -> tuple[str, str]:
    """Load API key or exit cleanly with machine-readable message."""
    key, source = detect_api_key()
    if not key:
        emit(
            {
                "ok": False,
                "key_configured": False,
                "source": "missing",
                "error": "ELEVENLABS_API_KEY is not set in env, ./.env, or ~/.elevenlabs.env",
            },
            stream=sys.stderr,
        )
        sys.exit(1)
    return key, source


def read_text_arg(text: str | None, text_file: str | None) -> str:
    """Read text from --text or --text-file."""
    if text is not None:
        return text
    if text_file:
        path = Path(text_file)
        if not path.is_file():
            raise RuntimeError(f"Text file not found: {path}")
        return path.read_text(encoding="utf-8")
    raise RuntimeError("Either --text or --text-file is required")


def cmd_check(args: argparse.Namespace) -> int:
    """Check key availability and optionally verify via GET /v1/user/subscription."""
    key, source = detect_api_key()
    base_url = resolve_base_url(args.base_url)
    if not key:
        emit({"ok": False, "key_configured": False, "source": "missing", "base_url": base_url})
        return 1
    if args.no_network:
        emit({"ok": True, "key_configured": True, "source": source, "base_url": base_url, "verified": False})
        return 0

    data = api_request("GET", f"{base_url}/v1/user/subscription", key, timeout=30)
    emit(
        {
            "ok": True,
            "key_configured": True,
            "source": source,
            "base_url": base_url,
            "verified": True,
            "tier": data.get("tier"),
            "status": data.get("status"),
            "character_count": data.get("character_count"),
            "character_limit": data.get("character_limit"),
            "next_character_count_reset_unix": data.get("next_character_count_reset_unix"),
        }
    )
    return 0


def cmd_voices(args: argparse.Namespace) -> int:
    """List workspace/available voices via GET /v2/voices (read-only)."""
    key, _ = require_key()
    base_url = resolve_base_url(args.base_url)
    params = {"page_size": str(args.page_size)}
    if args.search:
        params["search"] = args.search
    query = urllib.parse.urlencode(params)
    data = api_request("GET", f"{base_url}/v2/voices?{query}", key, timeout=30)
    voices = [
        {
            "voice_id": v.get("voice_id"),
            "name": v.get("name"),
            "category": v.get("category"),
            "labels": v.get("labels"),
        }
        for v in data.get("voices", [])
    ]
    emit({"ok": True, "count": len(voices), "has_more": data.get("has_more"), "voices": voices})
    return 0


def cmd_tts(args: argparse.Namespace) -> int:
    """Synthesize speech with character-level timestamps via /with-timestamps."""
    key, _ = require_key()
    base_url = resolve_base_url(args.base_url)
    text = read_text_arg(args.text, args.text_file)
    outdir = resolve_outdir(args.outdir)
    outdir.mkdir(parents=True, exist_ok=True)

    payload: dict = {"text": text, "model_id": args.model}
    if args.language:
        payload["language_code"] = args.language

    query = urllib.parse.urlencode({"output_format": args.output_format})
    voice_id = urllib.parse.quote(args.voice_id, safe="")
    url = f"{base_url}/v1/text-to-speech/{voice_id}/with-timestamps?{query}"
    data = api_request(
        "POST",
        url,
        key,
        body=json.dumps(payload).encode("utf-8"),
        content_type="application/json",
    )

    stamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    audio_ext = format_extension(args.output_format)
    audio_path = outdir / f"{args.name}_{stamp}{audio_ext}"
    align_path = outdir / f"{args.name}_{stamp}.alignment.json"

    audio_b64 = data.get("audio_base64")
    if not audio_b64:
        raise RuntimeError("Response did not include audio_base64")
    audio_path.write_bytes(base64.b64decode(audio_b64))

    align_payload = {
        "model_id": args.model,
        "voice_id": args.voice_id,
        "output_format": args.output_format,
        "alignment": data.get("alignment"),
        "normalized_alignment": data.get("normalized_alignment"),
    }
    align_path.write_text(json.dumps(align_payload, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

    alignment = data.get("alignment") or {}
    chars = alignment.get("characters") or []
    emit(
        {
            "ok": True,
            "audio_path": str(audio_path),
            "alignment_path": str(align_path),
            "model_id": args.model,
            "characters_count": len(chars),
            "has_normalized_alignment": bool(data.get("normalized_alignment")),
        }
    )
    return 0


def cmd_stt(args: argparse.Namespace) -> int:
    """Transcribe audio with timestamps via POST /v1/speech-to-text."""
    key, _ = require_key()
    base_url = resolve_base_url(args.base_url)
    audio_file = Path(args.file)
    if not audio_file.is_file():
        raise RuntimeError(f"Audio file not found: {audio_file}")

    outdir = resolve_outdir(args.outdir)
    outdir.mkdir(parents=True, exist_ok=True)

    fields = [
        ("model_id", args.model),
        ("timestamps_granularity", args.granularity),
    ]
    if args.language:
        fields.append(("language_code", args.language))
    if args.diarize:
        fields.append(("diarize", "true"))

    body, content_type = encode_multipart(fields, "file", audio_file)
    data = api_request("POST", f"{base_url}/v1/speech-to-text", key, body=body, content_type=content_type, timeout=300)

    stamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    stem = args.name or audio_file.stem
    out_path = outdir / f"{stem}_{stamp}.stt.json"
    out_path.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

    emit(
        {
            "ok": True,
            "output_path": str(out_path),
            "model_id": args.model,
            "timestamps_granularity": args.granularity,
            "language_code": data.get("language_code"),
            "words_count": len(data.get("words") or []),
            "text_preview": (data.get("text") or "")[:120],
        }
    )
    return 0


def cmd_align(args: argparse.Namespace) -> int:
    """Force-align audio to transcript via POST /v1/forced-alignment."""
    key, _ = require_key()
    base_url = resolve_base_url(args.base_url)
    audio_file = Path(args.file)
    if not audio_file.is_file():
        raise RuntimeError(f"Audio file not found: {audio_file}")
    text = read_text_arg(args.text, args.text_file)

    outdir = resolve_outdir(args.outdir)
    outdir.mkdir(parents=True, exist_ok=True)

    body, content_type = encode_multipart([("text", text)], "file", audio_file)
    data = api_request("POST", f"{base_url}/v1/forced-alignment", key, body=body, content_type=content_type, timeout=300)

    stamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    stem = args.name or audio_file.stem
    out_path = outdir / f"{stem}_{stamp}.align.json"
    out_path.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

    emit(
        {
            "ok": True,
            "output_path": str(out_path),
            "characters_count": len(data.get("characters") or []),
            "words_count": len(data.get("words") or []),
            "loss": data.get("loss"),
        }
    )
    return 0


def build_parser() -> argparse.ArgumentParser:
    """Construct CLI argument parser."""
    parser = argparse.ArgumentParser(description="ElevenLabs REST API helper (check, voices, tts, stt, align).")
    parser.add_argument("--base-url", default=None, help="Override API base URL (or set ELEVENLABS_BASE_URL).")
    sub = parser.add_subparsers(dest="command", required=True)

    p_check = sub.add_parser("check", help="Check ELEVENLABS_API_KEY and verify subscription (read-only).")
    p_check.add_argument("--no-network", action="store_true", help="Only check key presence without calling API.")
    p_check.set_defaults(func=cmd_check)

    p_voices = sub.add_parser("voices", help="List available voices via GET /v2/voices (read-only).")
    p_voices.add_argument("--search", default=None, help="Filter voices by search query.")
    p_voices.add_argument("--page-size", type=int, default=20, help="Results per page (default 20).")
    p_voices.set_defaults(func=cmd_voices)

    p_tts = sub.add_parser("tts", help="Generate speech with character-level timestamps.")
    p_tts.add_argument("--voice-id", required=True, help="ElevenLabs voice_id.")
    p_tts.add_argument("--text", default=None, help="Input text to synthesize.")
    p_tts.add_argument("--text-file", default=None, help="UTF-8 text file to synthesize.")
    p_tts.add_argument("--model", default=DEFAULT_TTS_MODEL, help=f"TTS model_id (default {DEFAULT_TTS_MODEL}).")
    p_tts.add_argument("--language", default=None, help="Optional ISO/BCP-47 language_code.")
    p_tts.add_argument("--output-format", default=DEFAULT_TTS_FORMAT, help=f"Audio format (default {DEFAULT_TTS_FORMAT}).")
    p_tts.add_argument("--name", default="speech", help="Output filename prefix (default speech).")
    p_tts.add_argument("--outdir", default=None, help="Output directory (default ./output/elevenlabs).")
    p_tts.set_defaults(func=cmd_tts)

    p_stt = sub.add_parser("stt", help="Transcribe audio with word/character timestamps.")
    p_stt.add_argument("--file", required=True, help="Path to audio or video file.")
    p_stt.add_argument("--model", default=DEFAULT_STT_MODEL, help=f"STT model_id (default {DEFAULT_STT_MODEL}).")
    p_stt.add_argument(
        "--granularity",
        default="character",
        choices=["none", "word", "character"],
        help="Timestamp granularity (default character).",
    )
    p_stt.add_argument("--language", default=None, help="Optional language_code.")
    p_stt.add_argument("--diarize", action="store_true", help="Enable speaker diarization.")
    p_stt.add_argument("--name", default=None, help="Output filename prefix.")
    p_stt.add_argument("--outdir", default=None, help="Output directory (default ./output/elevenlabs).")
    p_stt.set_defaults(func=cmd_stt)

    p_align = sub.add_parser("align", help="Force-align audio file against transcript.")
    p_align.add_argument("--file", required=True, help="Path to audio file.")
    p_align.add_argument("--text", default=None, help="Plain-text transcript.")
    p_align.add_argument("--text-file", default=None, help="UTF-8 transcript file.")
    p_align.add_argument("--name", default=None, help="Output filename prefix.")
    p_align.add_argument("--outdir", default=None, help="Output directory (default ./output/elevenlabs).")
    p_align.set_defaults(func=cmd_align)

    return parser


def main() -> int:
    parser = build_parser()
    args = parser.parse_args()
    try:
        return args.func(args)
    except Exception as exc:
        emit({"ok": False, "error": str(exc)}, stream=sys.stderr)
        return 1


if __name__ == "__main__":
    sys.exit(main())
