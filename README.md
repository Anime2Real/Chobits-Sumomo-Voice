<div align="center">
	<h1>Chobits-Sumomo-Voice</h1>
	<p><b>すもも～</b> 丝茉茉的非商用语音数据集</p>
	<p>《人形电脑天使心》(Chobits) 中 <b>すもも / 丝茉茉 (Sumomo)</b> 角色的语音提取、切分、转写、质检与数据集卡。</p>
	<p>
		<a href="https://github.com/Anime2Real/Chobits-Sumomo-Voice"><img alt="GitHub" src="https://img.shields.io/badge/GitHub-Chobits--Sumomo--Voice-181717?logo=github"></a>
		<a href="LICENSE"><img alt="License: CC BY-NC-SA 4.0" src="https://img.shields.io/badge/License-CC%20BY--NC--SA%204.0-lightgrey.svg"></a>
		<a href="LICENSE-CODE"><img alt="Code: PolyForm NC 1.0.0" src="https://img.shields.io/badge/Code-PolyForm%20NC%201.0.0-orange.svg"></a>
		<img alt="Language: Japanese" src="https://img.shields.io/badge/Language-Japanese-green.svg">
		<img alt="Python 3.10+" src="https://img.shields.io/badge/Python-3.10%2B-blue.svg">
	</p>
</div>

> ⚠️ **状态（2026-11-30）**：V0 处于**实验性试点**。正式数据集仍为空，仓库**不包含音频、人工标注或已发布 metadata**。本地试点池已有 **16 条 / 41.03 秒 formal clip-level candidates**（quality A 1 条、B 15 条；其中 9 条已去伴奏），但尚未形成可发布的完整数据集；实验音频与构建产物均不入库。详见 [`docs/pilot-status.md`](docs/pilot-status.md)。所有统计以正式 `metadata.csv` 实测为准，不写估算。

> 🤗 **Hugging Face 预览（公开）**：16 条 / 41.03 秒已发布到 [Chobits-Sumomo-Voice](https://huggingface.co/datasets/chenxin199305/Chobits-Sumomo-Voice)。详见 [`docs/hugging-face.md`](docs/hugging-face.md)。

> 💖 如果这个项目对你有帮助，欢迎在 [GitHub](https://github.com/Anime2Real/Chobits-Sumomo-Voice) 点个 Star。

## 🎯 这是什么

本仓库把《Chobits》TV 动画中 **Sumomo** 的角色语音整理成可复核、可训练、可评测的非商用数据集，供 [Chobits-Sumomo-TTS](https://github.com/Anime2Real/Chobits-Sumomo-TTS) 微调 TTS，最终接入 [Chobits-Sumomo-AiBJD](https://github.com/Anime2Real/Chobits-Sumomo-AiBJD) 的桌面摆件。

**边界**：

- 只提取 Sumomo 的角色语音；不保存完整剧集、配乐、其他角色语音或完整字幕。
- 只用于非商用研究、个人学习与同人演示；禁止商用、冒充声优、宣称授权。
- 数据/标注/文档用 CC BY-NC-SA 4.0；流水线代码用 PolyForm Noncommercial 1.0.0。
- 本仓库是 **source-available + 严格非商用**，不是 OSI 开源。

## 🗂 仓库结构

```text
Chobits-Sumomo-Voice/
├── README.md                  # 本文件：数据集说明与流程
├── LICENSE                    # 数据/文档：CC BY-NC-SA 4.0
├── LICENSE-CODE               # 代码：PolyForm Noncommercial 1.0.0
├── VOICE-TERMS.md             # 语音数据使用条款（权威）
├── COMMERCIAL.md              # 商业授权入口
├── ASSETS.md                  # 第三方素材与角色权利
├── NOTICE
├── dataset/
│   ├── README.md              # 数据集结构、字段、音频规范
│   ├── metadata.csv           # 完整元数据（当前仅表头）
│   ├── metadata_tts.csv       # `file|text`，由 build_dataset.py 生成
│   ├── transcripts.csv        # 全集台词索引（可选，当前仅表头）
│   ├── splits/{train,val,test}.csv
│   ├── audio/                 # WAV，默认不入库
│   └── DATASET-CARD.md        # 由 make_dataset_card.py 生成
├── pipeline/
│   ├── metadata_schema.py     # 字段与校验（唯一事实源）
│   ├── common.py              # WAV 切片、ffmpeg、按集切分
│   ├── extract_audio.py       # 视频 -> 16 kHz WAV
│   ├── cut_clips.py           # 候选表 -> 片段 WAV
│   ├── build_dataset.py       # 候选表 -> metadata / TTS / splits
│   ├── make_dataset_card.py   # metadata -> DATASET-CARD.md
│   └── README.md
├── annotations/               # 人工标注资产（示例、规则；不含原片）
├── tools/validate.py          # 数据集一致性校验
├── tests/                     # 纯标准库 unittest
└── docs/                      # 抽取、标注、质检、许可
```

## 📋 metadata 字段

| 字段 | 类型 | 必填 | 说明 |
|---|---|---|---|
| `clip_id` | string | 是 | `sumomo_e04_00667.42s`（集数 + 起始秒） |
| `episode` | string | 是 | `e01` … `e26`，与 `clip_id` 一致 |
| `start_ms` / `end_ms` | int | 是 | 相对该集音轨的起止毫秒 |
| `duration_ms` | int | 是 | 必须等于 `end_ms - start_ms` |
| `transcript` | string | 是 | 日文听写 |
| `transcript_zh` / `transcript_en` | string | 否 | 可选翻译 |
| `language` | string | 是 | `ja` / `zh` / `en` |
| `emotion` | string | 是 | `genki` / `happy` / `surprised` / `confused` / `calm` / `sad` / `angry` / `neutral` / `other` |
| `quality` | string | 是 | `A` / `B` / `C`（C 不进训练） |
| `overlap` | bool | 是 | 是否有音乐/其他角色重叠 |
| `speaker` | string | 是 | 固定 `sumomo` |
| `source` | string | 是 | 如 `tv-e04` |
| `notes` | string | 否 | 异常、口癖、气声等 |

完整规则见 [`pipeline/metadata_schema.py`](pipeline/metadata_schema.py) 与 [`dataset/README.md`](dataset/README.md)。

## 🚀 快速开始

前置：Python 3.10+；抽轨需要系统 `ffmpeg`（切片与校验只用标准库）。

```bash
# 1. 抽每集音轨（16 kHz / 16-bit / 单声道）
python3 pipeline/extract_audio.py --episode e04 --video /path/to/ep04.mkv

# 2. 按候选表切片段（候选表字段见 docs/annotation.md）
python3 pipeline/cut_clips.py --candidates build/candidates_reviewed.csv \
  --episodes-dir build/episodes

# 3. 构建 metadata / metadata_tts / splits
python3 pipeline/build_dataset.py --candidates build/candidates_reviewed.csv

# 4. 校验 + 生成数据集卡
python3 tools/validate.py
python3 pipeline/make_dataset_card.py
```

只有表、没有音频时，可用 `--no-audio-check` 跳过音频存在性检查：

```bash
python3 pipeline/build_dataset.py --candidates build/candidates_reviewed.csv --no-audio-check
```

## 🧪 测试与校验

```bash
python3 -m unittest discover -s tests -v
python3 tools/validate.py
```

- `tests/` 覆盖 schema、构建、切分、校验的失败路径；不依赖 ffmpeg。
- `tools/validate.py` 检查：字段/数值/重复命名、TTS 表一致性、split 覆盖与同集泄漏、音频格式与时长（存在时）、台词索引互查。
- CI 可在有音频的机器上运行 `tools/validate.py`；本仓库默认无音频，音频校验会跳过并给出警告。

## 📈 路线 V0–V2

| 阶段 | 内容 | 退出准则 |
|---|---|---|
| V0 数据 | 素材清单、抽轨、切分、转写、质检、数据集卡 | `metadata.csv` 可复核；无完整剧集/配乐；条款齐全 |
| V1 训练 | 在 [Sumomo-TTS](https://github.com/Anime2Real/Chobits-Sumomo-TTS) 做微调/评测 | 试听可用；WER/CER、相似度、MOS 有记录 |
| V2 接入 | 推理服务 → `sumomo_host` → 底座扬声器 | 端到端延迟/音质纳入整机验收 |

V0 的详细步骤见 [`docs/extraction.md`](docs/extraction.md)、[`docs/annotation.md`](docs/annotation.md)、[`docs/quality.md`](docs/quality.md)。当前实验试点的实测口径、限制和未完成项见 [`docs/pilot-status.md`](docs/pilot-status.md)。

## ⚖️ 许可与权利

| 内容 | 许可 |
|---|---|
| 数据、标注、文档 | CC BY-NC-SA 4.0，见 [`LICENSE`](LICENSE) |
| 流水线代码 | PolyForm Noncommercial 1.0.0，见 [`LICENSE-CODE`](LICENSE-CODE) |
| 角色 IP、动画音频、声优相关权利 | 不随本仓库授权；见 [`ASSETS.md`](ASSETS.md) / [`NOTICE`](NOTICE) |
| 语音数据额外限制 | [`VOICE-TERMS.md`](VOICE-TERMS.md) |

- 禁止商业使用、冒充声优、宣称获得授权、再分发完整原声或可复原音色。
- 若权利方提出要求，数据集与相关模型将下架。
- 商业授权：Anime2Real <anime2real@163.com>。

## 🙏 相关项目

| 仓库 | 关系 |
|---|---|
| [Chobits-Sumomo-AiBJD](https://github.com/Anime2Real/Chobits-Sumomo-AiBJD) | 整机与宿主；本数据集的下游 |
| [Chobits-Sumomo-TTS](https://github.com/Anime2Real/Chobits-Sumomo-TTS) | 用本数据集训练/评测 TTS |
| [Chobits-Chii-Voice](https://github.com/Anime2Real/Chobits-Chii-Voice) | 同组织 Chii 数据集；流程与工具写法参考 |
| [Chobits-Chii-TTS](https://github.com/Anime2Real/Chobits-Chii-TTS) | 同组织 Chii TTS；训练/部署路线参考 |

## 📝 变更记录

| 日期 | 版本 | 内容 |
|---|---|---|
| 2026-11-30 | v0.6 | HF 预览扩展到 16 条 / 41.03 秒；9 条去伴奏训练版完成人工 A/B |
| 2026-11-30 | v0.5 | 将 7 条 Hugging Face 预览切换为公开，并记录匿名访问校验 |
| 2026-11-30 | v0.4 | 上传 7 条私有 Hugging Face 预览并记录回下载校验；尚未公开发布 |
| 2026-11-30 | v0.3 | 记录 7 条 formal clip-level candidates；完整正式数据集仍为空，音频和构建产物不入库 |
| 2026-11-30 | v0.2 | 记录 V0 实验试点与冻结口径；正式数据仍为空，音频和构建产物不入库 |
| 2026-11-26 | v0.1 | 从 Sumomo-AiBJD 拆出；建立 schema、切分/构建/校验流水线、数据集卡模板与条款 |
