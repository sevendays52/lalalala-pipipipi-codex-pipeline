# Lalalala Pipipipi for Codex

**把你喜欢的虚拟主播做成可爱的「啦啦啦啦、哔哔哔哔」循环动画。**

这是一个面向 VTuber 粉丝的二创工具，用一张喜欢的主播的角色图制作短动画。把 **GitHub 仓库链接、角色图片和一条提示词**交给 Codex，它会绘制姿势、检查画面并导出成片。

[한국어](../../README.md) · [English](../en/README.md) · [日本語](../ja/README.md) · **简体中文**

[快速开始](#快速开始) · [实际输出](#实际输出) · [制作指南](guide.md) · [来源与版权](#来源与版权)

---

## 快速开始

在 Codex 中附上一张角色图片，然后粘贴下面的提示词。MP4 默认使用仓库附带的 WAV 音频。如需使用其他音频，请附上对应的文件。

```text
https://github.com/sevendays52/lalalala-pipipipi-codex-pipeline

请只沿用附件中的角色造型，并按照仓库原视频帧的画风绘制。
请根据本仓库 AGENTS.md 的说明，
制作包含默认 6·7 手势片段的「啦啦啦啦、哔哔哔哔」完整视频。
请导出 MP4 和循环 GIF。MP4 优先使用我附上的音频；如果没有附件，请使用说明中的本地音频。
请展示成品和文件路径。
```

需要具备图像生成功能的 Codex、Python 3.10 或更高版本、[`uv`](https://docs.astral.sh/uv/) 和 [FFmpeg](https://ffmpeg.org/)。默认音频位于 `assets/audio/reference-audio.wav`。没有可用音频时，会导出无声 MP4 和循环 GIF。[音频准备方法](../../assets/audio/README.md)

## 实际输出

| 输入 · 一张图片 | 实际输出 |
| :---: | :---: |
| ![附上的 독케익（dogcake）角色图片](../../assets/demo/dogcake-input.png) | ![根据附图制作的循环 GIF](../../assets/demo/lalalala-pipipipi.gif) |

**GIF 制作环境** · 使用 ChatGPT Plus 套餐和 GPT-6.2 Sol Medium 制作。

**角色设计来源** · 参考了韩国虚拟主播 **독케익（dogcake）** 的角色设计。[독케익 的 CHZZK 频道](https://chzzk.naver.com/b68af124ae2f1743a1dcbf5e2ab41e0b) · [打开生成的 GIF](../../assets/demo/lalalala-pipipipi.gif)

## Codex 会做什么

1. **制定计划** · 阅读 `AGENTS.md` 和对应语言的制作指南，确定角色外观与各场景的姿势。
2. **绘制与检查** · 先对照原帧检查扩音器场景的试画，再制作其他姿势和道具。逐个检查场景的画风与动作，并重画需要调整的图格或图层。[试画流程](guide.md#用试画确认画风)
3. **导出** · 用 FFmpeg 按 30 fps 合成，在 `output/<job>/` 下保存成片。

### 可选输出

完整版默认包含 6·7 手势。如需铃铛版或单独导出一个片段，可以按下表提出要求。

| 想做什么 | 可以这样说 |
| --- | --- |
| 带铃铛的完整版 | “把 6·7 手势换成摇铃铛的片段。” |
| 只做一个片段 | “只把[动作名称]片段做成循环 GIF。” |

CLI 用法与各片段的调整方法见[简体中文制作指南](guide.md)。[各语言文档](../README.md) · [贡献指南](../../CONTRIBUTING.md)

## 来源与版权

- **画风与动作**参考哔哩哔哩上以《鸣潮》角色爱弥斯为主角的剪辑视频。[参考视频](https://www.bilibili.com/video/BV1CGn36xEhL/)
- **MP4 音轨**优先使用用户附上或指定的音频，其次使用默认的本地 WAV。[音频准备方法](../../assets/audio/README.md)

仓库包含用于确定时间轴的剪辑和从中提取的 WAV。各媒体素材的权利归相应权利人所有。[原始 MOV](../../assets/reference/source/reference.mov) · [默认 WAV](../../assets/audio/reference-audio.wav) · [完整来源与权利说明](guide.md#来源与版权)

## 许可证

本仓库原创编写的代码、预设与文档采用 MIT 许可证。`assets/` 目录中包含的第三方参考视频、音频及角色演示素材不适用 MIT 许可证，其权利均归各自原权利人所有。详细适用范围与权利人删除请求说明请参阅 [LICENSE](../../LICENSE)。
