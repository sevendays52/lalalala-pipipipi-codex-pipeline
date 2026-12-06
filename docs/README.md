# Documentation

Choose a language for the quick start, production guide, and Codex pose instructions.

| Language | Quick start | Production guide | Style pilot | `plan --lang` |
| --- | --- | --- | --- | --- |
| 한국어 | [README](../README.md) | [제작 가이드](ko/guide.md) | [시범 컷 프롬프트](ko/guide.md#그림체-시범-컷) | `ko` |
| English | [README](en/README.md) | [Production guide](en/guide.md) | [Pilot prompt](en/guide.md#pilot-frame-for-the-drawing-style) | `en` |
| 日本語 | [README](ja/README.md) | [制作ガイド](ja/guide.md) | [試し描きのプロンプト](ja/guide.md#絵柄を確認する試し描き) | `ja` |
| 简体中文 | [README](zh-CN/README.md) | [制作指南](zh-CN/guide.md) | [试画提示词](zh-CN/guide.md#用试画确认画风) | `zh-CN` |

`plan --lang` controls the descriptions for poses, props, and artwork. Commands, JSON keys, motion IDs, and file paths are shared. The default language is Korean. Instructions authored in a custom preset are used as written when the text differs from the bundled preset.

## Project layout

| Path | Contents |
| --- | --- |
| [`AGENTS.md`](../AGENTS.md) | Codex entry point and project workflow |
| [`presets/`](../presets/) | Pose IDs, timing, and motion tracks shared by all languages |
| [`locales/`](../locales/) | English, Japanese, and Simplified Chinese plan catalogs. Korean is authored in the default preset. |
| [`assets/reference/`](../assets/reference/README.md) | Bundled timeline MOV, locally extracted frames, and per-motion sheets |
| [`assets/audio/`](../assets/audio/README.md) | Bundled timeline-aligned WAV and local audio inputs |
| `workspace/jobs/<job>/` | Character design, generated pose sheets, and transparent props |
| `output/<job>/` | Rendered MP4 and GIF files |

For changes to the language catalogs and documentation, see [Contributing](../CONTRIBUTING.md).
