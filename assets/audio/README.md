# Audio / 음원

The bundled [reference-audio.wav](reference-audio.wav) comes from the [timeline clip](../reference/source/reference.mov) and is used automatically for MP4 sound. Override it with `render --audio <path>` for a different file. GIFs loop silently.

1. 저장소에 포함된 [reference-audio.wav](reference-audio.wav)를 기본 음원으로 사용합니다. `plan`의 `local_audio_exists`에서 파일 유무를 확인할 수 있습니다.
2. 음원 시작점을 영상 0프레임에 맞춥니다. 조정이 필요하면 30fps, 590프레임(약 19.67초) 타임라인에 맞춰 별도 WAV를 만들고 미리보기로 싱크를 확인합니다. 개별 장면은 전체 음원에서 해당 구간만 자동으로 사용합니다.
3. 이번 작업에만 다른 음원을 쓰려면 파일을 첨부하거나 로컬 경로를 알려주고 `--audio`로 지정합니다.

```sh
uv run pipeline.py render --job my-character
uv run pipeline.py render --job my-character --audio /path/to/other-audio.wav
```

`--silent`를 지정하면 기본 WAV가 있어도 무음 MP4를 출력합니다. 작업용 음원은 별도 파일에 보관하고 `--audio`로 지정합니다.
