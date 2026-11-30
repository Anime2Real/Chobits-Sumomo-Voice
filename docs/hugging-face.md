# Hugging Face 数据集

- 版本：v0.1-preview
- 日期：2026-11-30
- 状态：私有预览已上传并回下载校验；尚未公开发布
- 地址：<https://huggingface.co/datasets/chenxin199305/Chobits-Sumomo-Voice>

## 1. 当前内容

| 项 | 值 |
|---|---|
| 片段 | 7 条 / 15.36 秒 |
| 来源集 | 3 集（e08_5、e09、e04） |
| 质量 | A 1 条 / B 6 条 |
| 说话人 | 仅 Sumomo |
| 语言 | 日语音频与转写；中文翻译 |
| 默认音频 | 16 kHz / 单声道 / PCM16 |
| 额外音频 | 32 kHz / 单声道 / PCM16 |
| 可见性 | **Private** |
| 数据文件 | `audio/`、`audio_32k/`、`metadata.csv`、`metadata.jsonl` |
| 条款 | `LICENSE`、`VOICE-TERMS.md`、`NOTICE` |

这是一条 **clip-level 预览**，不是完整数据集，也没有 train/val/test 切分。6 条片段可听到背景声，但人声清晰；`e09_id0135` 的音频可用性是根据用户说明推断，已在元数据中记录。

## 2. 上传校验

- 私有数据集创建并上传成功。
- 从 HF 回下载后核对：7 个 `audio/`、7 个 `audio_32k/`、7 行 metadata。
- 全部 14 个音频 SHA256 与本地正式候选一致。
- 数据集卡 frontmatter 已被 Hub 解析为 `cc-by-nc-sa-4.0`、`ja`、`text-to-speech`。
- 上传 commit：`209b272844ba40b530679cffb74ed17a29721bc2`。

## 3. 发布边界

当前仓库是 **私有预览**，不应在未经权利与条款复核的情况下切换到公开：

- 只包含 Sumomo 短片段，不包含完整剧集、字幕或配乐。
- 不声称角色、动画、声优或任何相关方授权。
- 禁止商业使用、冒充声优、宣称官方授权、再分发完整原声。
- 权利方提出要求时下架。

数据许可只覆盖包内的标注与组织工作；原始角色语音权利仍归相关权利方。详见 [`../VOICE-TERMS.md`](../VOICE-TERMS.md) 与 [`../NOTICE`](../NOTICE)。

## 4. 后续

1. 复核私有预览的许可与权利边界。
2. 若要公开，先将数据集切成公开版并重新核对数据卡。
3. 增加片段、来源集与正式 splits 后，再发布完整版本。
4. 更新本页的可见性、版本和上传 commit。
