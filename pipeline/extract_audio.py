#!/usr/bin/env python3
"""从本地视频提取每集音轨（16 kHz / 16-bit / 单声道 WAV）。

用法（单集）：
    python pipeline/extract_audio.py --episode e04 --video /path/to/ep04.mkv
用法（批量）：
    python pipeline/extract_audio.py --manifest build/videos.csv
    # videos.csv: episode,video
"""

from __future__ import annotations

import argparse
import csv
import sys
from pathlib import Path

from common import REPO_ROOT, extract_audio

DEFAULT_OUT = REPO_ROOT / "build" / "episodes"


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="提取 Sumomo 动画集音轨")
    parser.add_argument("--episode")
    parser.add_argument("--video")
    parser.add_argument("--manifest", help="CSV: episode,video")
    parser.add_argument("--out-dir", default=str(DEFAULT_OUT))
    parser.add_argument("--ffmpeg", default="ffmpeg")
    args = parser.parse_args(argv)

    jobs: list[tuple[str, str]] = []
    if args.manifest:
        with open(args.manifest, newline="", encoding="utf-8") as fh:
            reader = csv.DictReader(fh)
            if reader.fieldnames != ["episode", "video"]:
                print("[FAIL] manifest 表头应为 episode,video", file=sys.stderr)
                return 1
            jobs = [(row["episode"].strip(), row["video"].strip()) for row in reader]
    elif args.episode and args.video:
        jobs = [(args.episode.strip(), args.video.strip())]
    else:
        print("[FAIL] 需要 --episode/--video 或 --manifest", file=sys.stderr)
        return 1

    out_dir = Path(args.out_dir)
    for episode, video in jobs:
        if not Path(video).exists():
            print(f"[FAIL] 视频不存在: {video}", file=sys.stderr)
            return 1
        out = out_dir / f"{episode}.wav"
        print(f"[..] {episode}: {video} -> {out}")
        try:
            extract_audio(video, out, ffmpeg=args.ffmpeg)
        except (OSError, RuntimeError, Exception) as exc:  # subprocess.CalledProcessError
            print(f"[FAIL] {episode}: {exc}", file=sys.stderr)
            return 1
    print(f"[OK] 完成 {len(jobs)} 集 -> {out_dir}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
