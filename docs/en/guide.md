# Production guide

[Project home](README.md) · [Documentation](../README.md) · [AGENTS.md](../../AGENTS.md)

Turn a character image into a new version of the Lalalala Pipipipi meme. Codex draws the chibi poses and props. Python and FFmpeg assemble them into a video with audio and a looping GIF, timed to the reference clip.

## Quick start

Install Python 3.10 or later, [`uv`](https://docs.astral.sh/uv/), and [FFmpeg](https://ffmpeg.org/). Codex uses its image generation tool to draw the artwork.

1. Watch the [Aemeath video on Bilibili](https://www.bilibili.com/video/BV1CGn36xEhL/) for chibi styling, framing, and bounce. The 6·7 gesture appears around 0:03–0:05. Use the pose and prop instructions in `plan` for scenes that differ from the Bilibili edit. [Prepare a visual reference](../../assets/reference/README.md)
2. The MP4 automatically uses the bundled `assets/audio/reference-audio.wav`, which is aligned to the 19.67-second timeline. To use a different soundtrack, attach a file or specify its local path. [Audio setup](../../assets/audio/README.md)
3. Attach one character image in Codex and paste the [quick-start prompt](README.md#quick-start). `plan` reports the visual reference in `reference_url`.

## Pilot frame for the drawing style

For the full video, use the first megaphone frame from the bundled MOV. Run the command below and attach only `assets/reference/frames/frame-000.png` as the visual input to the image generator. Fill in `[design features]` using the hair shape and color, eye color, outfit, and accessories visible in the user's image.

```sh
uv run pipeline.py references --motion megaphone
```

```text
Draw one megaphone shot using the attached source frame for the drawing style and composition.
The character design is [design features]. Simplify those features to the same level as the source.
Match the low slanted eye line, rounded upper lids, tiny catchlights, simple iris color shapes, and small flat mouth. Use broad hair shapes, a few short highlights, and soft colored outlines. Fill the frame with the head and crop the small torso at the bottom. Put the megaphone in the left foreground and keep the round hand detached, with no arm or sleeve. One square frame on solid black (#000000).
```

Compare the pilot with the source frame at the same size.

- **Composition.** Check the head size, the tilt between the eyes, the torso crop, and the size of the foreground megaphone.
- **Face.** Compare the shape of the eyelids and mouth. Simplify eyes with large areas of white or layered reflections.
- **Linework and shading.** Check for soft outlines and broad color shapes. Redraw only the areas with added strands, seams, or glossy shading. Confirm that the character's colors and accessories are still recognizable.

Save the checked frame as `workspace/jobs/<job>/style-pilot.png`. When generating a later scene, label **image 1 as the source for drawing style and composition, and image 2 as the pilot for character design and colors**. Reuse the same written design features. For an action with no matching source shot, use a nearby source frame for style and follow `plan` for pose and props. To repair one cell, attach that cell and its source frame, then specify what to change and preserve.

## Work by scene

| Motion | Poses | Props |
| --- | ---: | --- |
| `megaphone` | 3 | Draw in the sheet. |
| `bell` (optional) | 3 | Draw in the sheet. |
| `button` | 2 | Optional `press_highlight` overlay |
| `lightsticks` | 3 | Draw in the sheet. |
| `head_pat` | 2 | `pat_hand`, `heart` |
| `glasses_wave` | 1 | `wave_glove` |
| `67` number gesture (default) | 1 | `six_hand`, `seven_hand` |

```sh
uv run pipeline.py register-design --job my-character --image /path/to/character.png
uv run pipeline.py plan --job my-character --motion button --lang en
uv run pipeline.py import-sheet --job my-character --motion button --image /path/to/button-sheet.png
uv run pipeline.py render --job my-character --motion button --format gif
```

The cell order in `plan` is top left, top right, bottom left, bottom right. Leave unused cells black. Import transparent props with `import-overlay --job <job> --motion <id> --overlay <id> --image <path>`. See [quality checks](#quality-checks) for drawing, review, and regeneration details.

### The 6·7 gesture

Follow the Bilibili clip and asset instructions listed by `plan --motion 67`. Put one front-facing pose in the top-left cell. Draw the yellow 6 and its hand, and the pink 7 and its hand, as two transparent layers. The renderer tilts and bounces the head while the two props rise in turn.

```sh
uv run pipeline.py render --job my-character --motion 67
uv run pipeline.py render --job my-character
uv run pipeline.py plan --job my-character --variant bell
uv run pipeline.py render --job my-character --variant bell
```

The first command exports the 6·7 scene on its own. The second renders the full default video with 6·7. To use the bell scene, pass `--variant bell` to both planning and rendering. The default WAV is used when `--audio` is omitted. Use `--silent` for a silent MP4 or `--format gif` for GIF only.

## Directory layout

| Path | Purpose |
| --- | --- |
| [`AGENTS.md`](../../AGENTS.md), [`docs/`](../README.md) | Codex workflow, art and motion instructions, and review |
| [`presets/`](../../presets/) | Pose IDs, reference frames, timelines, and motion tracks |
| [`assets/reference/`](../../assets/reference/README.md) | Local source in `source/`, extracted images in `frames/`, pose sheets in `sheets/`, and renderer tests in `examples/` |
| [`assets/audio/`](../../assets/audio/README.md) | Timeline-aligned WAV and local audio inputs |
| `workspace/jobs/<job>/` | Character designs, generated sheets, and transparent overlays |
| `output/<job>/` | MP4s and looping GIFs |

## Quality checks

1. Open the Bilibili `reference_url` reported by `plan` and use the optional pose sheets for comparison. Check hair, clothes, and accessories against the submitted design. Check the crop, face scale, and detached hands against the video and follow the preset for scene-specific props. Review the sheet order, black unused cells, and transparent edges.
2. Preview one motion at 30 fps. Keep the torso anchored where possible and check the rise, apex, fall, compression, and recovery. Check that moving props follow a coherent path and that stationary objects such as the button base hold their position. For 6·7, confirm that the lower torso stays anchored, the head tilts and bounces without hitting the top edge, and the hands and digits rise in turn without covering too much of the face.
3. Record an artwork problem by motion and pose or layer ID. Regenerate the affected artwork and reuse accepted cells. If the problem appears only during playback, inspect the cues, positions, rotation pivots, and timing first.
4. Keep the character in one still pose. Pivot the separate `wave_glove` around the base of the palm. Compare opposite ends of the wave and check that the eyes, expression, glasses, head, and body remain fixed outside the area swept by the hand.
5. Compare the new shot with the previous render and its neighbors. Check scene boundaries, MP4 audio timing, and the GIF loop before accepting the full export.

## Adjusting motion

In the [preset](../../presets/lalalala-pipipipi.json), `scenes` use zero-based frame ranges with an inclusive `start` and exclusive `end`. Cues pair a frame offset with a pose ID. Use extra poses for real silhouette or contact changes and a motion track for continuous bounce or tilt.

```sh
uv run pipeline.py render --job my-character --motion megaphone --motion-track presets/lalalala-bounce.json
```

The [6·7 motion track](../../presets/lalalala-67-bounce.json) is applied automatically at frame 77. The final scene uses [a separate hand track](../../presets/lalalala-wave.json). To customize the wave, keep the body rows at `[0, 0, 1, 1, 0]` and edit only `layer_motion.wave_glove`.

Track rows hold normalized x/y offsets, x/y scale, and rotation in degrees. `pinned` anchors a region of the pose, and `layer_motion` controls each overlay independently. `--gif-width 320` changes the GIF width while keeping the MP4 resolution and frame rate.

## Sources and rights

- **Avatar design in the README output** is based on the character design of South Korean virtual streamer **dogcake (독케익)**. [dogcake on CHZZK](https://chzzk.naver.com/b68af124ae2f1743a1dcbf5e2ab41e0b)
- Aemeath is a character from Kuro Games' *Wuthering Waves*. [Official character video](https://www.youtube.com/watch?v=H8gGJgMvr9w)
- The original song is Yorushika's “Matasaburō” (又三郎). [Official release information](https://yorushika.com/discography/detail/20/)
- Visual style and motion follow the Aemeath video that `心月狐の御者` posted on Bilibili on October 18, 2026. The 6·7 gesture appears around 0:03–0:05. The timeline and optional local pose sheets come from a separate 19.67-second edit used during development. [Aemeath video on Bilibili](https://www.bilibili.com/video/BV1CGn36xEhL/)
- MP4 uses the audio you specify, falling back to the default WAV in your workspace. The default WAV was extracted from the timeline MOV. [Audio setup](../../assets/audio/README.md)

Rights in the characters, videos, music, and recordings belong to their respective holders. The repository includes the timeline MOV and default WAV. Extracted frames, artwork, and renders stay in local directories. Public redistribution is subject to the permissions that apply to the relevant media. [Kuro Games fan creation guidelines](https://wutheringwaves.kurogames.com/p/en/produce.html)
