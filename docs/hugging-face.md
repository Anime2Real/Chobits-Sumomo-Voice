# Hugging Face 数据集

- 版本：v0.3-preview
- 日期：2026-11-30
- 状态：公开预览已更新到 16 条全去伴奏训练版，并通过匿名访问校验
- 地址：<https://huggingface.co/datasets/chenxin199305/Chobits-Sumomo-Voice>

## 1. 当前内容

| 项 | 值 |
|---|---|
| 片段 | 16 条 / 41.03 秒 |
| 来源集 | 4 集（e08_5、e09、e04、e01） |
| 质量 | B 16 条 |
| 去伴奏训练版 | 16 条 / 41.03 秒 |
| 说话人 | 仅 Sumomo |
| 语言 | 日语音频与转写；中文翻译 |
| 默认音频 | 16 kHz / 单声道 / PCM16 |
| 额外音频 | 32 kHz / 单声道 / PCM16 |
| 可见性 | **Public** |
| 数据文件 | `audio/`、`audio_32k/`、`metadata.csv`、`metadata.jsonl` |
| 条款 | `LICENSE`、`VOICE-TERMS.md`、`NOTICE` |

这是一条 **clip-level 预览**，不是完整数据集，也没有 train/val/test 切分。全部 16 条公开训练音频都使用 Demucs 人声轨去伴奏，并完成原始音轨与 cleaned 版的 A/B 确认；原始混音只保留在本地用于溯源，不随 HF 分发。

## 2. 上传校验

- 数据集创建并上传成功，随后切换为公开。
- 从 HF 回下载后核对：16 个 `audio/`、16 个 `audio_32k/`、16 行 metadata。
- 全部 32 个音频 SHA256 与本地正式候选一致。
- metadata 中 `background_removed=true` 为 16/16，quality 为 B 16/16。
- 数据集卡 frontmatter 已被 Hub 解析为 `cc-by-nc-sa-4.0`、`ja`、`text-to-speech`。
- Hub 显示 `private=false`、`gated=false`；匿名访问数据集页、metadata 和音频均返回 HTTP 200。
- v0.3 数据上传 commit：`d280730a2341b436e7465fbebce68b3e73015789`。
- 历史 v0.2 数据上传 commit：`5830b9005e795e8f54e8c6f3405ef333a3a0de3a`。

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
5. 更新本页的版本和上传 commit。
