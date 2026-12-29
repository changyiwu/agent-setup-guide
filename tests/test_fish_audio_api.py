"""fish_audio_api.py 的離線測試：時間碼合併、付費關卡、金鑰讀取。不連網、不扣款。"""
import base64
import contextlib
import importlib.util
import io
import json
import os
from pathlib import Path
import tempfile
import unittest
from unittest import mock

SCRIPT = Path(__file__).resolve().parents[1] / "skills/setup-fish-audio/scripts/fish_audio_api.py"
spec = importlib.util.spec_from_file_location("fish_audio_api", SCRIPT)
api = importlib.util.module_from_spec(spec)
spec.loader.exec_module(api)


def event(audio, seq=0, offset=0.0, segments=None):
    alignment = None if segments is None else {"segments": segments, "audio_duration": 1}
    data = {"audio_base64": base64.b64encode(audio).decode(), "chunk_seq": seq,
            "chunk_audio_offset_sec": offset, "alignment": alignment, "content": ""}
    return b"data: " + json.dumps(data).encode() + b"\r\n"


def run(*argv):
    out, err = io.StringIO(), io.StringIO()
    with mock.patch("sys.argv", ["x", *argv]), contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
        code = api.main()
    return code, out.getvalue(), err.getvalue()


class FishAudioTest(unittest.TestCase):
    def test_stream_keeps_latest_snapshot_and_adds_offset(self):
        a = {"text": "你", "start": 0, "end": 0.2}
        b = {"text": "好", "start": 0.2, "end": 0.5}
        audio, segments = api.parse_tts_stream(
            [b"event: message\n", event(b"A"), event(b"B", segments=[a]), event(b"C", segments=[a, b]),
             event(b"D", seq=1, offset=2.0, segments=[a])])
        self.assertEqual(audio, b"ABCD")
        self.assertEqual([(s["text"], s["start"]) for s in segments], [("你", 0), ("好", 0.2), ("你", 2.0)])

    def test_paid_requests_are_not_sent_without_confirmation(self):
        with mock.patch.object(api, "open_request") as send:
            code, out, _ = run("tts", "--text", "你好", "--model", "s3-pro")
            self.assertEqual((code, json.loads(out)["sent"], json.loads(out)["utf8_bytes"]), (0, False, 6))
            code, out, _ = run("tts", "--text", "你好", "--model", "s9-new")
            self.assertEqual((json.loads(out)["sent"], json.loads(out)["estimated_cost_usd"]), (False, None))
            code, out, _ = run("stt", "--file", __file__)
            self.assertEqual((code, json.loads(out)["sent"]), (0, False))
            send.assert_not_called()

    def test_tts_request_and_output_files(self):
        stream = io.BytesIO(event(b"MP3", segments=[{"text": "你好", "start": 0, "end": 1}]))
        with tempfile.TemporaryDirectory() as tmp, mock.patch.dict(os.environ, {"FISH_API_KEY": "sk-secret"}), \
                mock.patch("urllib.request.urlopen", return_value=stream) as send:
            code, out, err = run("tts", "--text", "你好", "--outdir", tmp)
            self.assertEqual(code, 0, err)
            result = json.loads(out)
            self.assertEqual(Path(result["audio_path"]).read_bytes(), b"MP3")
            self.assertEqual(json.loads(Path(result["alignment_path"]).read_text("utf-8"))["segments"][0]["text"], "你好")
        self.assertEqual(send.call_args[0][0].get_header("Model"), "s3-pro-free")
        self.assertNotIn("sk-secret", out + err)

    def test_empty_template_counts_as_missing_and_bom_is_accepted(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "k.env"
            path.write_text("FISH_API_KEY=\n", encoding="utf-8")
            self.assertIsNone(api.read_key_from(path))
            path.write_text("FISH_API_KEY=abc\n", encoding="utf-8-sig")
            self.assertEqual(api.read_key_from(path), "abc")


if __name__ == "__main__":
    unittest.main()
