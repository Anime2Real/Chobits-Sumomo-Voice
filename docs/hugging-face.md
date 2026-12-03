# Hugging Face 数据集

- 版本：v1.2
- 日期：2026-12-03
- 状态：公开 v1.2 预览：**72 条 / 185.19 秒**（v1.1 的 22 条 + v1.2 新增 50 条），全部去伴奏训练版
- 地址：<https://huggingface.co/datasets/chenxin199305/Chobits-Sumomo-Voice>

## 1. 当前内容

| 项 | 值 |
|---|---|
| 总片段 | **72 条 / 185.19 秒** |
| v1.1 片段 | 22 条 / 67.37 秒（15 formal + 7 experimental） |
| v1.2 新增 | 50 条 / 117.82 秒（24 candidate + 26 review） |
| formal_training_eligible | 58 条 / 141.83 秒 |
| 复查/实验 | 14 条 / 43.36 秒 |
| v1.2 文本状态 | 43 高置信 / 6 需试听 / 1 存疑 |
| 来源集 | 11 集（e01、e04、e07、e08_5、e09、e12、e16、e17、e20、e21、e22） |
| 质量 | B 72 条 |
| 说话人 | 仅 Sumomo |
| 语言 | 日语音频与转写；v1.0 片段带中文翻译，v1.2 新增暂无中文 |
| 默认音频 | 16 kHz / 单声道 / PCM16 |
| 额外音频 | 32 kHz / 单声道 / PCM16 |
| 可见性 | **Public** |
| 数据文件 | `audio/`、`audio_32k/`、`metadata.csv`、`metadata.jsonl`、`residual.csv` |
| 条款 | `LICENSE`、`VOICE-TERMS.md`、`NOTICE` |

这是一条 **clip-level 预览**，不是完整数据集，也没有 HF 端的 train/val/test 切分（仓库 `dataset/` 为 v1.2 新增 50 条生成了 splits）。v1.2 新增片段全部人工试听确认可用；9 条做过边界二次裁剪，5 条残留伴奏估计 ≥8%（按最终裁剪音频重算）；文本 6 条需试听、1 条存疑，已记录在 `text_status`。

### 版本历史

- **v1.0**：23 条 / 71.27 秒（16 formal + 7 experimental）。
- **v1.1**：22 条 / 67.37 秒；移除 `e04_id0192`（3.90 秒），其 cleaned 版仍有可闻伴奏残留，Demucs、MDX-Net、MDX23C 重新分离均无法去除。
- **v1.2**：在 v1.1 基础上新增 50 条 / 117.82 秒（24 candidate + 26 review），合计 72 条 / 185.19 秒。新增片段经 Demucs + MDX 二次分离择优、滑窗声纹边界重切、AI 文本校正和人工试听确认。

## 2. 上传校验

- v1.2 数据集已上传并公开；Hub 显示 `private=false`、`gated=false`。
- 从 HF 回下载后核对：72 个 `audio/`、72 个 `audio_32k/`、72 行 metadata。
- metadata 中 `formal_training_eligible=true` 为 58 条；`tier` 包含 v1.1 的 T1/T2/E1 与 v1.2 的 `v1.2_candidate` / `v1.2_review`。
- 新增 50 条全部人工确认可用；文本 43 高置信 / 6 需试听 / 1 存疑；9 条边界二次裁剪；5 条残留 ≥8%（按最终裁剪音频重算）。
- 数据集卡 frontmatter 已被 Hub 解析为 `cc-by-nc-sa-4.0`、`ja`、`text-to-speech`。
- 匿名访问数据集页、metadata 和音频均返回 HTTP 200。
- **v1.2 数据与数据集卡 commit**：`223bce392d0e830980a1b4e237801d4ccb44180f`。
- **v1.2 residual 重算与 `residual.csv` commit**：`9a808a8c3766156ae2b5fd0538b51f7d37a30ca4`（最终裁剪音频重算；5 条 ≥8%，均值 2.08%）。
- v1.1 删除 `e04_id0192` 的 commit：`91617b6b283d6888cafc9956ba702eb0dce61006`。
- v1.0 数据集卡 commit：`5ccbd2d4343ec61559f7c9314ba7a3220bee76e7`。
- v1.0 数据上传 commit：`10912f3105e697704aec078171a018025b7e17dc`（沿用 v0.4-preview 数据）。
- 历史 v0.4 数据集卡风格优化 commit：`220328d1b10b8ba039621b2a65ebeee95d42d58b`。
- 历史 v0.3 数据上传 commit：`d280730a2341b436e7465fbebce68b3e73015789`。

## 3. 发布边界

当前是 **公开预览**，仍是未完成的非商用数据集：

- 只包含 Sumomo 短片段，不包含完整剧集、字幕或配乐。
- 不声称角色、动画、声优或任何相关方授权。
- 禁止商业使用、冒充声优、宣称官方授权、再分发完整原声。
- 权利方提出要求时下架。

数据许可只覆盖包内的标注与组织工作；原始角色语音权利仍归相关权利方。详见 [`../VOICE-TERMS.md`](../VOICE-TERMS.md) 与 [`../NOTICE`](../NOTICE)。

## 4. 后续

1. 保持公开预览的条款、数据集卡与下架机制同步。
2. 对 v1.2 的 6 条 medium / 1 条 low 文本继续抽听确认，必要时更新 metadata。
3. 继续扩充来源集和片段量，达到完整数据集规模后再发布正式 splits 版本。
4. 每次更新数据后重新计算音频哈希并回下载校验。
5. 更新本页的版本和上传 commit。
