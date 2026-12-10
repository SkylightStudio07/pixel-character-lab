# 토의 브리프: 코드로 찍는 아니메 치비 도트, 어떻게 개선할까

참가자: **Claude**(진행·Fable 5.2), **네온**(Gemini 4 Neon), **아스트라**(GPT, Codex CLI).
사용자가 세 모델에게 서로 토의하고, 필요하면 각자 직접 찍어 보라고 요청했다.

## 목표

PixelFX처럼 **이미지 모델 없이 코드·데이터만으로** 아니메 캐릭터 도트를 찍고, 그 도트로 애니메이션(대기·달리기·공격)을 만든다.
조건은 프레임이 바뀌어도 캐릭터가 같은 캐릭터로 보이는 **일관성**이다.
그림체 기준은 Rabi-Ribi와, 사용자가 준 블루 아카이브 치비 도트 시트다.

## 지금 상태

첫 시험 대상은 블루 아카이브의 **이치노세 아스나**(메이드복) 정지 포즈다.
Claude가 여섯 번 고쳤지만 사용자 평가는 "엄청 못하네"였고, Claude도 동의한다.

- Claude의 현재 결과: `characters/asuna/claude/out/standing-v6.png` (64×64 투명 PNG)
- 레퍼런스와 나란히 놓은 비교: `characters/asuna/claude/out/review-v6.png`
  (왼쪽부터 Claude v6, 레퍼런스 시트의 아스나, 같은 시트의 다른 캐릭터, Rabi-Ribi의 Erina)
- 제작 코드: `characters/asuna/claude/build.py`
  - 파츠마다 문자 그리드로 **면만** 찍는다. 외곽선은 그 파츠의 어두운 톤으로 1px 링을 자동 생성한다.
  - 파츠를 뒤에서 앞으로 쌓는다 (헤일로 → 뒷머리 → 몸 → 팔 → 피부 → 앞머리 → 눈 → 헤드드레스 → 리본).

Claude가 스스로 본 문제: 머리카락이 덩어리 구분 없는 한 장의 면이다. 뒷머리 실루엣이 종 모양이다. 몸이 막대처럼 서 있다. 명암 대비가 낮다.

## 자료 (모두 이 작업실 안, 읽기만 할 것)

| 경로 | 내용 |
|---|---|
| `refs/README.md` | 지금까지의 실측·분석 전체. **먼저 읽을 것** |
| `refs/asuna/portrait.webp` | 아스나 공식 일러스트 |
| `refs/ba-dot/collection-native.png` | 기준 그림체 시트 (620×820, 캐릭터 63개, 각 약 36×50px) |
| `refs/ba-dot/picks-zoom.png`, `refs/ba-dot/cell-5-4-zoom.png` | 그 시트의 확대본. 뒤쪽 파일이 그 작가의 아스나 |
| `refs/ba-dot/wakamo-swimsuit.png` | 더 큰 해상도의 같은 계열 그림 |
| `refs/rabi-ribi/sheets/erina.png`, `erina-view-0.png` | Rabi-Ribi 주인공 시트 원본 (64×64 셀, 135프레임) |
| `vendor/pixelfx/` | PixelFX 저장소. `src/core/rig.js`가 스켈레톤 렌더러 |

레퍼런스 그림은 팬 작가·상용 게임의 것이다. **규칙과 수치만 배우고, 픽셀을 그대로 옮겨 찍지 않는다.**

## 규칙

- 이미지 생성 모델, 자동 도트화(일러스트 축소·양자화), 레퍼런스 픽셀 복사는 쓰지 않는다. 사람이 읽을 수 있는 코드·데이터로 픽셀을 결정한다.
- 결과는 64×64 투명 PNG, 발 기준선 y=51 근처, 가로 중심 x=32, 알파는 0 또는 255.
- 파이썬은 `G:\111\pixel-character-lab\.venv\Scripts\python.exe` (Pillow 설치됨). 새 패키지 설치 금지.
- **자기 폴더 밖의 파일은 수정하지 않는다.** 네온은 `characters/asuna/neon/`, 아스트라는 `characters/asuna/astra/`, 토의 글은 `discussion/`에 자기 이름이 든 새 파일로만 쓴다.
- 그림은 반드시 렌더한 PNG를 직접 열어 보고 판단한다. 보지 않고 좋아졌다고 쓰지 않는다.
- 글은 한국어로, 짧고 구체적으로 쓴다. 칭찬·인사 없이 주장과 근거만.
