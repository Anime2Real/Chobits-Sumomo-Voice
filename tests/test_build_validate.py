from __future__ import annotations

import csv
import io
import sys
import tempfile
import unittest
import wave
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "pipeline"))
sys.path.insert(0, str(ROOT / "tools"))

import build_dataset  # noqa: E402
import validate  # noqa: E402


def write_wav(path: Path, duration_ms: int, rate: int = 16000) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    frames = int(round(rate * duration_ms / 1000))
    with wave.open(str(path), "wb") as fh:
        fh.setnchannels(1)
        fh.setsampwidth(2)
        fh.setframerate(rate)
        fh.writeframes(b"\x00\x00" * frames)


def write_candidates(path: Path, rows: list[dict]) -> None:
    fields = ["episode", "start_ms", "end_ms", "transcript", "quality", "emotion", "source"]
    with open(path, "w", newline="", encoding="utf-8") as fh:
        writer = csv.DictWriter(fh, fieldnames=fields, lineterminator="\n")
        writer.writeheader()
        for row in rows:
            writer.writerow({key: row.get(key, "") for key in fields})


class BuildAndValidateTest(unittest.TestCase):
    def setUp(self) -> None:
        self.tmp = tempfile.TemporaryDirectory()
        self.root = Path(self.tmp.name)
        self.dataset = self.root / "dataset"
        self.audio = self.dataset / "audio"
        self.audio.mkdir(parents=True)
        self.candidates = self.root / "candidates.csv"
        rows = []
        for index, episode in enumerate(("e01", "e02", "e03", "e04")):
            for j in range(2):
                start = 1000 + j * 2000
                end = start + 1200
                clip_id = f"sumomo_{episode}_{start / 1000:08.2f}s"
                write_wav(self.audio / f"{clip_id}.wav", end - start)
                rows.append(
                    {
                        "episode": episode,
                        "start_ms": start,
                        "end_ms": end,
                        "transcript": f"すもも {index}-{j}",
                        "quality": "A" if j == 0 else "B",
                        "emotion": "genki",
                        "source": f"tv-{episode}",
                    }
                )
        write_candidates(self.candidates, rows)
        build_dataset.build(
            self.candidates,
            audio_dir=self.audio,
            dataset_dir=self.dataset,
            check_audio=True,
        )

    def tearDown(self) -> None:
        self.tmp.cleanup()

    def test_build_and_validate(self) -> None:
        rep = validate.validate_repo(self.root, stream=io.StringIO())
        self.assertTrue(rep.passed, f"fails={rep.fails} warns={rep.warns}")

    def test_tts_table_matches(self) -> None:
        text = (self.dataset / "metadata_tts.csv").read_text(encoding="utf-8")
        self.assertEqual(len(text.strip().splitlines()), 8)

    def test_split_leak_fails(self) -> None:
        train = self.dataset / "splits" / "train.csv"
        val = self.dataset / "splits" / "val.csv"
        val_id = val.read_text(encoding="utf-8").splitlines()[1]
        with open(train, "a", encoding="utf-8") as fh:
            fh.write(val_id + "\n")
        rep = validate.validate_repo(self.root, stream=io.StringIO())
        self.assertFalse(rep.passed)

    def test_missing_tts_fails(self) -> None:
        (self.dataset / "metadata_tts.csv").unlink()
        rep = validate.validate_repo(self.root, stream=io.StringIO())
        self.assertFalse(rep.passed)


if __name__ == "__main__":
    unittest.main()
