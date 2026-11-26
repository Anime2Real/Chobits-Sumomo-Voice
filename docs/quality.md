# 质检与验收

- 版本：v0.1
- 日期：2026-11-26
- 状态：清单定义；未在真实数据上执行

## 1. 自动检查

```bash
python3 tools/validate.py
```

覆盖：

- `metadata.csv` 表头/字段/数值/重复 `clip_id`/命名一致性；
- `metadata_tts.csv` 与 `metadata.csv` 文件名、文本一一对应；
- `splits/*.csv` 覆盖全部片段、无重复、同集不跨 split；
- `dataset/audio/` 存在时：16 kHz、单声道、16-bit、时长与元数据相差 ≤50 ms；
- `transcripts.csv` 存在时：字段、集数范围、`in_dataset` 与片段重叠互查。

## 2. 人工检查

- 随机 10% 复听：说话人、转写、情绪、质量。
- 全部 `quality=A` 片段至少听一遍。
- 检查削波、爆音、强音乐、其他角色串入。
- 去重：相同台词/近重复只留最好的一条。

## 3. 验收口径（V0）

| 项 | 判据 |
|---|---|
| 可追溯 | 每条片段能回到集数 + 时间码 + 来源 |
| 纯度 | 只含 Sumomo；不确定片段已丢弃 |
| 转写 | 与音频一致；口癖保留；无字幕照抄 |
| 音频 | 16 kHz / 单声道 / 16-bit；无削波 |
| 切分 | 同集不跨 split；test 不参与训练 |
| 条款 | 无完整剧集/配乐/其他角色；数据集卡与条款齐全 |
| 规模 | 先 50–100 条试标，再决定全量；不虚报时长 |

## 4. 失败处理

- 字段错误：修 `metadata.csv` 或候选表，重跑 `build_dataset.py`。
- 音频缺失/时长不符：重切或修正区间；不要手改 `duration_ms`。
- split 泄漏：重跑 `build_dataset.py`；不要手改 splits。
- 权利方通知：停止分发并下架，见 [`../VOICE-TERMS.md`](../VOICE-TERMS.md)。
