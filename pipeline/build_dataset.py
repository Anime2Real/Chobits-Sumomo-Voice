#!/usr/bin/env python3
"""把人工复核后的候选表构建成 dataset/ 下的 metadata、TTS 标注与切分。

用法：
    python pipeline/build_dataset.py --candidates build/candidates_reviewed.csv
    python pipeline/build_dataset.py --candidates ... --no-audio-check   # 只有表、没有音频

输出：
    dataset/metadata.csv       完整元数据（schema 见 metadata_schema.py）
    dataset/metadata_tts.csv   `file|text`，供 GPT-SoVITS / VITS
    dataset/splits/{train,val,test}.csv  只含 clip_id
"""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

from common import (
    AUDIO_DIR,
    DATASET_DIR,
    assign_episode_splits,
    read_candidates,
    wav_duration_ms,
    write_split_csv,
)
from metadata_schema import (
    MetadataError,
    clip_id_for,
    make_row,
    write_metadata,
    write_tts_metadata,
)


def build(
    candidates_path: Path,
    *,
    audio_dir: Path = AUDIO_DIR,
    dataset_dir: Path = DATASET_DIR,
    seed: int = 20261126,
    val_ratio: float = 0.15,
    test_ratio: float = 0.15,
    check_audio: bool = True,
) -> dict:
    candidates = read_candidates(candidates_path)
    if not candidates:
        raise MetadataError(f"{candidates_path}: 没有候选行")

    rows = []
    for cand in candidates:
        clip_id = clip_id_for(cand["episode"], cand["start_ms"])
        row = make_row(
            cand["episode"],
            cand["start_ms"],
            cand["end_ms"],
            cand["transcript"],
            language=cand["language"],
            emotion=cand["emotion"],
            quality=cand["quality"],
            overlap=cand["overlap"],
            source=cand["source"],
            transcript_zh=cand["transcript_zh"],
            transcript_en=cand["transcript_en"],
            notes=cand["notes"],
            clip_id=clip_id,
        )
        if check_audio:
            audio_path = audio_dir / f"{clip_id}.wav"
            if not audio_path.exists():
                raise MetadataError(f"缺少音频: {audio_path}")
            actual = wav_duration_ms(audio_path)
            expected = row["duration_ms"]
            if abs(actual - expected) > 20:
                raise MetadataError(
                    f"{audio_path}: 实际时长 {actual} ms 与元数据 {expected} ms 相差 >20 ms"
                )
        rows.append(row)

    seen = set()
    for row in rows:
        if row["clip_id"] in seen:
            raise MetadataError(f"重复 clip_id: {row['clip_id']}")
        seen.add(row["clip_id"])

    rows.sort(key=lambda r: (r["episode"], r["start_ms"]))
    episodes = sorted({r["episode"] for r in rows})
    mapping = assign_episode_splits(episodes, seed=seed, val_ratio=val_ratio, test_ratio=test_ratio)
    splits = {"train": [], "val": [], "test": []}
    for row in rows:
        splits[mapping[row["episode"]]].append(row["clip_id"])

    dataset_dir.mkdir(parents=True, exist_ok=True)
    write_metadata(str(dataset_dir / "metadata.csv"), rows)
    write_tts_metadata(
        str(dataset_dir / "metadata_tts.csv"),
        [(row["clip_id"] + ".wav", row["transcript"]) for row in rows],
    )
    splits_dir = dataset_dir / "splits"
    for name, clip_ids in splits.items():
        write_split_csv(splits_dir / f"{name}.csv", clip_ids)

    total_ms = sum(row["duration_ms"] for row in rows)
    return {
        "clips": len(rows),
        "episodes": len(episodes),
        "total_ms": total_ms,
        "splits": {name: len(ids) for name, ids in splits.items()},
        "mapping": mapping,
        "dataset_dir": str(dataset_dir),
    }


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="构建 Sumomo 语音数据集")
    parser.add_argument("--candidates", required=True, help="人工复核候选表 CSV")
    parser.add_argument("--audio-dir", default=str(AUDIO_DIR))
    parser.add_argument("--dataset-dir", default=str(DATASET_DIR))
    parser.add_argument("--seed", type=int, default=20261126)
    parser.add_argument("--val-ratio", type=float, default=0.15)
    parser.add_argument("--test-ratio", type=float, default=0.15)
    parser.add_argument("--no-audio-check", action="store_true", help="只构建表，不检查音频")
    args = parser.parse_args(argv)
    try:
        summary = build(
            Path(args.candidates),
            audio_dir=Path(args.audio_dir),
            dataset_dir=Path(args.dataset_dir),
            seed=args.seed,
            val_ratio=args.val_ratio,
            test_ratio=args.test_ratio,
            check_audio=not args.no_audio_check,
        )
    except MetadataError as exc:
        print(f"[FAIL] {exc}", file=sys.stderr)
        return 1
    print(
        f"[OK] {summary['clips']} 段 / {summary['episodes']} 集 / "
        f"{summary['total_ms'] / 60000:.2f} 分钟"
    )
    print("split: " + ", ".join(f"{k}={v}" for k, v in summary["splits"].items()))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
