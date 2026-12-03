<div align="center">
	<h1>Chobits-Sumomo-Voice</h1>
	<p><b>すもも～</b> 丝茉茉的非商用语音数据集</p>
	<p>《人形电脑天使心》(Chobits) 中 <b>すもも / 丝茉茉 (Sumomo)</b> 角色的语音提取、切分、转写、质检与数据集卡。</p>
	<p>
		<a href="https://madewithlove.org.in"><img alt="Made with Love" src="https://img.shields.io/badge/Made%20with-Love-ff69b4.svg"></a>
		<a href="https://github.com/Anime2Real/Chobits-Sumomo-Voice"><img alt="GitHub" src="https://img.shields.io/badge/GitHub-Chobits--Sumomo--Voice-181717?logo=github"></a>
		<a href="https://huggingface.co/datasets/chenxin199305/Chobits-Sumomo-Voice"><img alt="Hugging Face Dataset" src="https://img.shields.io/badge/%F0%9F%A4%97%20Dataset-Chobits--Sumomo--Voice-yellow"></a>
		<a href="https://anime2real.github.io/Chobits-Sumomo-Voice/"><img alt="Listen on GitHub Pages" src="https://img.shields.io/badge/Listen-GitHub%20Pages-c43c6c"></a>
		<a href="LICENSE"><img alt="License: CC BY-NC-SA 4.0" src="https://img.shields.io/badge/License-CC%20BY--NC--SA%204.0-lightgrey.svg"></a>
		<a href="LICENSE-CODE"><img alt="Code: PolyForm NC 1.0.0" src="https://img.shields.io/badge/Code-PolyForm%20NC%201.0.0-orange.svg"></a>
		<img alt="Language: Japanese" src="https://img.shields.io/badge/Language-Japanese-green.svg">
		<img alt="Python 3.10+" src="https://img.shields.io/badge/Python-3.10%2B-blue.svg">
	</p>
</div>

> 💖 如果这个项目对你有帮助，欢迎在 [GitHub](https://github.com/Anime2Real/Chobits-Sumomo-Voice) 点个 Star、在 [Hugging Face](https://huggingface.co/datasets/chenxin199305/Chobits-Sumomo-Voice) 点个 Like。

> ⚠️ **注意**：原始动画音频的权利归其权利方所有。本数据集仅供学习、研究和非商用同人演示使用，禁止商业使用、冒充声优或宣称获得官方授权。

> 🧪 **状态（2026-12-03）**：**v1.2 新增版**，Hugging Face 共 **72 条 / 185.19 秒**：v1.1 的 22 条（15 正式 + 7 experimental）+ v1.2 新增 50 条（24 候选 + 26 复查；文本 43 高置信 / 6 需试听 / 1 存疑）。仓库正式 `dataset/` 收录 v1.2 新增 50 条，含 train/val/test（42/3/5）；HF 仍为预览，不含 splits。`e04_id0192` 因伴奏残留已在 v1.1 排除。详见 [`docs/hugging-face.md`](docs/hugging-face.md)。

> **在线试听**：[anime2real.github.io/Chobits-Sumomo-Voice](https://anime2real.github.io/Chobits-Sumomo-Voice/) · 全部 72 条音频，支持亮/暗主题、搜索筛选、排序、随机/连续播放与固定播放器；音频仍从 Hugging Face 加载，不随仓库分发。

《人形电脑天使心》(Chobits) 中 **丝茉茉 (Sumomo / すもも)** 角色的语音数据集，可用于日语 TTS、语音克隆和小规模评测。

本预览从《Chobits》TV 动画第 1、4、7、9、12、16、17、20、21、22 话及第 8.5 话特典中提取 Sumomo 语音，经过人声分离、日语转写、双 ASR 交叉校验、人工校对、说话人筛选、边界重切、二次去伴奏和音频抽听。

## 📊 数据统计

| 项目 | 数值 |
| --- | --- |
| 片段数量 | 72 条（58 条 formal_training_eligible + 14 条复查/实验） |
| 总时长 | 185.19 秒 |
| v1.1 冻结片段 | 22 条 / 67.37 秒（15 formal + 7 experimental） |
| v1.2 新增片段 | 50 条 / 117.82 秒（24 candidate + 26 review） |
| v1.2 文本状态 | 43 高置信 / 6 需试听 / 1 存疑 |
| formal_training_eligible | 58 条 / 141.83 秒 |
| 复查/实验 | 14 条 / 43.36 秒 |
| Demucs/MDX 去伴奏训练片段 | 72 条 / 185.19 秒 |
| 质量分布 | B 72 条 |
| 采样率 | 16 kHz mono PCM16；另附 32 kHz 版本 |
| 语言 | 日语音频与转写；中文翻译（v1.2 新增暂无中文） |
| 覆盖范围 | 11 个来源集（e01、e04、e07、e08_5、e09、e12、e16、e17、e20、e21、e22） |
| 切分 | 仓库 v1.2 新增 50 条有 train/val/test（42/3/5）；HF 预览无 splits |
| 正式数据集 | 仓库 50 条（v1.2 新增）；HF 72 条 |

> v1.2 新增 50 条全部经人工试听确认可用；其中 43 条文本高置信、6 条需试听、1 条存疑，9 条做过边界二次裁剪，5 条残留伴奏估计 ≥8%（按最终裁剪音频重算）。全部音频使用 Demucs/MDX 去伴奏训练版，quality 统一标为 B。v1.1 的 22 条保留原有 15 formal + 7 experimental；`e04_id0192` 因可闻伴奏残留已在 v1.1 排除。

## 🗂 数据集结构

Hugging Face 仓库的结构：

```text
Chobits-Sumomo-Voice/
├── README.md                # 数据集卡
├── LICENSE                  # 数据/文档：CC BY-NC-SA 4.0
├── VOICE-TERMS.md           # 语音数据使用条款（权威）
├── NOTICE
├── metadata.csv             # 完整元信息：片段、集数、起止、文本、质量
├── metadata.jsonl           # 同上，含音频哈希，便于 datasets 使用
├── audio/                   # 默认音频：16 kHz mono PCM16
│   ├── id0016.wav
│   └── ...
└── audio_32k/               # 训练实验用：32 kHz mono PCM16
    ├── id0016.wav
    └── ...
```

> 📦 音频文件不随 GitHub 仓库分发。请从 [Hugging Face 数据集页](https://huggingface.co/datasets/chenxin199305/Chobits-Sumomo-Voice) 下载。

- **标注格式**：`metadata.csv` 同时包含 `file_name`、`transcript_ja`、`translation_zh`、`speaker`、`duration_s`、`quality`、`background_removed`、`tier`、`formal_training_eligible`、`text_status` 和 `audio_review`。
- **命名规则**：`entry_id` 保留原集数和切分来源；音频文件名与 entry_id 一一对应，便于回溯。
- **训练选择**：优先筛选 `formal_training_eligible=true`；v1.2 的文本置信度和边界处理记录在 `text_status` / `audio_review`。

## 💻 使用方法

下载并读取元数据：

```bash
hf download chenxin199305/Chobits-Sumomo-Voice \
  --repo-type dataset \
  --local-dir ./Chobits-Sumomo-Voice
```

```python
import csv
import soundfile as sf

root = "./Chobits-Sumomo-Voice"
rows = list(csv.DictReader(open(f"{root}/metadata.csv", encoding="utf-8")))

for row in rows:
    if row["audio_variant"] != "demucs_cleaned":
        continue
    audio, sr = sf.read(f"{root}/{row['file_name']}")  # 16 kHz mono
    print(row["transcript_ja"], audio.shape, sr)
```

也可以直接读取 `metadata.jsonl`，其中包含 16 kHz 和 32 kHz 音频路径及 SHA256。

## ⚙️ 数据处理流程

1. **音轨提取**：从本地合法持有的动画媒体提取音频。
2. **人声分离**：Demucs (htdemucs) 分离人声与 BGM/音效。
3. **语音转写**：日语 ASR 生成候选片段和词级时间戳。
4. **双 ASR 交叉校验**：比较两套模型的转写，筛出需要人工确认的条目。
5. **说话人筛选**：ECAPA-TDNN 声纹排序 + 人工复听，只保留 Sumomo。
6. **人工校对**：日语母语者核对文本；中文只用于辅助理解。
7. **音频处理**：边界重切、能量谷修剪、Demucs/MDX 二次去伴奏择优、A/B 抽听。
8. **文本与质检**：双 ASR 差异比对、AI 上下文校正、人工确认；生成 metadata、splits、计算哈希并上传 Hugging Face。

## ✅ 质量说明

- v1.1 的 15 条 formal：说话人已确认、日文文本经人工校对、音频经过抽听。
- v1.1 的 7 条 experimental：说话人和去伴奏音频已确认，但日文文本沿用此前结果，未独立逐字复核。
- v1.2 新增 50 条：全部人工试听确认可用；文本 43 高置信 / 6 需试听 / 1 存疑；9 条做过边界二次裁剪，5 条残留伴奏估计 ≥8%（按最终裁剪音频重算）。
- v1.2 新增音频使用 Demucs + MDX 二次分离择优，并做滑窗声纹首尾重切；quality 统一标为 B。
- `e01_id0104` 原本自动标记为 `cleaned_hold`，用户人工确认 `cleaned_ok`；该覆盖记录保留在 metadata。
- `e04_id0192` 因 cleaned 版仍可听到背景伴奏，已从 v1.1 移除；原始混音仅保存在本地历史，不再分发。
- 去伴奏可能留下轻微处理痕迹，因此 quality 统一标为 B；原始混音仅保留本地，不发布到 HF。
- 当前 185.19 秒仍低于完整数据集的 10–30 分钟目标，只适合管线验证、小规模实验和定性演示。

## 🧪 仓库开发

前置：Python 3.10+；抽轨需要系统 `ffmpeg`（切片与校验只用标准库）。

```bash
# 1. 抽每集音轨（16 kHz / 16-bit / 单声道）
python3 pipeline/extract_audio.py --episode e04 --video /path/to/ep04.mkv

# 2. 按候选表切片段
python3 pipeline/cut_clips.py --candidates build/candidates_reviewed.csv \
  --episodes-dir build/episodes

# 3. 构建 metadata / metadata_tts / splits
python3 pipeline/build_dataset.py --candidates build/candidates_reviewed.csv

# 4. 校验 + 生成数据集卡
python3 tools/validate.py
python3 pipeline/make_dataset_card.py
```

只有表、没有音频时，可以加 `--no-audio-check` 跳过音频存在性检查。

```bash
python3 -m unittest discover -s tests -v
python3 tools/validate.py
```

- `tests/` 覆盖 schema、构建、切分、校验的失败路径；不依赖 ffmpeg。
- `tools/validate.py` 检查字段、TTS 表一致性、split 覆盖、音频格式与时长（存在时）。
- 仓库默认无音频，音频校验会跳过并给出警告。

## 🗂 GitHub 仓库结构

```text
Chobits-Sumomo-Voice/
├── README.md
├── LICENSE / LICENSE-CODE
├── VOICE-TERMS.md / COMMERCIAL.md
├── ASSETS.md / NOTICE
├── dataset/                  # v1.2 新增 50 条正式表、splits；音频本地不入库
├── pipeline/                 # 抽轨、切片、构建、数据集卡
├── annotations/              # 人工标注规则与示例
├── tools/validate.py
├── tests/
└── docs/                     # 抽取、标注、质检、许可、试点与 HF 状态
```

## 📈 路线 V0–V2

| 阶段 | 内容 | 退出准则 |
|---|---|---|
| V0 数据 | 素材清单、抽轨、切分、转写、质检、数据集卡 | `metadata.csv` 可复核；无完整剧集/配乐；条款齐全 |
| V1 训练 | 在 [Sumomo-TTS](https://github.com/Anime2Real/Chobits-Sumomo-TTS) 做微调/评测 | 试听可用；WER/CER、相似度、MOS 有记录 |
| V2 接入 | 推理服务 → `sumomo_host` → 底座扬声器 | 端到端延迟/音质纳入整机验收 |

V0 的详细步骤见 [`docs/extraction.md`](docs/extraction.md)、[`docs/annotation.md`](docs/annotation.md)、[`docs/quality.md`](docs/quality.md)。当前预览的实测口径见 [`docs/pilot-status.md`](docs/pilot-status.md)，HF 数据和校验记录见 [`docs/hugging-face.md`](docs/hugging-face.md)。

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

## 📖 引用

```bibtex
@misc{chobits-sumomo-voice,
  author = {Anime2Real},
  title = {Chobits-Sumomo-Voice: Voice Dataset of Sumomo from Chobits},
  year = {2026},
  publisher = {Hugging Face},
  howpublished = {\url{https://huggingface.co/datasets/chenxin199305/Chobits-Sumomo-Voice}}
}
```

## 📝 变更记录

| 日期 | 版本 | 内容 |
|---|---|---|
| 2026-12-03 | v1.2 | 新增 50 条人工确认片段：HF 共 72 条 / 185.19 秒；仓库正式 dataset 收录新增 50 条（train 42 / val 3 / test 5） |
| 2026-12-01 | v1.1 | 排除 e04_id0192（伴奏残留不可接受）：22 条 / 67.37 秒；15 formal + 7 experimental |
| 2026-12-01 | v1.0 | 版本号提升到 1.0：冻结 23 条 / 71.27 秒；数据内容与 HF v0.4-preview 相同 |
| 2026-11-30 | v0.9 | 新增 7 条 experimental 扩展至 23 条；全部使用去伴奏训练版 |
| 2026-11-30 | v0.8 | 全部 16 条改用 Demucs 去伴奏训练版；HF v0.3 与文档同步 |
| 2026-11-30 | v0.7 | 按 Chii-Voice 风格重排 README：徽章、统计、结构、用法、流程与引用 |
| 2026-11-30 | v0.6 | HF 预览扩展到 16 条 / 41.03 秒；9 条去伴奏训练版完成人工 A/B |
| 2026-11-30 | v0.5 | 将 7 条 Hugging Face 预览切换为公开，并记录匿名访问校验 |
| 2026-11-30 | v0.4 | 上传 7 条私有 Hugging Face 预览并记录回下载校验；尚未公开发布 |
| 2026-11-30 | v0.3 | 记录 7 条 formal clip-level candidates；完整正式数据集仍为空，音频和构建产物不入库 |
| 2026-11-30 | v0.2 | 记录 V0 实验试点与冻结口径；正式数据仍为空，音频和构建产物不入库 |
| 2026-11-26 | v0.1 | 从 Sumomo-AiBJD 拆出；建立 schema、切分/构建/校验流水线、数据集卡模板与条款 |
