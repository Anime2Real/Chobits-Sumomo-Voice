from __future__ import annotations

import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "pipeline"))

import metadata_schema as ms  # noqa: E402


class ClipIdTest(unittest.TestCase):
    def test_roundtrip(self) -> None:
        clip_id = ms.clip_id_for("e04", 667420)
        self.assertEqual(clip_id, "sumomo_e04_00667.42s")
        self.assertEqual(ms.parse_clip_id(clip_id), ("e04", 667420))

    def test_episode_normalization(self) -> None:
        self.assertEqual(ms.normalize_episode(4), "e04")
        self.assertEqual(ms.normalize_episode("E4"), "e04")
        with self.assertRaises(ms.MetadataError):
            ms.normalize_episode("x")

    def test_bad_clip_id(self) -> None:
        with self.assertRaises(ms.MetadataError):
            ms.parse_clip_id("sumomo_e4_1.0s")
        with self.assertRaises(ms.MetadataError):
            ms.parse_clip_id("ep04_00001.00s")


class RowTest(unittest.TestCase):
    def test_make_row(self) -> None:
        row = ms.make_row("e04", 1000, 3200, "すももー", quality="A", overlap=True)
        self.assertEqual(row["duration_ms"], 2200)
        self.assertEqual(row["speaker"], "sumomo")
        self.assertTrue(row["overlap"])
        self.assertEqual(row["clip_id"], "sumomo_e04_00001.00s")

    def test_end_before_start(self) -> None:
        with self.assertRaises(ms.MetadataError):
            ms.make_row("e04", 2000, 2000, "x")

    def test_bad_quality(self) -> None:
        with self.assertRaises(ms.MetadataError):
            ms.make_row("e04", 0, 1000, "x", quality="D")

    def test_wrong_speaker(self) -> None:
        row = ms.make_row("e04", 0, 1000, "x")
        row["speaker"] = "chii"
        with self.assertRaises(ms.MetadataError):
            ms.validate_row(row)

    def test_clip_id_mismatch(self) -> None:
        row = ms.make_row("e04", 1000, 2000, "x")
        row["start_ms"] = 3000
        row["duration_ms"] = 1000
        with self.assertRaises(ms.MetadataError):
            ms.validate_row(row)

    def test_write_read_roundtrip(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "metadata.csv"
            rows = [
                ms.make_row("e01", 0, 1000, "あ", quality="A"),
                ms.make_row("e02", 5000, 7000, "い", quality="B", overlap=True),
            ]
            ms.write_metadata(str(path), rows)
            back = ms.read_metadata(str(path))
            self.assertEqual([r["clip_id"] for r in back], [r["clip_id"] for r in rows])
            self.assertTrue(back[1]["overlap"])

    def test_tts_metadata(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "metadata_tts.csv"
            ms.write_tts_metadata(str(path), [("a.wav", "あ"), ("b.wav", "い")])
            self.assertEqual(ms.read_tts_metadata(str(path)), [("a.wav", "あ"), ("b.wav", "い")])


if __name__ == "__main__":
    unittest.main()
