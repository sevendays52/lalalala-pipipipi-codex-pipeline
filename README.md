# Lalalala Pipipipi for Codex

**내 오시를 귀여운 라라라라 삐삐삐삐 밈으로.**

버튜버 팬이 좋아하는 오시의 캐릭터 이미지 한 장으로 짧은 애니메이션을 만드는 프로젝트입니다. Codex에 **GitHub 링크, 캐릭터 이미지, 프롬프트**를 주면 포즈 제작부터 검수와 출력까지 이어서 진행합니다.

**한국어** · [English](docs/en/README.md) · [日本語](docs/ja/README.md) · [简体中文](docs/zh-CN/README.md)

[빠른 시작](#빠른-시작) · [실제 출력물](#실제-출력물) · [제작 가이드](docs/ko/guide.md) · [출처와 저작권](#출처와-저작권)

---

## 빠른 시작

Codex에 캐릭터 이미지 한 장을 첨부하고 아래 프롬프트를 붙여 넣으세요. MP4에는 저장소에 포함된 기본 WAV가 자동으로 들어갑니다. 다른 음원을 쓰려면 파일을 첨부하세요.

```text
https://github.com/sevendays52/lalalala-pipipipi-codex-pipeline

첨부한 이미지에서 캐릭터 외형만 가져오고, 그림체는 저장소의 원본 영상 프레임을 기준으로 맞춰줘.
이 저장소의 AGENTS.md 지침에 따라
기본 6·7 장면을 포함한 라라라라 삐삐삐삐 전체 영상을 만들어줘.
MP4와 반복 GIF를 출력해줘. MP4에는 첨부 음원을 우선 사용하고, 첨부가 없으면 지침의 로컬 음원을 사용해줘.
완성 파일과 경로를 보여줘.
```

이미지 생성이 가능한 Codex 환경과 Python 3.10 이상, [`uv`](https://docs.astral.sh/uv/), [FFmpeg](https://ffmpeg.org/)가 필요합니다. 기본 음원은 `assets/audio/reference-audio.wav`에 있습니다. 사용할 음원이 없으면 무음 MP4와 반복 GIF를 출력합니다. [오디오 준비 방법](assets/audio/README.md)

## 실제 출력물

| 입력 이미지 1장 | 실제 출력물 |
| :---: | :---: |
| ![입력 이미지로 첨부한 독케익(dogcake) 캐릭터](./assets/demo/dogcake-input.png) | ![첨부 이미지를 바탕으로 제작한 반복 GIF](./assets/demo/lalalala-pipipipi.gif) |

**GIF 제작 환경** · ChatGPT Plus 요금제에서 GPT-6.2 Sol Medium을 사용했습니다.

**캐릭터 디자인 출처** · 대한민국 버추얼 스트리머 **독케익(dogcake)**의 캐릭터 디자인을 참고했습니다. [독케익 치지직 채널](https://chzzk.naver.com/b68af124ae2f1743a1dcbf5e2ab41e0b) · [출력 GIF 열기](./assets/demo/lalalala-pipipipi.gif)

## Codex가 하는 일

1. **작업 계획** · 저장소의 `AGENTS.md`와 요청 언어의 가이드를 읽고, 캐릭터 외형과 장면별 포즈를 정합니다.
2. **생성과 검수** · 메가폰 시범 컷을 원본과 대조한 뒤 포즈와 소품을 만듭니다. 장면마다 그림체와 움직임을 확인하고 문제가 있는 셀이나 레이어를 다시 그립니다. [시범 컷 지침](docs/ko/guide.md#그림체-시범-컷)
3. **출력** · FFmpeg로 30fps 타임라인에 합성하고 결과를 `output/<job>/`에 저장합니다.

### 선택 옵션

전체판은 6·7 손짓이 기본입니다. 종을 넣은 전체판이나 개별 장면이 필요하면 아래처럼 요청하세요.

| 원하는 출력 | 프롬프트에 넣을 말 |
| --- | --- |
| 종을 넣은 전체판 | “6·7 장면을 종 흔들기로 바꿔줘.” |
| 한 장면만 생성 | “[동작 이름] 장면만 반복 GIF로 만들어줘.” |

직접 CLI를 쓰거나 특정 동작을 조정하려면 [한국어 제작 가이드](docs/ko/guide.md)를 참고하세요. [언어별 문서](docs/README.md) · [기여 안내](CONTRIBUTING.md)

## 출처와 저작권

- **그림체와 움직임**은 《명조: 워더링 웨이브》의 에이메스가 등장하는 비리비리 편집본을 참고했습니다. [영상 출처](https://www.bilibili.com/video/BV1CGn36xEhL/)
- **MP4 음원**은 사용자가 첨부하거나 지정한 파일을 우선 사용하고, 그 외에는 작업 폴더의 기본 로컬 WAV를 사용합니다. [오디오 준비 방법](assets/audio/README.md)

타임라인의 기준이 된 편집본과 이 영상에서 추출한 WAV를 포함합니다. 각 자료의 권리는 해당 권리자에게 있습니다. [원본 MOV](assets/reference/source/reference.mov) · [기본 WAV](assets/audio/reference-audio.wav) · [상세 출처와 권리 안내](docs/ko/guide.md#출처와-저작권)

## 라이선스

직접 작성한 코드, 프리셋, 문서에는 MIT 라이선스가 적용됩니다. `assets/`에 포함된 제3자 참조 영상, 음원, 캐릭터 데모 파일은 MIT 라이선스 대상에서 제외되며 각 원저작권자에게 권리가 있습니다. 자세한 범위와 권리자 삭제 요청 안내는 [LICENSE](LICENSE)를 참고하세요.
