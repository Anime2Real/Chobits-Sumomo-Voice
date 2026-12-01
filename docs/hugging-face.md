# Hugging Face 数据集

- 版本：v1.1
- 日期：2026-12-01
- 状态：公开 v1.1 冻结版：22 条（15 formal + 7 experimental），全部去伴奏；已排除 `e04_id0192`（伴奏残留不可接受）
- 地址：<https://huggingface.co/datasets/chenxin199305/Chobits-Sumomo-Voice>

## 1. 当前内容

| 项 | 值 |
|---|---|
| 片段 | 22 条 / 67.37 秒 |
| formal clip-level candidates | 15 条 / 37.13 秒 |
| experimental 扩展 | 7 条 / 30.24 秒 |
| 来源集 | 4 集（e08_5、e09、e04、e01） |
| 质量 | B 22 条 |
| 去伴奏训练版 | 22 条 / 67.37 秒 |
| 说话人 | 仅 Sumomo |
| 语言 | 日语音频与转写；中文翻译 |
| 默认音频 | 16 kHz / 单声道 / PCM16 |
| 额外音频 | 32 kHz / 单声道 / PCM16 |
| 可见性 | **Public** |
| 数据文件 | `audio/`、`audio_32k/`、`metadata.csv`、`metadata.jsonl` |
| 条款 | `LICENSE`、`VOICE-TERMS.md`、`NOTICE` |

这是一条 **clip-level 预览**，不是完整数据集，也没有 train/val/test 切分。全部 22 条公开训练音频都使用 Demucs 人声轨去伴奏，并完成原始音轨与 cleaned 版的 A/B 确认；原始混音只保留在本地用于溯源，不随 HF 分发。7 条 experimental 的说话人和音频已确认，但日文文本沿用此前结果，未独立逐字复核。

`e04_id0192` 在人工复核中发现 cleaned 版仍有可闻的背景伴奏残留；用 Demucs、MDX-Net、MDX23C 重新分离均无法进一步去除，因此已从 v1.1 移除。其余 22 条音频和 metadata 与 v1.0 相同。

## 2. 上传校验

- 数据集创建并上传成功，随后切换为公开。
- 从 HF 回下载后核对：22 个 `audio/`、22 个 `audio_32k/`、22 行 metadata。
- 全部 44 个音频 SHA256 与本地正式候选一致。
- metadata 中 `background_removed=true` 为 22/22，`formal_training_eligible=true` 为 15 条，quality 为 B 22/22。
- 数据集卡 frontmatter 已被 Hub 解析为 `cc-by-nc-sa-4.0`、`ja`、`text-to-speech`。
- Hub 显示 `private=false`、`gated=false`；匿名访问数据集页、metadata 和音频均返回 HTTP 200。
- v1.1 为数据删除与版本更新：移除 `e04_id0192` 的 16 kHz / 32 kHz 音频及 metadata 行；其余音频和 metadata 不变。
- v1.1 数据与数据集卡 commit：`91617b6b283d6888cafc9956ba702eb0dce61006`。
- v1.0 数据集卡 commit：`5ccbd2d4343ec61559f7c9314ba7a3220bee76e7`。
- v1.0 数据上传 commit：`10912f3105e697704aec078171a018025b7e17dc`（沿用 v0.4-preview 数据）。
- v0.4 数据集卡风格优化 commit：`220328d1b10b8ba039621b2a65ebeee95d42d58b`。
- 历史 v0.3 数据上传 commit：`d280730a2341b436e7465fbebce68b3e73015789`。

## 3. 发布边界

当前仓库是 **公开预览**，但仍是未完成的非商用数据集：

- 只包含 Sumomo 短片段，不包含完整剧集、字幕或配乐。
- 不声称角色、动画、声优或任何相关方授权。
- 禁止商业使用、冒充声优、宣称官方授权、再分发完整原声。
- 权利方提出要求时下架。

数据许可只覆盖包内的标注与组织工作；原始角色语音权利仍归相关权利方。详见 [`../VOICE-TERMS.md`](../VOICE-TERMS.md) 与 [`../NOTICE`](../NOTICE)。

## 4. 后续

1. 保持公开预览的条款、数据集卡与下架机制同步。
2. 增加片段、来源集与正式 splits 后，再发布完整版本。
3. 每次更新数据后重新计算音频哈希并回下载校验。
4. 对后续新增片段继续做去伴奏 A/B 和说话人确认。
5. `e04_id0192` 不再分发；如后续取得原始立体声剧集素材，可重新评估分离效果。
6. 更新本页的版本和上传 commit。
