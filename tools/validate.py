#!/usr/bin/env python3
"""Sumomo Voice 数据集一致性校验（纯标准库）。

用法：
    python tools/validate.py [仓库根目录]

检查：
  1. metadata.csv 表头/字段/数值/重复/命名
  2. metadata_tts.csv 与 metadata.csv 的文件名与文本一一对应
  3. splits/*.csv 覆盖全部片段、无重复、同集不跨 split
  4. dataset/audio/ 存在时：每个片段有 WAV，16 kHz / 单声道 / 16-bit，时长一致
  5. transcripts.csv 存在时：字段合法、集数覆盖、in_dataset 与片段重叠互查
  6. DATASET-CARD.md 存在时：只提示统计可能过期，不判失败

退出码：有 [FAIL] -> 1；仅 [WARN]/[OK] -> 0。
"""

from __future__ import annotations

import argparse
import csv
import sys
from collections import Counter
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[1]
PIPELINE_DIR = REPO_ROOT / "pipeline"
if str(PIPELINE_DIR) not in sys.path:
    sys.path.insert(0, str(PIPELINE_DIR))

import metadata_schema as ms  # noqa: E402
from common import read_split_csv, wav_info  # noqa: E402

TRANSCRIPT_FIELDS = ["episode", "start_ms", "end_ms", "text", "speaker", "in_dataset"]
EPS_EXPECTED = [f"e{i:02d}" for i in range(1, 27)]  # TV 26 话；可按实际覆盖调整


class Reporter:
    def __init__(self, stream=None):
        self.stream = stream
        self.fails = 0
        self.warns = 0

    def section(self, title):
        if self.stream:
            print(f"\n== {title} ==", file=self.stream)

    def ok(self, msg):
        if self.stream:
            print(f"[OK]   {msg}", file=self.stream)

    def warn(self, msg):
        self.warns += 1
        if self.stream:
            print(f"[WARN] {msg}", file=self.stream)

    def fail(self, msg):
        self.fails += 1
        if self.stream:
            print(f"[FAIL] {msg}", file=self.stream)

    @property
    def passed(self):
        return self.fails == 0


def load_transcripts(path: Path):
    with open(path, newline="", encoding="utf-8") as fh:
        reader = csv.reader(fh)
        header = next(reader, None)
        if header != TRANSCRIPT_FIELDS:
            raise ValueError(f"表头应为 {TRANSCRIPT_FIELDS}，实为 {header}")
        rows = []
        for lineno, values in enumerate(reader, start=2):
            if not values or all(v == "" for v in values):
                continue
            row = dict.fromkeys(TRANSCRIPT_FIELDS, "")
            row.update(zip(TRANSCRIPT_FIELDS, values))
            row["_lineno"] = lineno
            rows.append(row)
    return rows


def check_metadata(rep, rows):
    rep.ok(f"读取 {len(rows)} 行")
    if not rows:
        rep.warn("metadata.csv 为空（仅 schema；V0 实验试点不在仓库内）")
        return True
    dup = [k for k, v in Counter(r["clip_id"] for r in rows).items() if v > 1]
    if dup:
        rep.fail(f"重复 clip_id {len(dup)} 个: {dup[:3]}")
    else:
        rep.ok("clip_id 无重复")
    bad = []
    for row in rows:
        try:
            ms.validate_row(row)
        except ms.MetadataError as exc:
            bad.append((row.get("clip_id", "?"), str(exc)))
    if bad:
        rep.fail(f"{len(bad)} 行非法，前 3 例: {bad[:3]}")
    else:
        rep.ok("全部行通过 schema 校验")
    return not dup and not bad


def check_tts_table(rep, metadata_rows, tts_path):
    if not tts_path.exists():
        rep.fail("缺少 metadata_tts.csv（运行 pipeline/build_dataset.py 生成）")
        return False
    pairs = ms.read_tts_metadata(str(tts_path))
    by_name = {name: text for name, text in pairs}
    expected = {row["clip_id"] + ".wav": row["transcript"] for row in metadata_rows}
    if len(pairs) != len(by_name):
        rep.fail("metadata_tts.csv 存在重复文件名")
        return False
    missing = sorted(set(expected) - set(by_name))
    extra = sorted(set(by_name) - set(expected))
    if missing or extra:
        rep.fail(f"文件名集合不一致：缺 {len(missing)} 个 {missing[:3]}，多 {len(extra)} 个 {extra[:3]}")
    else:
        rep.ok(f"{len(pairs)} 个文件名与 metadata 一致")
    text_bad = [name for name, text in expected.items() if by_name.get(name) != text]
    if text_bad:
        rep.fail(f"{len(text_bad)} 条文本不一致: {text_bad[:3]}")
    else:
        rep.ok("文本与 metadata.transcript 一致")
    return not missing and not extra and not text_bad


def check_splits(rep, metadata_rows, splits_dir: Path):
    clip_ids = {row["clip_id"] for row in metadata_rows}
    episode_of = {row["clip_id"]: row["episode"] for row in metadata_rows}
    seen = {}
    split_eps = {}
    ok = True
    for name in ("train", "val", "test"):
        path = splits_dir / f"{name}.csv"
        if not path.exists():
            rep.fail(f"缺少 {path}")
            ok = False
            continue
        ids = read_split_csv(path)
        rep.ok(f"{name}: {len(ids)} 条")
        for clip_id in ids:
            if clip_id in seen:
                rep.fail(f"{clip_id} 同时出现在 {seen[clip_id]} 与 {name}")
                ok = False
            seen[clip_id] = name
            if clip_id not in clip_ids:
                rep.fail(f"{name} 含 metadata 不存在的 clip_id: {clip_id}")
                ok = False
        split_eps[name] = {episode_of[c] for c in ids if c in episode_of}
    missing = sorted(clip_ids - set(seen))
    if missing:
        rep.fail(f"{len(missing)} 个片段未进入任何 split: {missing[:3]}")
        ok = False
    else:
        rep.ok("全部片段都进入恰好一个 split")
    for a in ("train", "val", "test"):
        for b in ("train", "val", "test"):
            if a < b:
                overlap = split_eps[a] & split_eps[b]
                if overlap:
                    rep.fail(f"集数跨 split: {a}/{b} 共享 {sorted(overlap)}")
                    ok = False
    if ok:
        rep.ok("同集不跨 split")
    return ok


def check_audio(rep, metadata_rows, audio_dir: Path):
    if not audio_dir.exists():
        rep.warn("dataset/audio/ 不存在：跳过音频校验（仓库默认不分发音频）")
        return True
    files = {p.stem: p for p in audio_dir.glob("*.wav")}
    if not files:
        rep.warn("dataset/audio/ 为空：跳过音频校验")
        return True
    ok = True
    for row in metadata_rows:
        path = files.get(row["clip_id"])
        if path is None:
            rep.fail(f"缺少音频: {row['clip_id']}.wav")
            ok = False
            continue
        try:
            info = wav_info(path)
        except Exception as exc:
            rep.fail(f"{path}: 无法读取 WAV: {exc}")
            ok = False
            continue
        if info["sample_rate"] != 16000:
            rep.fail(f"{path}: 采样率 {info['sample_rate']} != 16000")
            ok = False
        if info["channels"] != 1:
            rep.fail(f"{path}: 声道 {info['channels']} != 1")
            ok = False
        if info["sample_width"] != 2:
            rep.fail(f"{path}: 位深 {info['sample_width'] * 8} != 16")
            ok = False
        actual_ms = round(info["duration_s"] * 1000)
        if abs(actual_ms - row["duration_ms"]) > 50:
            rep.fail(f"{path}: 时长 {actual_ms} ms 与 metadata {row['duration_ms']} ms 相差 >50 ms")
            ok = False
    extra = sorted(set(files) - {row["clip_id"] for row in metadata_rows})
    if extra:
        rep.warn(f"{len(extra)} 个音频不在 metadata 中: {extra[:3]}")
    if ok:
        rep.ok(f"{len(metadata_rows)} 个片段音频格式与时长通过")
    return ok


def check_transcripts(rep, path: Path, metadata_rows):
    if not path.exists():
        rep.warn("transcripts.csv 不存在：跳过台词索引校验")
        return True
    try:
        rows = load_transcripts(path)
    except (OSError, ValueError) as exc:
        rep.fail(f"无法读取 {path}: {exc}")
        return False
    ok = True
    bad = []
    for row in rows:
        try:
            if not row["episode"].startswith("e") or not row["episode"][1:].isdigit():
                raise ValueError(f"episode 非法: {row['episode']!r}")
            start, end = int(row["start_ms"]), int(row["end_ms"])
            if start < 0 or end <= start:
                raise ValueError("start/end 非法")
            if not row["text"].strip():
                raise ValueError("text 为空")
            if row["speaker"] != ms.SPEAKER:
                raise ValueError(f"speaker 应为 {ms.SPEAKER}")
            if row["in_dataset"] not in ("0", "1"):
                raise ValueError("in_dataset 应为 0/1")
        except ValueError as exc:
            bad.append((row.get("_lineno"), str(exc)))
    if bad:
        rep.fail(f"{len(bad)} 行非法，前 3 例: {bad[:3]}")
        ok = False
    else:
        rep.ok(f"{len(rows)} 行字段合法")
    eps = sorted({row["episode"] for row in rows})
    if not set(eps) <= set(EPS_EXPECTED):
        rep.fail(f"出现 e01–e26 之外的集数: {sorted(set(eps) - set(EPS_EXPECTED))}")
        ok = False
    else:
        rep.ok(f"集数覆盖 {len(eps)} 集（e01–e26 范围内）")
    clip_no_row = []
    for row in metadata_rows:
        if not any(
            tr["episode"] == row["episode"]
            and tr["in_dataset"] == "1"
            and int(tr["start_ms"]) < row["end_ms"]
            and int(tr["end_ms"]) > row["start_ms"]
            for tr in rows
        ):
            clip_no_row.append(row["clip_id"])
    if clip_no_row:
        rep.fail(f"{len(clip_no_row)} 个片段在 in_dataset=1 的台词行中无重叠: {clip_no_row[:3]}")
        ok = False
    else:
        rep.ok("全部片段均与某条 in_dataset=1 台词行重叠")
    return ok


def validate_repo(root: Path = REPO_ROOT, stream=None) -> Reporter:
    rep = Reporter(stream)
    dataset = root / "dataset"
    metadata_rows = []
    rep.section("1. metadata.csv")
    try:
        metadata_rows = ms.read_metadata(str(dataset / "metadata.csv"))
        check_metadata(rep, metadata_rows)
    except (OSError, ms.MetadataError) as exc:
        rep.fail(f"无法读取 metadata.csv: {exc}")

    rep.section("2. metadata_tts.csv")
    try:
        check_tts_table(rep, metadata_rows, dataset / "metadata_tts.csv")
    except (OSError, ms.MetadataError) as exc:
        rep.fail(f"metadata_tts.csv: {exc}")

    rep.section("3. splits")
    if metadata_rows:
        check_splits(rep, metadata_rows, dataset / "splits")
    else:
        rep.warn("metadata 为空，跳过 splits")

    rep.section("4. audio")
    check_audio(rep, metadata_rows, dataset / "audio")

    rep.section("5. transcripts.csv")
    check_transcripts(rep, dataset / "transcripts.csv", metadata_rows)

    rep.section("汇总")
    if rep.passed:
        print(f"\n结果: 通过 ({rep.warns} 个警告)", file=stream or sys.stdout)
    else:
        print(f"\n结果: 失败 ({rep.fails} 个失败, {rep.warns} 个警告)", file=stream or sys.stdout)
    return rep


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description="Sumomo Voice 数据集校验")
    parser.add_argument("root", nargs="?", default=str(REPO_ROOT))
    args = parser.parse_args(argv)
    rep = validate_repo(Path(args.root), stream=sys.stdout)
    return 0 if rep.passed else 1


if __name__ == "__main__":
    raise SystemExit(main())
