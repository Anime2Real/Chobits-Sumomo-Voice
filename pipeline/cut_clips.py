#!/usr/bin/env python3
"""按候选表从每集 WAV 切出片段，写入 dataset/audio/<clip_id>.wav。

前置：每集音轨已抽成 16 kHz / 16-bit / 单声道 WAV，命名为 <episode>.wav
（如 e04.wav）。切片段只用标准库 wave，不需要 ffmpeg。

用法：
    python pipeline/cut_clips.py --candidates build/candidates_reviewed.csv \
        --episodes-dir build/episodes
"""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

from common import AUDIO_DIR, cut_wav, read_candidates
from metadata_schema import MetadataError, clip_id_for


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="按候选表切分 Sumomo 语音片段")
    parser.add_argument("--candidates", required=True)
    parser.add_argument("--episodes-dir", required=True, help="包含 e01.wav … 的目录")
    parser.add_argument("--out-dir", default=str(AUDIO_DIR))
    parser.add_argument("--overwrite", action="store_true")
    args = parser.parse_args(argv)

    candidates = read_candidates(args.candidates)
    out_dir = Path(args.out_dir)
    episodes_dir = Path(args.episodes_dir)
    written = skipped = 0
    for cand in candidates:
        clip_id = clip_id_for(cand["episode"], cand["start_ms"])
        src = episodes_dir / f"{cand['episode']}.wav"
        dst = out_dir / f"{clip_id}.wav"
        if not src.exists():
            print(f"[FAIL] 缺少整集音轨: {src}", file=sys.stderr)
            return 1
        if dst.exists() and not args.overwrite:
            skipped += 1
            continue
        try:
            info = cut_wav(src, dst, cand["start_ms"], cand["end_ms"])
        except (OSError, ValueError) as exc:
            print(f"[FAIL] {clip_id}: {exc}", file=sys.stderr)
            return 1
        expected = (cand["end_ms"] - cand["start_ms"]) / 1000.0
        if abs(info["duration_s"] - expected) > 0.05:
            print(
                f"[FAIL] {clip_id}: 切片 {info['duration_s']:.3f}s 与候选 "
                f"{expected:.3f}s 相差 >50 ms",
                file=sys.stderr,
            )
            return 1
        written += 1
    print(f"[OK] 写出 {written} 段，跳过已存在 {skipped} 段 -> {out_dir}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
