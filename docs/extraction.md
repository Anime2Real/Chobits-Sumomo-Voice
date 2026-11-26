# 抽取与切分

- 版本：v0.1
- 日期：2026-11-26
- 状态：流程定义；未在真实素材上验证

## 1. 素材

- 使用你合法持有的《Chobits》动画媒体；不下载、不入库、不分享原片。
- 记录集数、版本（BD/DVD/Web）、时间码；同一数据集不混用不同版本。
- 只处理 Sumomo 出现的片段；不提取完整剧集或配乐。

## 2. 抽轨

```bash
python3 pipeline/extract_audio.py --episode e04 --video /path/to/ep04.mkv
```

输出 `build/episodes/e04.wav`：16 kHz / 16-bit / 单声道。`build/` 被 git 忽略。

## 3. 候选区间

- 人工播放整集音轨，定位 Sumomo 语音；前后留 100–200 ms。
- 单段 1–10 s；过长按停顿/语义切。
- 剔除配乐、音效、其他角色、旁白、重叠严重的片段。
- 写入 `build/candidates_reviewed.csv`（字段见 `docs/annotation.md`）。

## 4. 切片

```bash
python3 pipeline/cut_clips.py --candidates build/candidates_reviewed.csv \
  --episodes-dir build/episodes
```

输出 `dataset/audio/<clip_id>.wav`。脚本会校验实际时长与候选区间相差 ≤50 ms。

## 5. 命名

`clip_id = sumomo_e04_00667.42s`：集数 + 起始秒（5 位整数 + 两位小数）。同一集同一秒只允许一个片段；重复时改起始毫秒或丢弃。

## 6. 合规

- 原片、整集音轨、字幕不入库。
- 只保留角色语音片段与标注；见 [`../VOICE-TERMS.md`](../VOICE-TERMS.md)。
