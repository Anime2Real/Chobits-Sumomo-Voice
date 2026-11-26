#!/usr/bin/env python3
"""流水线共用工具：候选表、WAV 切片、ffmpeg 抽轨、按集切分。"""

from __future__ import annotations

import csv
import hashlib
import os
import shutil
import subprocess
import wave
from pathlib import Path

from metadata_schema import MetadataError, normalize_episode

REPO_ROOT = Path(__file__).resolve().parents[1]
DATASET_DIR = REPO_ROOT / "dataset"
AUDIO_DIR = DATASET_DIR / "audio"
SPLITS_DIR = DATASET_DIR / "splits"

CANDIDATE_FIELDS = [
    "episode",
    "start_ms",
    "end_ms",
    "transcript",
    "transcript_zh",
    "transcript_en",
    "language",
    "emotion",
    "quality",
    "overlap",
    "source",
    "notes",
]


def read_candidates(path: str | Path) -> list[dict]:
    """读人工复核后的候选表；字段见 CANDIDATE_FIELDS，后 7 列可省略。"""
    rows = []
    with open(path, newline="", encoding="utf-8") as fh:
        reader = csv.DictReader(fh)
        if reader.fieldnames is None:
            raise MetadataError(f"{path}: 空表")
        missing = [f for f in ("episode", "start_ms", "end_ms", "transcript") if f not in reader.fieldnames]
        if missing:
            raise MetadataError(f"{path}: 缺列 {missing}")
        for lineno, raw in enumerate(reader, start=2):
            if not raw or all(not str(v or "").strip() for v in raw.values()):
                continue
            try:
                episode = normalize_episode(raw["episode"])
                start_ms = int(raw["start_ms"])
                end_ms = int(raw["end_ms"])
            except (KeyError, ValueError, MetadataError) as exc:
                raise MetadataError(f"{path}:{lineno}: {exc}") from None
            if end_ms <= start_ms:
                raise MetadataError(f"{path}:{lineno}: end_ms <= start_ms")
            row = {"episode": episode, "start_ms": start_ms, "end_ms": end_ms}
            for key in CANDIDATE_FIELDS[3:]:
                row[key] = str(raw.get(key, "") or "").strip()
            row["language"] = row["language"] or "ja"
            row["emotion"] = row["emotion"] or "neutral"
            row["quality"] = row["quality"] or "B"
            row["overlap"] = row["overlap"].lower() in ("true", "1", "yes", "y")
            row["source"] = row["source"] or f"tv-{episode}"
            rows.append(row)
    rows.sort(key=lambda r: (r["episode"], r["start_ms"]))
    return rows


def wav_info(path: str | Path) -> dict:
    with wave.open(str(path), "rb") as fh:
        frames = fh.getnframes()
        rate = fh.getframerate()
        return {
            "channels": fh.getnchannels(),
            "sample_width": fh.getsampwidth(),
            "sample_rate": rate,
            "frames": frames,
            "duration_s": frames / float(rate) if rate else 0.0,
        }


def cut_wav(src: str | Path, dst: str | Path, start_ms: int, end_ms: int) -> dict:
    """按毫秒从 16-bit PCM WAV 切片，输出同格式 WAV。"""
    src, dst = Path(src), Path(dst)
    if start_ms < 0 or end_ms <= start_ms:
        raise ValueError(f"非法区间: {start_ms}..{end_ms}")
    with wave.open(str(src), "rb") as fh:
        if fh.getsampwidth() != 2:
            raise ValueError(f"{src}: 只支持 16-bit PCM，实为 {fh.getsampwidth() * 8}-bit")
        channels = fh.getnchannels()
        rate = fh.getframerate()
        start_frame = int(round(start_ms * rate / 1000.0))
        end_frame = int(round(end_ms * rate / 1000.0))
        total = fh.getnframes()
        start_frame = max(0, min(start_frame, total))
        end_frame = max(start_frame, min(end_frame, total))
        fh.setpos(start_frame)
        frames = fh.readframes(end_frame - start_frame)
        params = fh.getparams()
    dst.parent.mkdir(parents=True, exist_ok=True)
    with wave.open(str(dst), "wb") as out:
        out.setparams(params)
        out.writeframes(frames)
    return {
        "path": str(dst),
        "channels": channels,
        "sample_rate": rate,
        "frames": end_frame - start_frame,
        "duration_s": (end_frame - start_frame) / float(rate),
        "start_frame": start_frame,
        "end_frame": end_frame,
    }


def extract_audio(video: str | Path, out: str | Path, ffmpeg: str = "ffmpeg") -> None:
    """从视频提取 16 kHz / 16-bit / 单声道 WAV；需要系统 ffmpeg。"""
    if shutil.which(ffmpeg) is None:
        raise RuntimeError(f"找不到 ffmpeg（{ffmpeg}）；请先安装或加入 PATH")
    out = Path(out)
    out.parent.mkdir(parents=True, exist_ok=True)
    cmd = [
        ffmpeg,
        "-hide_banner",
        "-loglevel",
        "error",
        "-y",
        "-i",
        str(video),
        "-vn",
        "-ac",
        "1",
        "-ar",
        "16000",
        "-c:a",
        "pcm_s16le",
        str(out),
    ]
    subprocess.run(cmd, check=True)


def split_bucket(episode: str, seed: int) -> float:
    """把集数稳定映射到 [0,1)；同 seed 下可复现。"""
    digest = hashlib.sha1(f"{seed}:{episode}".encode("utf-8")).hexdigest()
    return int(digest[:8], 16) / 0xFFFFFFFF


def assign_episode_splits(
    episodes: list[str],
    *,
    seed: int = 20261126,
    val_ratio: float = 0.15,
    test_ratio: float = 0.15,
) -> dict[str, str]:
    """按集数分配 train/val/test，保证同一集不跨 split。"""
    if not 0 <= val_ratio < 1 or not 0 <= test_ratio < 1 or val_ratio + test_ratio >= 1:
        raise ValueError("val_ratio/test_ratio 非法")
    unique = sorted(set(episodes))
    if len(unique) < 3:
        # 集数太少时按顺序切，仍保证不泄漏
        ordered = unique
        n_test = 1 if test_ratio > 0 and len(ordered) >= 2 else 0
        n_val = 1 if val_ratio > 0 and len(ordered) - n_test >= 2 else 0
        mapping = {}
        for index, ep in enumerate(ordered):
            if index < n_test:
                mapping[ep] = "test"
            elif index < n_test + n_val:
                mapping[ep] = "val"
            else:
                mapping[ep] = "train"
        return mapping
    mapping = {}
    for ep in unique:
        value = split_bucket(ep, seed)
        if value < test_ratio:
            mapping[ep] = "test"
        elif value < test_ratio + val_ratio:
            mapping[ep] = "val"
        else:
            mapping[ep] = "train"
    # 小数据集可能恰好没有 val/test；按桶值极端者补一个，避免空 split
    if "val" not in mapping.values() and val_ratio > 0:
        candidates = [ep for ep in unique if mapping[ep] == "train"]
        if len(candidates) > 1:
            mapping[max(candidates, key=lambda ep: split_bucket(ep, seed))] = "val"
    if "test" not in mapping.values() and test_ratio > 0:
        candidates = [ep for ep in unique if mapping[ep] == "train"]
        if len(candidates) > 1:
            mapping[min(candidates, key=lambda ep: split_bucket(ep, seed))] = "test"
    return mapping


def write_split_csv(path: str | Path, clip_ids: list[str]) -> None:
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    with open(path, "w", newline="", encoding="utf-8") as fh:
        writer = csv.writer(fh, lineterminator="\n")
        writer.writerow(["clip_id"])
        writer.writerows([clip_id] for clip_id in clip_ids)


def read_split_csv(path: str | Path) -> list[str]:
    with open(path, newline="", encoding="utf-8") as fh:
        reader = csv.reader(fh)
        header = next(reader, None)
        if header != ["clip_id"]:
            raise ValueError(f"{path}: 表头应为 ['clip_id']")
        return [row[0].strip() for row in reader if row and row[0].strip()]


def wav_duration_ms(path: str | Path) -> int:
    info = wav_info(path)
    return int(round(info["duration_s"] * 1000))
