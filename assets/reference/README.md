# Pose references / 포즈 참고 자료

For the full-video pilot, extract the first megaphone frame from the bundled edit.

```sh
uv run pipeline.py references --motion megaphone
```

Use `assets/reference/frames/frame-000.png` as the only image in the pilot generation call, and describe the uploaded character's design in words. Run `uv run pipeline.py references` to extract the frames and sheets for the default timeline. Keep the corresponding source frame first when generating later scenes and use the checked pilot second for character continuity.

| Local path | Contents |
| --- | --- |
| [`source/reference.mov`](source/reference.mov) | The bundled edit used to time the preset and extract the default soundtrack. |
| `frames/` | Individual source frames, named `frame-NNN.png` with zero-based frame numbers. |
| `sheets/` | One 2×2 PNG per motion. Cells follow the pose order in `pipeline.py plan`; unused cells are black. |
| `examples/` | Reference frames and the assembled button sheet from `original-example`. |

The bundled timing clip has a bell scene where the [Bilibili Aemeath video](https://www.bilibili.com/video/BV1CGn36xEhL/) shows `67`, around 0:03–0:05. If that scene is unavailable, use the extracted megaphone frame as the drawing reference and `plan --motion 67` for pose and prop instructions.

원본 시트와 프레임은 로컬 참고 자료입니다. 새 캐릭터 렌더링에 사용할 생성 시트와 투명 소품은 `workspace/jobs/<job>/<motion>/`에 가져옵니다. [영상과 음악 출처](../../README.md#출처와-저작권)
