# Pipeline — 从视频到可训练元数据

- 版本：v0.1
- 日期：2026-11-26
- 状态：脚本可用；**尚未在真实素材上跑通**
- 依赖：Python 3.10+；抽轨需系统 `ffmpeg`；切片/构建/校验只用标准库

---

## 1. 流程

```text
视频 (mkv/mp4)
  └─ extract_audio.py → build/episodes/e04.wav (16 kHz mono)
       └─ 人工/半自动定位 → build/candidates_reviewed.csv
            └─ cut_clips.py → dataset/audio/sumomo_e04_00667.42s.wav
                 └─ build_dataset.py → dataset/metadata.csv
                                      dataset/metadata_tts.csv
                                      dataset/splits/{train,val,test}.csv
                      └─ tools/validate.py
                      └─ make_dataset_card.py → dataset/DATASET-CARD.md
```

## 2. 脚本

| 脚本 | 作用 | 依赖 |
|---|---|---|
| `extract_audio.py` | 视频 → 16 kHz / 16-bit / 单声道 WAV | `ffmpeg` |
| `cut_clips.py` | 按候选表从整集 WAV 切片段 | 标准库 `wave` |
| `build_dataset.py` | 校验候选表、写 metadata/TTS/splits | 标准库 |
| `make_dataset_card.py` | 统计并生成数据集卡 | 标准库 |
| `tools/validate.py` | 数据集一致性校验 | 标准库 |

## 3. 候选表

`build/candidates_reviewed.csv` 的字段：

| 列 | 必填 | 说明 |
|---|---|---|
| `episode` | 是 | `e04` |
| `start_ms` / `end_ms` | 是 | 片段起止 |
| `transcript` | 是 | 日文听写 |
| `transcript_zh` / `transcript_en` | 否 | 翻译 |
| `language` | 否 | 默认 `ja` |
| `emotion` | 否 | 默认 `neutral` |
| `quality` | 否 | 默认 `B` |
| `overlap` | 否 | `true`/`false`，默认 `false` |
| `source` | 否 | 默认 `tv-<episode>` |
| `notes` | 否 | 备注 |

## 4. 切分

`assign_episode_splits()` 用 `sha1(seed:episode)` 把集数分到 train/val/test，保证：

- 同一集不跨 split；
- 同 seed 可复现；
- 集数 ≥3 时自动保证 val/test 非空。

默认 `seed=20261126`、`val=0.15`、`test=0.15`；可用 `build_dataset.py --val-ratio/--test-ratio` 调整。

## 5. 防错

- 所有写出走 `atomic_write_text`（临时文件 + `os.replace`），避免半截 CSV。
- `metadata.csv` 读取时校验表头、重复 `clip_id`、`duration_ms` 与 `end-start`、`clip_id` 与 `episode/start_ms` 一致。
- `cut_clips.py` 切片后比对实际时长与候选时长（>50 ms 报错）。
- `validate.py` 检查 split 覆盖、同集泄漏、TTS 表一致性、音频格式（存在时）。

## 6. 测试

```bash
python3 -m unittest discover -s tests -v
```

测试用临时目录 + 合成 WAV，不需要 ffmpeg、不需要真实素材。
