# Dataset — Sumomo 语音数据集

- 版本：v1.2
- 日期：2026-12-03
- 状态：**仓库正式 dataset 收录 v1.2 新增 50 条（train 42 / val 3 / test 5），音频本地不入库；HF v1.2 合并 v1.1 22 条 + 新增 50 条，共 72 条 / 185.19 秒**
- 上级文档：[README](../README.md) · [VOICE-TERMS.md](../VOICE-TERMS.md) · [metadata schema](../pipeline/metadata_schema.py)

---

## 1. 目标

把《Chobits》动画中的 Sumomo 语音整理成可复核、可训练、可评测的非商用数据集。只保留角色语音片段，不保存完整剧集、配乐、其他角色语音或完整字幕。

## 2. 目录

```text
dataset/
├── README.md              # 本文件
├── metadata.csv           # v1.2 新增 50 条完整元数据
├── metadata_tts.csv       # `file|text`，v1.2 新增 50 条
├── transcripts.csv        # v1.2 确认台词索引（50 行，speaker=sumomo）
├── splits/
│   ├── train.csv
│   ├── val.csv
│   └── test.csv
├── audio/                 # 16 kHz WAV，默认不入库
└── DATASET-CARD.md        # 由 make_dataset_card.py 生成
```

`audio/` 被 `.gitignore` 忽略；音频默认不随仓库分发。需要复现时，按 [`../docs/extraction.md`](../docs/extraction.md) 在本地生成，或从有权的数据提供方获取。

## 3. metadata.csv 字段

字段定义以 [`../pipeline/metadata_schema.py`](../pipeline/metadata_schema.py) 为准。

| 字段 | 类型 | 必填 | 说明 |
|---|---|---|---|
| `clip_id` | string | 是 | `sumomo_e04_00667.42s` |
| `episode` | string | 是 | `e01` … `e26` |
| `start_ms` / `end_ms` | int | 是 | 相对该集音轨的起止毫秒 |
| `duration_ms` | int | 是 | 必须等于 `end_ms - start_ms` |
| `transcript` | string | 是 | 日文听写 |
| `transcript_zh` / `transcript_en` | string | 否 | 可选翻译 |
| `language` | string | 是 | `ja` / `zh` / `en` |
| `emotion` | string | 是 | `genki` / `happy` / `surprised` / `confused` / `calm` / `sad` / `angry` / `neutral` / `other` |
| `quality` | string | 是 | `A` / `B` / `C`；C 不进训练 |
| `overlap` | bool | 是 | 是否有音乐/其他角色重叠（`true`/`false`） |
| `speaker` | string | 是 | 固定 `sumomo` |
| `source` | string | 是 | 如 `tv-e04` |
| `notes` | string | 否 | 异常、口癖、气声、噪声 |

`metadata_tts.csv` 是 `file|text` 每行一条，`file` 为 `<clip_id>.wav`，由 `build_dataset.py` 生成，不手写。

## 4. 音频规范

| 项 | 规范 |
|---|---|
| 容器/编码 | WAV / PCM |
| 采样率 | 16 kHz |
| 位深 | 16-bit |
| 声道 | 单声道 |
| 峰值 | ≤ -1 dBFS，不削波 |
| 前后余量 | 100–200 ms |
| 片段时长 | 1–10 s；过长按语义/停顿切 |
| 命名 | `<clip_id>.wav`，如 `sumomo_e04_00667.42s.wav` |

## 5. 构建流程

1. **抽轨**：`pipeline/extract_audio.py` 把每集视频转成 `build/episodes/e04.wav`。
2. **候选表**：人工/半自动定位 Sumomo 语音区间，写成 `build/candidates_reviewed.csv`（字段见 [`../docs/annotation.md`](../docs/annotation.md)）。
3. **切片**：`pipeline/cut_clips.py` 按候选表切出 `dataset/audio/<clip_id>.wav`。
4. **构建**：`pipeline/build_dataset.py` 校验并写 `metadata.csv`、`metadata_tts.csv`、`splits/*.csv`。
5. **校验**：`tools/validate.py`。
6. **数据集卡**：`pipeline/make_dataset_card.py` 生成 `DATASET-CARD.md`。

## 6. 切分规则

- 按**集数**切分，同一集不跨 train/val/test，避免同集片段泄漏。
- 默认按 `seed=20261126` 的稳定哈希分配，`val=15%`、`test=15%`；也可用 `--val-ratio/--test-ratio` 调整。
- 小数据集会自动保证 val/test 非空（只要集数足够）。
- test 不用于训练或调参；评测样本覆盖不同情绪/语速/背景。
- 切分结果写入 `splits/*.csv`，与 `metadata.csv` 用 `clip_id` 关联。

## 7. 质检

- 字段/数值/重复命名：`tools/validate.py`。
- 音频（存在时）：16 kHz、单声道、16-bit、时长与 metadata 相差 ≤50 ms。
- 人工：随机 10% 复听；`quality=C`、`overlap=true` 默认不进训练。
- 说话人一致性：只保留 Sumomo；不确定的片段标 `notes` 或丢弃。
- 去重：相同台词/近重复只保留质量最好的。

## 8. 当前状态

| 项 | 状态 |
|---|---|
| 素材清单 | 已建立（v1.2 新增 50 条，覆盖 8 集） |
| 音频片段 | 50 个 16 kHz WAV（本地 `dataset/audio/`，不入库） |
| metadata.csv | 50 行，schema/音频校验通过 |
| metadata_tts.csv | 50 行，与 metadata 一致 |
| splits | train 42 / val 3 / test 5，同集不跨 split |
| transcripts.csv | 50 行确认台词索引 |
| DATASET-CARD.md | 已生成（v1.2 新增 50 条） |

v1.2 新增 50 条来自 TV 第 7、9、12、16、17、20、21、22 话，全部人工试听确认可用；文本 43 高置信 / 6 需试听 / 1 存疑，9 条做过边界二次裁剪，5 条残留伴奏估计 ≥8%（按最终裁剪音频重算）。质量与边界明细见 [`../docs/pilot-status.md`](../docs/pilot-status.md) 和本地构建产物 `build/expand/ACCEPTED.md`（不入库）。

HF v1.2 为 v1.1 的 22 条 + v1.2 新增 50 条，共 72 条 / 185.19 秒；入口、哈希和校验记录见 [`../docs/hugging-face.md`](../docs/hugging-face.md)。

## 9. 变更记录

| 日期 | 版本 | 内容 |
|---|---|---|
| 2026-12-03 | v1.2 | 新增 50 条人工确认片段（24 candidate + 26 review）；仓库正式 dataset 生成 metadata/TTS/splits；HF 合并 72 条 / 185.19 秒 |
| 2026-12-01 | v1.1 | 排除 e04_id0192（伴奏残留不可接受）；HF 冻结 22 条，15 formal + 7 experimental |
| 2026-12-01 | v1.0 | 版本号提升到 1.0；HF 冻结 23 条，数据内容与 v0.4-preview 相同 |
| 2026-11-30 | v0.8 | 新增 7 条 experimental 扩展；HF v0.4 |
| 2026-11-30 | v0.7 | 全部 16 条改用去伴奏训练版；HF v0.3 |
| 2026-11-30 | v0.6 | HF 预览扩展到 16 条；9 条去伴奏训练版完成人工 A/B |
| 2026-11-30 | v0.5 | HF 预览切换为公开；正式数据集仍为空 |
| 2026-11-30 | v0.4 | 记录私有 HF 预览入口；正式数据集仍为空 |
| 2026-11-30 | v0.3 | 记录 7 条 formal clip-level candidates；正式数据集仍为空，音频与构建产物不入库 |
| 2026-11-30 | v0.2 | 记录实验试点状态；正式数据集仍为空，音频与构建产物不入库 |
| 2026-11-26 | v0.1 | 从 Sumomo-AiBJD 拆出；建立目录、schema、切分与质检规则 |
