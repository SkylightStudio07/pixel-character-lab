# 첫 실험: 이끼길 전령 (Moss Courier)

> 이 저장소의 첫 README를 옮긴 기록입니다. 아래 경로는 모두 저장소 루트 기준입니다. 지금 쓰는 방식은 [README.ko.md](../README.ko.md)에 있습니다.

2026-12-06 첫 실험. 기존 SpriteLab/ComfyUI/Live2D 서버를 기동하거나 수정하지 않는 별도 CPU 작업실입니다.

## 먼저 보기

`open-preview.bat`를 더블클릭하거나 `preview.html`을 기본 브라우저로 여세요.
이미지는 HTML 안에 포함되어 있어 인터넷·로컬 서버·fetch가 필요 없습니다.
재생/정지, 프레임 이동, 배율, 밝은/어두운/체커 배경, 실루엣, 픽셀 격자를 제공합니다.

- 현재 결과: `artifacts/v3/`
- 정지 원본: `standing.png` (48×48, 투명)
- Idle 시트: `idle.png` (384×48, 8프레임), `idle.json` (프레임 시간 포함)
- Idle GIF: `idle.gif` (정수 6배, 2.30초 루프)
- 편집본: `moss-courier.aseprite` (indexed, 12레이어)
- 개별 PNG: `frames/`, 검수용 파츠 PNG: `layers/`
- 소스: `source/moss-courier-v3.pxl`
- 검증 결과: `artifacts/v3/validation.json`
- 인계 묶음: `moss-courier-test.zip` (도구 실행 파일·가상환경 제외)

## 캐릭터

**이끼길 전령 / Moss Courier**. 청록 후드, 주황 스카프, 짧은 검을 든 오리지널 캐릭터입니다.
캔버스48×48, 실제 기준 그림29×38, 불투명 색20개, 왼쪽 위 조명, 기준선y42, 피벗(24,43).
코드와 명시적인 픽셀 배열을 LLM이 작성하고 pxl이 그대로 래스터화했습니다.
이미지 모델·영상 모델·자동 도트화·배경 제거는 사용하지 않았습니다.

PixelFX에서는 작은 픽셀 단위의 코드 제작과 렌더→관찰→수정 과정을 참고했습니다.
PixelFX의 캐릭터 그림이나 효과 코드를 복사하지 않았으며, PixelFX 자체도 설치하지 않았습니다.

## 다시 만들기

`rebuild.bat` 실행. 이 폴더의 `.venv`와 `vendor/pxl/pxl.exe`를 사용합니다.

```powershell
.venv/Scripts/python.exe build_character.py --revision v3
.venv/Scripts/python.exe build_preview.py
```

첫 파일은 Python 표준 라이브러리와 pxl만 사용합니다.
미리보기 생성·픽셀 검수는 Pillow12.0.0을 사용합니다(`requirements.txt`).
설치 도구는 공식 pxl v0.2.3 Windows x64이며 공개 SHA256SUMS와 대조했습니다.
기록: `vendor/pxl/install-record.json`. 시스템 PATH나 기존 AI 클라이언트 설정을 바꾸지 않았습니다.

## LLM 연결

현재 제작은 LLM→터미널→pxl CLI 경로입니다. 별도 LLM API를 연결하거나 키를 등록하지 않았습니다.
`mcp-config.example.json`에는 이 작업실 전용 MCP 설정 예제가 있습니다.
실제 stdio 초기화와 도구 목록, 기존 그림 읽기를 점검하고 바로 종료합니다. 상주 웹 서버는 없습니다.
다음 세션에서도 CLI로 곧바로 픽셀 수정이 가능하며, 전역 MCP 등록은 필수가 아닙니다.

## 검수와 한계

8프레임 공통20색·이진 알파·고정 발 영역·첫/끝 그림 동일·시트/개별 프레임 일치·GIF 표시시간을 확인합니다.
움직임을 되돌렸을 때 깜빡임 이외 원본 파츠가 정확히 같은 픽셀인지87건 비교합니다.
이 검사는 그림의 아름다움이나 애니메이션 자연스러움을 보증하지 않습니다.
현재는 서 있는 캐릭터와 제한된 idle만 만든 첫 시제품이며 걷기·공격은 미제작입니다.
자동 lint의 외딴 픽셀 경고는 눈·손·작은 하이라이트 등 의도한 세부를 포함하므로 별도 육안 판정이 필요합니다.

첫 세 차례 수정과 다음 실험 항목은 `LESSONS.md`에 있습니다.

참고: https://github.com/dunkbing/pxl · https://github.com/patch-gg/pixelfx/blob/main/docs/AUTHORING.md

미리보기 UI의 실제 브라우저 조작은 미검증입니다. 앱 내 브라우저가 file URL을 허용하지 않아 자동 확인을 중단했습니다. PNG/프레임/레이어/GIF 파일을 직접 검수했고, preview.html은 사용자가 기본 브라우저에서 열 수 있습니다. 이를 우회하기 위한 서버는 켜지 않았습니다.
