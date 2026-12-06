# 制作指南

[项目首页](README.md) · [文档索引](../README.md) · [AGENTS.md](../../AGENTS.md)

用一张角色图片制作你的「啦啦啦啦、哔哔哔哔」模因动画。Codex 负责绘制 Q 版角色的姿势和道具，Python 和 FFmpeg 按参考视频的节奏合成带音轨的 MP4 和循环 GIF。

## 快速开始

需要 Python 3.10 或更高版本、[`uv`](https://docs.astral.sh/uv/) 和 [FFmpeg](https://ffmpeg.org/)。插画由 Codex 的图像生成工具制作。

1. 观看[哔哩哔哩爱弥斯视频](https://www.bilibili.com/video/BV1CGn36xEhL/)，参考 Q 版画风、构图和弹动。6·7 手势在约第 3 至 5 秒出现。视频和预设编排有差异的片段，按 `plan` 的姿势与道具说明处理。[准备参考图](../../assets/reference/README.md)
2. MP4 会自动使用仓库附带的 `assets/audio/reference-audio.wav`，其音频已与 19.67 秒的时间轴对齐。如需使用其他音频，请附上文件或指定本地路径。[音频准备方法](../../assets/audio/README.md)
3. 在 Codex 中附上一张角色图片，粘贴[快速开始中的提示词](README.md#快速开始)。`plan` 的 `reference_url` 提供参考视频链接。

## 用试画确认画风

制作完整版时，使用仓库附带 MOV 中扩音器片段的第一帧。运行下方命令后，只将 `assets/reference/frames/frame-000.png` 作为视觉参考交给图像生成工具。把附件中的发型、发色、眼睛颜色、服装和配饰填入 `[造型特征]`。

```sh
uv run pipeline.py references --motion megaphone
```

```text
以附上的原视频帧为画风与构图参考，画一张扩音器场景。
角色外形是 [造型特征]。请把这些特征简化到和原帧相同的程度。
请对齐偏低且倾斜的眼睛位置、圆润的上眼睑、小亮点、简单的虹膜色块和小而扁平的嘴。头发用大块形状和少量短高光表现，轮廓使用柔和的有色线条。让头部占据画面，上身在画面底部裁切。扩音器位于左侧前景，圆手单独悬浮，省略手臂和袖子。纯黑（#000000）背景，正方形单帧。
```

将原帧和试画以相同尺寸并排比较。

- **构图**检查头部大小、两只眼睛的高度差、上身的裁切，以及前景扩音器的大小。
- **脸部**检查眼睑和嘴形。眼白范围过大或出现多层反光时，简化对应区域。
- **线条与明暗**检查柔和的轮廓与大色块。出现过多发丝、衣服缝线或强烈光泽时，只重画这些部分。确认指定的颜色和配饰依然清楚。

将检查通过的试画保存到 `workspace/jobs/<job>/style-pilot.png`。生成后续场景时，注明**图 1 是画风与构图参考，图 2 是角色造型和颜色参考**，并重复使用同一份造型说明。没有对应的原视频场景时，选用相近的原帧作画风参考，姿势与道具按 `plan` 制作。修正单个图格时，附上该图格和对应的原帧，指出需要修改和保留的部分。

## 按动作制作

| 动作 | 姿势数 | 道具 |
| --- | ---: | --- |
| `megaphone` 扩音器 | 3 | 画在姿势图表中。 |
| `bell` 铃铛（可选） | 3 | 画在姿势图表中。 |
| `button` 按钮 | 2 | 可选图层 `press_highlight` |
| `lightsticks` 应援棒 | 3 | 画在姿势图表中。 |
| `head_pat` 摸头 | 2 | `pat_hand`、`heart` |
| `glasses_wave` 眼镜与挥手 | 1 | `wave_glove` |
| `67` 数字手势（默认） | 1 | `six_hand`、`seven_hand` |

```sh
uv run pipeline.py register-design --job my-character --image /path/to/character.png
uv run pipeline.py plan --job my-character --motion button --lang zh-CN
uv run pipeline.py import-sheet --job my-character --motion button --image /path/to/button-sheet.png
uv run pipeline.py render --job my-character --motion button --format gif
```

`plan` 中图格的顺序为左上、右上、左下、右下。空余图格填黑色。使用 `import-overlay --job <job> --motion <id> --overlay <id> --image <path>` 导入透明道具图层。绘制和重新生成的细节见[质量检查](#质量检查)。

### 6·7 手势

根据 `plan --motion 67` 提供的哔哩哔哩视频和制作说明准备素材。左上格只画一张正面角色图。左侧黄色 6 和手、右侧粉色 7 和手分别画成两个透明图层。合成时，角色头部会轻轻左右倾斜并上下弹动，两边的数字和手交替抬起。

```sh
uv run pipeline.py render --job my-character --motion 67
uv run pipeline.py render --job my-character
uv run pipeline.py plan --job my-character --variant bell
uv run pipeline.py render --job my-character --variant bell
```

第一条命令单独导出 6·7 片段，第二条导出默认包含 6·7 的完整版。如需铃铛版，规划和导出时都加上 `--variant bell`。省略 `--audio` 时使用默认 WAV。无声 MP4 使用 `--silent`，只导出 GIF 时使用 `--format gif`。

## 目录结构

| 路径 | 用途 |
| --- | --- |
| [`AGENTS.md`](../../AGENTS.md)、[`docs/`](../README.md) | Codex 的工作流程、绘制与动作说明、检查标准 |
| [`presets/`](../../presets/) | 姿势 ID、参考帧、时间轴和动作轨道 |
| [`assets/reference/`](../../assets/reference/README.md) | 源视频 `source/`、提取图像 `frames/`、参考图表 `sheets/`、合成测试 `examples/` |
| [`assets/audio/`](../../assets/audio/README.md) | 与视频对齐的 WAV 和其他本地音频输入 |
| `workspace/jobs/<job>/` | 角色参考图片、生成的姿势图表和透明图层 |
| `output/<job>/` | MP4 和循环 GIF |

## 质量检查

1. 打开 `plan` 的 `reference_url` 观看哔哩哔哩视频，按需查看辅助姿势图。对照角色图检查发型、服装和配饰，对照视频检查构图、脸部大小与悬空的小手。道具按预设核对，并检查图格顺序、黑色空格和透明图层边缘。
2. 按 30 fps 单独预览动作。保持躯干稳定，检查上升、最高点、下降、落下时的挤压和回弹。按钮底座等固定道具应留在原位。6·7 片段里，检查头部左右倾斜并上下弹动时是否留有顶部余量，同时确认数字和手交替抬起且不会过多遮挡脸部。
3. 用动作、姿势 ID 或图层 ID 记录绘制问题，只重新生成有问题的部分。通过检查的图格可以继续使用。如果只有播放时出现抖动或间隙，先调整切换时机、位置、旋转中心与节奏。
4. 固定角色姿势，单独的 `wave_glove` 以手掌根部为支点左右转动。比较挥到两侧时的画面，确认手部运动范围之外的眼睛、表情、眼镜、头部和身体都保持不动。
5. 将修改后的片段与上一版以及前后镜头对照，检查转场、MP4 音画同步和 GIF 循环，再导出整段视频。

## 调整动作

[预设](../../presets/lalalala-pipipipi.json)里的 `scenes` 使用从 0 开始的帧编号。包含 `start`，不包含 `end`。`cues` 记录片段内的帧偏移和姿势 ID。轮廓或接触关系发生变化时，加一张姿势图。持续的弹动和倾斜用动作轨道调整。

```sh
uv run pipeline.py render --job my-character --motion megaphone --motion-track presets/lalalala-bounce.json
```

[6·7 动作轨道](../../presets/lalalala-67-bounce.json)从第 77 帧起自动应用。最后一幕使用[挥手轨道](../../presets/lalalala-wave.json)。调整挥手时，身体的参数保持为 `[0, 0, 1, 1, 0]`，只修改 `layer_motion.wave_glove`。

轨道每行记录 x/y 偏移、x/y 缩放和旋转角度。`pinned` 让画面中的某个区域保持固定，`layer_motion` 可以独立移动各道具图层。`--gif-width 320` 仅将 GIF 的宽度设为 320 像素。

## 来源与版权

- **README 实际输出中的角色**参考了韩国虚拟主播 **독케익（dogcake）** 的角色设计。[독케익 的 CHZZK 频道](https://chzzk.naver.com/b68af124ae2f1743a1dcbf5e2ab41e0b)
- 爱弥斯（Aemeath）是库洛游戏《鸣潮》中的角色。 [官方角色视频](https://www.youtube.com/watch?v=H8gGJgMvr9w)
- 原曲是ヨルシカ（Yorushika）的《又三郎》。 [官方发行信息](https://yorushika.com/discography/detail/20/)
- 画风和动作参考 `心月狐の御者` 于 2026 年 10 月 18 日在哔哩哔哩发布的爱弥斯视频。6·7 手势约在第 3 至 5 秒。项目的时间轴和辅助姿势图来自开发时使用的另一段 19.67 秒剪辑。[哔哩哔哩爱弥斯视频](https://www.bilibili.com/video/BV1CGn36xEhL/)
- MP4 优先使用用户指定的音频，其次使用工作目录中的默认 WAV。默认 WAV 从用来确定时间轴的 MOV 中提取。[音频准备方法](../../assets/audio/README.md)

角色、视频、音乐和录音的权利归各自权利人所有。仓库包含用于确定时间轴的 MOV 和默认 WAV。提取的画面、生成素材和成片保存在本地目录中。公开再分发需要遵循相关媒体的使用许可。 [库洛游戏二次创作指引](https://wutheringwaves.kurogames.com/p/en/produce.html)
