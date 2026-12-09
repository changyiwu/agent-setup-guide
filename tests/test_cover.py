#!/usr/bin/env python3
"""draw 技能封面功能（skills/05-draw/cover.py）的回歸測試。

需要 Pillow：python -m pip install pillow
執行：python -m unittest discover -s tests
"""

from __future__ import annotations

import random
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
COVER = ROOT / "skills" / "05-draw" / "cover.py"


def find_any_font() -> Path | None:
    cands = [
        Path.home() / ".config" / "cover" / "fonts",
        Path("C:/Windows/Fonts"),
        Path("/System/Library/Fonts"),
        Path("/usr/share/fonts"),
    ]
    for base in cands:
        if not base.is_dir():
            continue
        for pat in ("msjh*.ttc", "NotoSans*.ttf", "NotoSans*.otf", "GenSeki*.otf", "PingFang.ttc", "arial.ttf", "DejaVuSans.ttf"):
            hits = list(base.rglob(pat)) if base.name == "fonts" else list(base.glob(pat))
            if hits:
                return hits[0]
    return None


class CoverTests(unittest.TestCase):
    def setUp(self):
        try:
            import PIL  # noqa: F401
        except ImportError:
            self.skipTest("沒有 Pillow")
        self._tmp = tempfile.TemporaryDirectory(prefix="cover_test_")
        self.addCleanup(self._tmp.cleanup)
        self.root = Path(self._tmp.name)

    def run_cover(self, *args, code: int = 0) -> subprocess.CompletedProcess:
        res = subprocess.run(
            [sys.executable, "-X", "utf8", str(COVER), *map(str, args)],
            cwd=self.root,
            capture_output=True,
            text=True,
            encoding="utf-8",
            errors="replace",
        )
        self.assertEqual(res.returncode, code, f"stdout:\n{res.stdout}\nstderr:\n{res.stderr}")
        return res

    def test_exif_transpose_and_clean_metadata(self):
        from PIL import Image

        src = self.root / "portrait_exif.jpg"
        im = Image.new("RGB", (400, 200), (20, 80, 160))
        exif = Image.Exif()
        exif[274] = 6  # 轉正後是 200x400 直圖
        im.save(src, "JPEG", exif=exif)

        outdir = self.root / "out"
        self.run_cover(src, "--no-text", "--formats", "yt,reel", "--outdir", outdir)
        yt = outdir / "cover.png"
        reel = outdir / "cover_9x16.png"
        self.assertTrue(yt.is_file() and reel.is_file())
        with Image.open(yt) as yt_im, Image.open(reel) as reel_im:
            self.assertEqual(yt_im.size, (1280, 720))
            self.assertEqual(reel_im.size, (1080, 1920))
            self.assertFalse(yt_im.getexif())
            self.assertEqual(yt_im.text, {})

    def test_text_with_box(self):
        from PIL import Image

        font = find_any_font()
        if not font:
            self.skipTest("找不到可用字型檔")
        src = self.root / "bg.png"
        Image.new("RGB", (1280, 720), (15, 25, 45)).save(src)
        outdir = self.root / "out_box"
        self.run_cover(
            src, "--text", "Test", "--sub", "Sub", "--font", font,
            "--box", "yt=0.45,0.20,0.95,0.80", "--formats", "yt", "--outdir", outdir,
        )
        self.assertTrue((outdir / "cover.png").is_file())

    def test_retries_leave_only_the_current_format(self):
        from PIL import Image

        flat, detailed = self.root / "flat.png", self.root / "detailed.png"
        size = (1280, 720)
        Image.new("RGB", size, "navy").save(flat)
        Image.frombytes("RGB", size, random.Random(7).randbytes(1280 * 720 * 3)).save(detailed)
        output = self.root / "covers"
        for source, expected in [(flat, "cover.png"), (detailed, "cover.jpg"), (flat, "cover.png")]:
            with self.subTest(expected=expected):
                result = self.run_cover(source, "--no-text", "--outdir", output)
                self.assertIn(expected, result.stdout)
                self.assertEqual([p.name for p in output.glob("cover.*")], [expected])


if __name__ == "__main__":
    unittest.main()
