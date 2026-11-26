#!/usr/bin/env python3
"""metadata.csv / metadata_tts.csv 的格式契约（唯一事实源）。

纯标准库实现，不依赖 ffmpeg / torch，流水线与测试都可以安全 import。

metadata.csv 字段固定为 FIELDS：
  clip_id       内容寻址 ID：sumomo_e04_00667.42s（集数 + 起始秒，5 位整数 + 两位小数）
  episode       集数：e01 … e26
  start_ms      片段起点（相对该集音轨，毫秒）
  end_ms        片段终点
  duration_ms   end_ms - start_ms，必须一致
  transcript    日文听写
  transcript_zh 可选中文翻译
  transcript_en 可选英文翻译
  language      ja / zh / en
  emotion       genki / happy / surprised / confused / calm / sad / angry / neutral / other
  quality       A / B / C（C 不进训练）
  overlap       是否有音乐/其他角色重叠（true/false）
  speaker       固定 sumomo
  source        来源记录，如 tv-e04
  notes         可选备注

metadata_tts.csv 是 GPT-SoVITS / VITS 常用的 `file|text` 格式，由
build_dataset.py 从 metadata.csv 生成，不手写。
"""

from __future__ import annotations

import csv
import io
import os
import re
import tempfile
from typing import Iterable

FIELDS = [
    "clip_id",
    "episode",
    "start_ms",
    "end_ms",
    "duration_ms",
    "transcript",
    "transcript_zh",
    "transcript_en",
    "language",
    "emotion",
    "quality",
    "overlap",
    "speaker",
    "source",
    "notes",
]

LANGUAGES = ("ja", "zh", "en")
EMOTIONS = ("genki", "happy", "surprised", "confused", "calm", "sad", "angry", "neutral", "other")
QUALITIES = ("A", "B", "C")
SPEAKER = "sumomo"

CLIP_RE = re.compile(r"^sumomo_e(\d{2})_(\d{5}\.\d{2})s$")
EPISODE_RE = re.compile(r"^e\d{2}$")


class MetadataError(ValueError):
    """metadata 行字段缺失或数值非法。"""


def normalize_episode(episode: str | int) -> str:
    """'4' / 'e4' / 'E04' / 4 -> 'e04'."""
    text = str(episode).strip().lower()
    if text.startswith("e"):
        text = text[1:]
    if not text.isdigit():
        raise MetadataError(f"非法集数: {episode!r}")
    value = int(text)
    if not 1 <= value <= 99:
        raise MetadataError(f"集数越界: {episode!r}")
    return f"e{value:02d}"


def clip_id_for(episode: str | int, start_ms: int) -> str:
    """('e04', 667420) -> 'sumomo_e04_00667.42s'."""
    ep = normalize_episode(episode)
    if start_ms < 0:
        raise MetadataError(f"start_ms 不能为负: {start_ms}")
    return f"sumomo_{ep}_{start_ms / 1000:08.2f}s"


def parse_clip_id(clip_id: str) -> tuple[str, int]:
    """'sumomo_e04_00667.42s' -> ('e04', 667420)。"""
    match = CLIP_RE.match(clip_id)
    if not match:
        raise MetadataError(
            f"clip_id 不符合 sumomo_e{{集数}}_{{起始秒:08.2f}}s: {clip_id!r}"
        )
    ep = f"e{int(match.group(1)):02d}"
    start_ms = int(round(float(match.group(2)) * 1000))
    return ep, start_ms


def make_row(
    episode: str | int,
    start_ms: int,
    end_ms: int,
    transcript: str,
    *,
    language: str = "ja",
    emotion: str = "neutral",
    quality: str = "B",
    overlap: bool = False,
    source: str = "",
    transcript_zh: str = "",
    transcript_en: str = "",
    notes: str = "",
    clip_id: str | None = None,
) -> dict:
    """构造并校验一行；duration_ms 自动计算。"""
    ep = normalize_episode(episode)
    start_ms = int(start_ms)
    end_ms = int(end_ms)
    row = {
        "clip_id": clip_id or clip_id_for(ep, start_ms),
        "episode": ep,
        "start_ms": start_ms,
        "end_ms": end_ms,
        "duration_ms": end_ms - start_ms,
        "transcript": str(transcript).strip(),
        "transcript_zh": str(transcript_zh).strip(),
        "transcript_en": str(transcript_en).strip(),
        "language": language,
        "emotion": emotion,
        "quality": quality,
        "overlap": bool(overlap),
        "speaker": SPEAKER,
        "source": str(source).strip() or f"tv-{ep}",
        "notes": str(notes).strip(),
    }
    validate_row(row)
    return row


def _parse_bool(value: object) -> bool:
    text = str(value).strip().lower()
    if text in ("true", "1", "yes", "y"):
        return True
    if text in ("false", "0", "no", "n", ""):
        return False
    raise MetadataError(f"overlap 非布尔值: {value!r}")


def validate_row(raw: dict) -> dict:
    """校验并规整一行 dict；返回规整后的副本。"""
    row = {key: ("" if raw.get(key) is None else str(raw.get(key)).strip()) for key in FIELDS}
    if not row["clip_id"]:
        raise MetadataError("clip_id 为空")
    ep_from_id, start_from_id = parse_clip_id(row["clip_id"])
    if not row["episode"]:
        row["episode"] = ep_from_id
    if row["episode"] != ep_from_id:
        raise MetadataError(f"episode 与 clip_id 不一致: {row['episode']!r} vs {ep_from_id!r}")
    if not EPISODE_RE.match(row["episode"]):
        raise MetadataError(f"episode 格式应为 eNN: {row['episode']!r}")

    try:
        row["start_ms"] = int(row["start_ms"])
        row["end_ms"] = int(row["end_ms"])
        row["duration_ms"] = int(row["duration_ms"])
    except ValueError:
        raise MetadataError(f"start/end/duration 非整数: {raw!r}") from None
    if row["start_ms"] < 0:
        raise MetadataError(f"start_ms 为负: {row['clip_id']}")
    if row["end_ms"] <= row["start_ms"]:
        raise MetadataError(f"end_ms <= start_ms: {row['clip_id']}")
    if row["duration_ms"] != row["end_ms"] - row["start_ms"]:
        raise MetadataError(f"duration_ms 与 end-start 不一致: {row['clip_id']}")
    if abs(row["start_ms"] - start_from_id) > 1:
        raise MetadataError(f"clip_id 起始秒与 start_ms 不一致: {row['clip_id']}")

    if not row["transcript"]:
        raise MetadataError(f"transcript 为空: {row['clip_id']}")
    if row["language"] not in LANGUAGES:
        raise MetadataError(f"language 非法 {row['language']!r}（{LANGUAGES}）")
    if row["emotion"] not in EMOTIONS:
        raise MetadataError(f"emotion 非法 {row['emotion']!r}（{EMOTIONS}）")
    if row["quality"] not in QUALITIES:
        raise MetadataError(f"quality 非法 {row['quality']!r}（{QUALITIES}）")
    if row["speaker"] != SPEAKER:
        raise MetadataError(f"speaker 必须为 {SPEAKER!r}: {row['speaker']!r}")
    if not row["source"]:
        raise MetadataError(f"source 为空: {row['clip_id']}")
    row["overlap"] = _parse_bool(row["overlap"])
    return row


def read_metadata(path: str) -> list[dict]:
    rows = []
    with open(path, newline="", encoding="utf-8") as fh:
        reader = csv.DictReader(fh)
        if reader.fieldnames != FIELDS:
            raise MetadataError(f"{path}: 表头应为 {FIELDS}，实为 {reader.fieldnames}")
        for lineno, raw in enumerate(reader, start=2):
            if not raw or all(not str(v or "").strip() for v in raw.values()):
                continue
            try:
                rows.append(validate_row(raw))
            except MetadataError as exc:
                raise MetadataError(f"{path}:{lineno}: {exc}") from None
    seen = set()
    for row in rows:
        if row["clip_id"] in seen:
            raise MetadataError(f"{path}: 重复 clip_id {row['clip_id']}")
        seen.add(row["clip_id"])
    return rows


def write_metadata(path: str, rows: Iterable[dict]) -> None:
    buffer = io.StringIO()
    writer = csv.DictWriter(buffer, fieldnames=FIELDS, lineterminator="\n")
    writer.writeheader()
    for row in rows:
        clean = validate_row(row)
        writer.writerow({key: _csv_value(clean[key]) for key in FIELDS})
    atomic_write_text(path, buffer.getvalue())


def _csv_value(value: object) -> str:
    if isinstance(value, bool):
        return "true" if value else "false"
    return str(value)


def read_tts_metadata(path: str) -> list[tuple[str, str]]:
    pairs = []
    with open(path, encoding="utf-8") as fh:
        for lineno, line in enumerate(fh, start=1):
            line = line.rstrip("\r\n")
            if not line:
                continue
            if "|" not in line:
                raise MetadataError(f"{path}:{lineno}: 缺少 '|' 分隔")
            name, text = line.split("|", 1)
            if not name or not text:
                raise MetadataError(f"{path}:{lineno}: 文件名或文本为空")
            pairs.append((name, text))
    return pairs


def write_tts_metadata(path: str, pairs: Iterable[tuple[str, str]]) -> None:
    lines = []
    for name, text in pairs:
        if "|" in name or "\n" in name or "\r" in name:
            raise MetadataError(f"文件名含非法字符: {name!r}")
        if not text:
            raise MetadataError(f"文本为空: {name!r}")
        lines.append(f"{name}|{text}")
    atomic_write_text(path, "".join(line + "\n" for line in lines))


def atomic_write_text(path: str, text: str, encoding: str = "utf-8") -> None:
    directory = os.path.dirname(os.path.abspath(path))
    os.makedirs(directory, exist_ok=True)
    fd, tmp = tempfile.mkstemp(dir=directory, prefix=".tmp-", suffix=".part")
    try:
        with os.fdopen(fd, "w", encoding=encoding, newline="") as fh:
            fh.write(text)
        os.replace(tmp, path)
    except BaseException:
        try:
            os.unlink(tmp)
        except OSError:
            pass
        raise
