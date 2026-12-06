# Lalalala Pipipipi for Codex

**Turn your favorite VTuber into a cute Lalalala Pipipipi loop.**

This project helps VTuber fans make short animations from one image of their oshi. Give Codex **the GitHub link, a character image, and a prompt** to carry the job from drawing poses through review and rendering.

[한국어](../../README.md) · **English** · [日本語](../ja/README.md) · [简体中文](../zh-CN/README.md)

[Quick start](#quick-start) · [Rendered output](#rendered-output) · [Production guide](guide.md) · [Sources and rights](#sources-and-rights)

---

## Quick start

Attach one character image in Codex and paste the prompt below. The MP4 uses the bundled WAV by default. Attach a file to use a different soundtrack.

```text
https://github.com/sevendays52/lalalala-pipipipi-codex-pipeline

Use my image for the character design and the repository’s source video frames for the drawing style.
Follow this repository’s AGENTS.md
to make the full Lalalala Pipipipi video with the default 6·7 scene.
Export an MP4 and a looping GIF. Use my attached audio for the MP4 if provided. Otherwise, use the local soundtrack from the instructions.
Show me the finished files and their paths.
```

Use Codex with image generation, Python 3.10 or later, [`uv`](https://docs.astral.sh/uv/), and [FFmpeg](https://ffmpeg.org/). The default soundtrack is stored at `assets/audio/reference-audio.wav`. With no audio available, the MP4 and looping GIF are silent. [Audio setup](../../assets/audio/README.md)

## Rendered output

| Input · One image | Rendered output |
| :---: | :---: |
| ![Attached character image of dogcake](../../assets/demo/dogcake-input.png) | ![Looping GIF made from the attached image](../../assets/demo/lalalala-pipipipi.gif) |

**GIF production setup** · Made with GPT-6.2 Sol Medium on the ChatGPT Plus plan.

**Character design credit** · Based on the avatar design of South Korean virtual streamer **dogcake (독케익)**. [dogcake on CHZZK](https://chzzk.naver.com/b68af124ae2f1743a1dcbf5e2ab41e0b) · [Open the rendered GIF](../../assets/demo/lalalala-pipipipi.gif)

## What Codex does

1. **Plan** · Read the repository’s `AGENTS.md` and the guide for your language, then identify the character design and scene poses.
2. **Draw and review** · Compare a megaphone pilot with the source frame before drawing the remaining poses and props. Check the style and motion in each scene, and redraw individual cells or layers that need work. [Pilot workflow](guide.md#pilot-frame-for-the-drawing-style)
3. **Render** · Assemble the 30 fps timeline with FFmpeg and save the result in `output/<job>/`.

### Optional exports

The full video includes the 6·7 gesture by default. Use one of these instructions to request the bell version or a single scene.

| Output | Ask Codex |
| --- | --- |
| Full bell version | “Replace the 6·7 scene with the bell scene.” |
| One scene | “Make only the [motion name] scene as a looping GIF.” |

For CLI commands and scene-by-scene adjustments, see the [English production guide](guide.md). [All languages](../README.md) · [Contributing](../../CONTRIBUTING.md)

## Sources and rights

- **Visual style and motion** are based on a Bilibili edit featuring Aemeath from *Wuthering Waves*. [Reference video](https://www.bilibili.com/video/BV1CGn36xEhL/)
- **MP4 soundtrack** uses the audio you attach or specify, falling back to the default local WAV. [Audio setup](../../assets/audio/README.md)

The repository includes the edit used to time the preset and the WAV extracted from it. Rights belong to their respective holders. [Source MOV](../../assets/reference/source/reference.mov) · [Default WAV](../../assets/audio/reference-audio.wav) · [Full credits and rights](guide.md#sources-and-rights)

## License

The original code, presets, and documentation in this repository are licensed under the MIT License. Third-party reference video, audio, and character demo files in `assets/` are excluded from the MIT License and remain the property of their respective rights holders. See [LICENSE](../../LICENSE) for the full scope and removal request details.
