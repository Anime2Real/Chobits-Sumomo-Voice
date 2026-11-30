#!/usr/bin/env python3
"""从 metadata.csv + splits 生成 dataset/DATASET-CARD.md。

用法：
    python pipeline/make_dataset_card.py
    python pipeline/make_dataset_card.py --out dataset/DATASET-CARD.md
"""

from __future__ import annotations

import argparse
import datetime
import statistics
from collections import Counter
from pathlib import Path

from common import AUDIO_DIR, DATASET_DIR, SPLITS_DIR, read_split_csv
from metadata_schema import read_metadata

TEMPLATE = """# Sumomo Voice Dataset Card

- 生成时间：{generated}
- 状态：{status}
- 数据来源：{source_note}
- 片段数：**{clips}**
- 总时长：**{total_min:.2f} 分钟**
- 覆盖集数：**{episodes}**
- 语言：{languages}
- 音频：{audio_note}

> 本数据集仅限非商用研究/个人学习；角色 IP、动画音频与声优相关权利不随本仓库授权。
> 条款见 [`VOICE-TERMS.md`](../VOICE-TERMS.md)。禁止商用、冒充声优、发布可复原音色的完整原声。

## 1. 统计

| 项 | 值 |
|---|---|
| 片段数 | {clips} |
| 总时长 | {total_min:.2f} min |
| 单段时长 | 中位 {median_s:.2f}s / 平均 {mean_s:.2f}s（{min_s:.2f}–{max_s:.2f}s） |
| 集数 | {episodes} |
| 语言分布 | {languages} |
| 情绪分布 | {emotions} |
| 质量分布 | {quality} |
| 重叠片段 | {overlap} |
| 切分 | train {train} / val {val} / test {test} |

## 2. 切分规则

- 按**集数**切分，同一集不跨 train/val/test，避免片段泄漏。
- 切分写入 `splits/*.csv`，与 `metadata.csv` 用 `clip_id` 关联。
- test 不用于训练或调参。

## 3. 数据规范

| 项 | 规范 |
|---|---|
| 容器/编码 | WAV / PCM 16-bit |
| 采样率 | 16 kHz（训练可重采样） |
| 声道 | 单声道 |
| 片段时长 | 1–10 s |
| 命名 | `sumomo_e04_00667.42s.wav`（集数 + 起始秒） |

## 4. 已知限制

- {limit_audio}
- 只包含 Sumomo 角色语音；不含完整剧集、配乐、其他角色语音或完整字幕。
- 片段来自 TV 动画，背景音乐/音效可能仍有残留；`overlap=true` 的片段默认不进训练。
- 数据量、情绪覆盖与音质以 metadata 实测为准；本卡由脚本生成，不手写统计。

## 5. 许可与引用

- 数据/标注/文档：CC BY-NC-SA 4.0（见 [`LICENSE`](../LICENSE)）。
- 代码：PolyForm Noncommercial 1.0.0（见 [`LICENSE-CODE`](../LICENSE-CODE)）。
- 角色与动画音频：权利归 CLAMP、动画制作方、声优及相关权利方；本仓库不主张权利。
- 引用格式：`Anime2Real, Chobits-Sumomo-Voice (2026), GitHub`.
"""


def build_card(dataset_dir: Path = DATASET_DIR) -> str:
    metadata_path = dataset_dir / "metadata.csv"
    if not metadata_path.exists():
        raise FileNotFoundError(metadata_path)
    rows = read_metadata(str(metadata_path))
    if not rows:
        status = "正式数据集为空；V0 仅在本地进行实验性试点，音频与标注不入库"
    else:
        status = "已构建（音频是否随仓库分发见下表）"
    durations = [row["duration_ms"] / 1000.0 for row in rows]
    total_min = sum(durations) / 60.0
    episodes = sorted({row["episode"] for row in rows})
    languages = Counter(row["language"] for row in rows)
    emotions = Counter(row["emotion"] for row in rows)
    quality = Counter(row["quality"] for row in rows)
    overlap = sum(1 for row in rows if row["overlap"])
    splits = {}
    for name in ("train", "val", "test"):
        path = SPLITS_DIR / f"{name}.csv"
        splits[name] = len(read_split_csv(path)) if path.exists() else 0
    audio_count = len(list(AUDIO_DIR.glob("*.wav"))) if AUDIO_DIR.exists() else 0
    audio_note = (
        f"`dataset/audio/` 本地存在 {audio_count} 个 WAV；音频默认不入库"
        if audio_count
        else "仓库不含音频；需在本地生成/下载后放入 `dataset/audio/`"
    )
    limit_audio = (
        "音频未随仓库分发，复现需要自行准备合法素材并按 pipeline 生成。"
        if audio_count == 0
        else "音频为本机生成，未做版权复审；公开前需按 VOICE-TERMS 复核。"
    )
    return TEMPLATE.format(
        generated=datetime.date.today().isoformat(),
        status=status,
        source_note="《Chobits》TV 动画中 Sumomo 角色语音（本地合法素材）",
        clips=len(rows),
        total_min=total_min,
        episodes=len(episodes),
        languages=", ".join(f"{k}={v}" for k, v in sorted(languages.items())) or "—",
        audio_note=audio_note,
        median_s=statistics.median(durations) if durations else 0.0,
        mean_s=statistics.mean(durations) if durations else 0.0,
        min_s=min(durations) if durations else 0.0,
        max_s=max(durations) if durations else 0.0,
        emotions=", ".join(f"{k}={v}" for k, v in sorted(emotions.items())) or "—",
        quality=", ".join(f"{k}={v}" for k, v in sorted(quality.items())) or "—",
        overlap=f"{overlap} / {len(rows)}",
        train=splits["train"],
        val=splits["val"],
        test=splits["test"],
        limit_audio=limit_audio,
    )


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="生成 Sumomo 数据集卡")
    parser.add_argument("--dataset-dir", default=str(DATASET_DIR))
    parser.add_argument("--out", default="")
    args = parser.parse_args(argv)
    dataset_dir = Path(args.dataset_dir)
    out = Path(args.out) if args.out else dataset_dir / "DATASET-CARD.md"
    card = build_card(dataset_dir)
    out.write_text(card, encoding="utf-8")
    print(f"[OK] 写入 {out}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
