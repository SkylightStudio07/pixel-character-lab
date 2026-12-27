<h1 align="center">Pixel Character Lab</h1>

<p align="center">
  <a href="README.md">English</a> · <b>한국어</b>
</p>

<p align="center">
  <img src="docs/film-umbrella-courier-small-skills.gif" width="640" alt="작은 우산 배달부가 걷고, 탄을 막고, 드론을 밟고 튀고, 가로등에 매달렸다가 앉아 쉬는 영상">
</p>

액션 게임용 동작을 모두 갖춘 아니메풍 도트 캐릭터 '우산 배달부(Umbrella Courier)'를 두 가지 그림체로 만든 저장소입니다. 방향은 사람이 정하고, 언어 모델(Claude)이 캐릭터를 작은 글자 격자로 찍은 뒤 움직이는 코드까지 씁니다.

이미지 생성 모델은 쓰지 않았습니다. 모든 픽셀이 격자의 글자 하나나 짧은 그리기 코드에서 나오기 때문에, 어느 그림에서도 얼굴과 색과 비율이 그대로입니다.

<p align="center">
  <img src="docs/lineup.gif" width="696" alt="두 그림체의 우산 배달부가 같은 배율로 나란히 서 있는 모습">
</p>

| 버전 | 키 | 어울리는 게임 | 클립 |
|---|---|---|---|
| **[작은 우산 배달부](#작은-우산-배달부)** | 35px | 넓고 어두운 화면의 조용한 게임 | 15개 |
| **[우산 배달부](#우산-배달부)** | 48px | 카메라가 가까운 빠른 액션 | 14개 |

영상을 빼고도 클립 29개, 그림 612장입니다. 모두 실제 크기의 투명 PNG로 저장소에 들어 있습니다.

## 직접 해 보기

작은 우산 배달부로 편지를 부두 끝 우체통까지 나르는 짧은 스테이지입니다. **[브라우저에서 바로 하기](https://skylightstudio07.github.io/pixel-character-lab/play/)** (컴퓨터, 휴대폰). 들어가면 게임을 고르는 화면이 나옵니다. 다른 하나인 항구 경비대장은 더 길고 끝에 보스가 있습니다. 인터넷 없이 하려면 저장소를 받아 `play/index.html`을 여세요.

<p align="center">
  <a href="https://skylightstudio07.github.io/pixel-character-lab/play/courier.html"><img src="docs/play.gif" width="640" alt="직접 해 보는 스테이지: 드론을 밟고 튀고, 총알을 되돌리고, 가로등 두 개에 차례로 매달린다"></a>
</p>

| 키 | |
|---|---|
| ← → | 달리기, V를 같이 누르면 걷기 |
| Z | 점프. 공중에서 누르고 있으면 우산을 펴거나 가로등에 매달리기 |
| X | 치기. 공중에서는 드론을 밟고 튀기 |
| C | 막기. 총알을 되돌려 보내기 |
| Shift | 대시 |
| ↓ | 앉기, 편지 넣기 |
| M, R | 소리 켜고 끄기, 처음부터 |

WASD와 J, K, L, 게임패드, 터치 버튼으로도 됩니다.

아래 클립과 똑같은 그림을 씁니다. `play/export.py`가 그림을 한 장으로 모으고, 그림마다 보여 줄 시간과 위치, 움직이는 거리를 목록으로 적습니다. 다른 게임 엔진에서도 읽을 수 있습니다.

## 작은 우산 배달부

밤길을 걷는 조용한 게임에 맞춰 같은 소녀를 다시 그렸습니다. 우산 하나가 지팡이도 되고, 방패도 되고, 낙하산도 되고, 갈고리도 되고, 지붕도 됩니다.

<table align="center">
  <tr>
    <td align="center" valign="bottom"><img src="characters/umbrella-courier-small/out/walk.gif" width="96" alt="작은 우산 배달부, 걷기"><br><b>걷기</b><br>우산을 지팡이처럼</td>
    <td align="center" valign="bottom"><img src="characters/umbrella-courier-small/out/rest.gif" width="188" alt="작은 우산 배달부, 쉬기"><br><b>쉬기</b><br>우산 아래 앉아 반딧불이와 함께</td>
    <td align="center" valign="bottom"><img src="characters/umbrella-courier-small/out/glide.gif" width="240" alt="작은 우산 배달부, 활공"><br><b>활공</b><br>펼친 우산에 매달려 천천히</td>
  </tr>
</table>

<table align="center">
  <tr>
    <td align="center" valign="bottom"><img src="characters/umbrella-courier-small/out/guard.gif" width="288" alt="작은 우산 배달부, 막기"><br><b>막기</b><br>우산으로 탄을 되돌려 보내기</td>
    <td align="center" valign="bottom"><img src="characters/umbrella-courier-small/out/pogo.gif" width="286" alt="작은 우산 배달부, 밟고 튀기"><br><b>밟고 튀기</b><br>적을 차례로 밟으며</td>
  </tr>
</table>

<table align="center">
  <tr>
    <td align="center" valign="bottom"><img src="characters/umbrella-courier-small/out/swing.gif" width="376" alt="작은 우산 배달부, 매달리기"><br><b>매달리기</b><br>가로등에 걸고, 흔들리고, 놓으면서 우산을 펴기</td>
  </tr>
</table>

액션 동작도 전부 있고, 이어서 쓰는 데모 영상도 있습니다.

<table align="center">
  <tr>
    <td align="center" valign="bottom"><img src="characters/umbrella-courier-small/out/idle.gif" width="82" alt="작은 우산 배달부, 대기"><br><b>대기</b></td>
    <td align="center" valign="bottom"><img src="characters/umbrella-courier-small/out/run.gif" width="108" alt="작은 우산 배달부, 달리기"><br><b>달리기</b></td>
    <td align="center" valign="bottom"><img src="characters/umbrella-courier-small/out/jump.gif" width="122" alt="작은 우산 배달부, 점프"><br><b>점프</b></td>
    <td align="center" valign="bottom"><img src="characters/umbrella-courier-small/out/hurt.gif" width="114" alt="작은 우산 배달부, 피격"><br><b>피격</b></td>
  </tr>
</table>

<table align="center">
  <tr>
    <td align="center" valign="bottom"><img src="characters/umbrella-courier-small/out/dash.gif" width="286" alt="작은 우산 배달부, 대시"><br><b>대시</b></td>
    <td align="center" valign="bottom"><img src="characters/umbrella-courier-small/out/attack1.gif" width="270" alt="작은 우산 배달부, 공격 1"><br><b>공격 1</b></td>
  </tr>
</table>

<table align="center">
  <tr>
    <td align="center" valign="bottom"><img src="characters/umbrella-courier-small/out/attack2.gif" width="258" alt="작은 우산 배달부, 공격 2"><br><b>공격 2</b></td>
    <td align="center" valign="bottom"><img src="characters/umbrella-courier-small/out/attack3.gif" width="272" alt="작은 우산 배달부, 공격 3"><br><b>공격 3</b></td>
  </tr>
</table>

<table align="center">
  <tr>
    <td align="center" valign="bottom"><img src="characters/umbrella-courier-small/out/combo.gif" width="302" alt="작은 우산 배달부, 연속 공격"><br><b>연속 공격</b></td>
  </tr>
</table>

<p align="center">
  <img src="docs/film-umbrella-courier-small-scene.gif" width="640" alt="달리기, 대시, 3단 공격으로 드론을 부수는 데모 영상">
</p>

## 우산 배달부

먼저 만든 큰 버전입니다. 카메라에 더 가깝고, 머리가 더 길고, 이펙트도 더 큽니다. 기술 다섯 개는 모두 우산과 비에서 나왔습니다.

<p align="center">
  <img src="docs/film-umbrella-courier-skills.gif" width="640" alt="큰 우산 배달부가 드론을 상대로 기술 다섯 개를 쓰는 영상">
</p>

<table>
  <tr>
    <td width="260"><b>flurry</b><br>빠르게 여섯 번 찌른 뒤 긴 빛의 창으로 마무리합니다.</td>
    <td><img src="characters/umbrella-courier/out/flurry.gif" width="534" alt="우산 배달부, flurry"></td>
  </tr>
  <tr>
    <td width="260"><b>whirl</b><br>세 바퀴 돌며 떠오른 다음, 무릎 높이로 한 번 크게 벱니다.</td>
    <td><img src="characters/umbrella-courier/out/whirl.gif" width="486" alt="우산 배달부, whirl"></td>
  </tr>
  <tr>
    <td width="260"><b>boomerang</b><br>우산을 펴서 톱날처럼 던지고 다시 받습니다.</td>
    <td><img src="characters/umbrella-courier/out/boomerang.gif" width="482" alt="우산 배달부, boomerang"></td>
  </tr>
  <tr>
    <td width="260"><b>blink</b><br>사라졌다가 건너편에 서 있습니다. 베인 자국은 뒤늦게 나타납니다.</td>
    <td><img src="characters/umbrella-courier/out/blink.gif" width="440" alt="우산 배달부, blink"></td>
  </tr>
  <tr>
    <td width="260"><b>dive</b><br>뛰어올라 잠깐 활공하다가, 몸을 말고 떨어져 물기둥을 일으킵니다.</td>
    <td><img src="characters/umbrella-courier/out/dive.gif" width="510" alt="우산 배달부, dive"></td>
  </tr>
</table>

기본 액션 동작도 전부 있습니다.

<table align="center">
  <tr>
    <td align="center" valign="bottom"><img src="characters/umbrella-courier/out/idle.gif" width="146" alt="우산 배달부, 대기"><br><b>대기</b></td>
    <td align="center" valign="bottom"><img src="characters/umbrella-courier/out/run.gif" width="132" alt="우산 배달부, 달리기"><br><b>달리기</b></td>
    <td align="center" valign="bottom"><img src="characters/umbrella-courier/out/jump.gif" width="178" alt="우산 배달부, 점프"><br><b>점프</b></td>
    <td align="center" valign="bottom"><img src="characters/umbrella-courier/out/hurt.gif" width="164" alt="우산 배달부, 피격"><br><b>피격</b></td>
  </tr>
</table>

<table align="center">
  <tr>
    <td align="center" valign="bottom"><img src="characters/umbrella-courier/out/dash.gif" width="296" alt="우산 배달부, 대시"><br><b>대시</b></td>
    <td align="center" valign="bottom"><img src="characters/umbrella-courier/out/attack1.gif" width="346" alt="우산 배달부, 공격 1"><br><b>공격 1</b></td>
  </tr>
</table>

<table align="center">
  <tr>
    <td align="center" valign="bottom"><img src="characters/umbrella-courier/out/attack2.gif" width="312" alt="우산 배달부, 공격 2"><br><b>공격 2</b></td>
    <td align="center" valign="bottom"><img src="characters/umbrella-courier/out/attack3.gif" width="332" alt="우산 배달부, 공격 3"><br><b>공격 3</b></td>
  </tr>
</table>

<table align="center">
  <tr>
    <td align="center" valign="bottom"><img src="characters/umbrella-courier/out/combo.gif" width="364" alt="우산 배달부, 연속 공격"><br><b>연속 공격</b></td>
  </tr>
</table>

<p align="center">
  <img src="docs/film-umbrella-courier-scene.gif" width="640" alt="달리기, 대시, 3단 공격으로 드론을 부수는 데모 영상">
</p>

## 만드는 방법

버전마다 작은 글자 격자 13개나 15개로 되어 있습니다. 글자 하나가 픽셀 하나이고, 글자마다 색이 하나씩 정해져 있습니다. 색은 큰 버전이 15가지, 작은 버전이 20가지입니다. 아래는 작은 배달부의 머리를 실제로 입력한 그대로입니다.

```text
.....bbbbbb......
...bbbbbbbbbb....
..bbbbbbbbbbbb...
.bbbbbbbbbbbbbb..
.bbkbbbbbbbbbbb..
.bbkbbbbbbbbbbbb.
.bbkbbbbbbbbbbbb.
.kbkbbbbkbbbbbkb.
.kbkbbbkkkbbbkkb.
.kbkkdEEEddEEkkb.
.kkbkEWXssWXdkkb.
..kbksWTssWTdkb..
..kbkdssssssdkb..
...kkk.ddd..kb...
```

도구가 이 격자를 뼈대를 따라 구부리고, 머리카락과 옷자락은 줄에 매답니다.

<p align="center">
  <img src="docs/how.png" width="763" alt="왼쪽은 글자 격자, 가운데는 뼈대와 머리카락 줄, 오른쪽은 완성된 그림">
</p>

- **머리는 절대 돌리지 않습니다.** 이 크기에서 돌리면 눈이 얼굴에서 밀려납니다. 그래서 위, 정면, 아래를 보는 머리를 따로 그립니다.
- **머리카락과 옷자락은 물리로 따라옵니다.** 프레임마다 그리지 않아도 달리면 뒤로 날리고, 떨어지면 떠오르고, 멈추면 가라앉습니다.
- **공격할 때 휘두르는 과정은 그리지 않습니다.** 짧은 준비 동작 다음 그림 한 장에 칼이 지나간 길을 통째로 보여 주고, 그 궤적이 닳아 없어집니다.
- **그림마다 보여 주는 시간이 다릅니다.** 번쩍이는 그림은 30ms, 큰 공격 직전의 정지는 80ms에서 200ms 사이입니다.
- **눈으로 보는 것도 작업입니다.** 고칠 때마다 모델이 확대한 결과를 보고 다시 손봅니다. 새 캐릭터나 새 그림체는 다른 모델에게도 검토를 받습니다.

## 실행해 보기

Python(3.12에서 확인), numpy, Pillow가 필요합니다.

```bash
git clone https://github.com/SkylightStudio07/pixel-character-lab.git
cd pixel-character-lab
pip install -r requirements.txt

python characters/umbrella-courier-small/build.py walk swing      # 고른 클립만. 이름을 빼면 전부
python gen/px_scene.py characters/umbrella-courier-small skills   # 이 페이지 맨 위의 영상
```

결과는 `characters/<이름>/out/`에 생깁니다.

- `walk.gif`: 보기 편하게 네 배로 키운 GIF
- `walk/00.png`, `01.png`, ...: 게임에 넣을 실제 크기의 투명 그림
- `walk/clip.json`: 그림마다 보여 줄 시간 (ms)

한 캐릭터의 PNG는 모두 340×178 캔버스를 함께 쓰고 바닥은 156행, 서 있는 자리는 146열입니다. 큰 기술 몇 개만 앞쪽 공간을 두려고 더 왼쪽에서 시작합니다.

## 내 캐릭터 만들기

이 저장소를 [Claude Code](https://claude.com/claude-code)로 열고 말로 부탁하면 됩니다.

> 새 도트 캐릭터 만들어 줘. 작살을 든 등대지기로.

그다음은 [pixel-action 스킬](.claude/skills/pixel-action/SKILL.md)이 이끕니다. 모델이 디자인 시트부터 쓰고, 격자를 그리고, 모든 동작을 뽑아서 살펴본 뒤 GIF를 보여 줍니다.

직접 만들 수도 있습니다. `characters/`에서 가장 비슷한 폴더를 복사해 `parts.py`의 격자를 다시 그리세요. 큰 기술은 `moves.py`에 넣습니다.

## 그림체 두 가지

| | 또렷한 눈 | 작은 달밤 |
|---|---|---|
| 예시 | 우산 배달부 | 작은 우산 배달부 |
| 어울리는 게임 | 카메라가 가까운 액션, 큰 이펙트 | 조용한 게임이나 탐험, 넓은 화면, 어두운 배경 |
| 키 | 48px, 약 2.7등신 | 35px, 2.5등신 |
| 얼굴 | 폭 10px, 움직이는 쪽으로 돌림 | 폭 8px, 거의 정면 |
| 머리카락 | 밝은색, 기본색, 그늘색에 짧은 윤기 | 넓고 평평한 색 띠 세 개 |

둘 다 외곽선, 입, 코가 없습니다. 자세한 규칙은 스킬에 있습니다.

## 한계

- 오른쪽을 보는 옆모습만 됩니다.
- 무기는 하나이고, 한 손이나 두 손으로 듭니다. 총을 쓰려면 코드를 고쳐야 합니다.
- 도구는 그리고 재기만 할 뿐 잘 그렸는지는 판단하지 못합니다. 누군가 직접 봐야 합니다.

## 폴더 안내

| 경로 | 내용 |
|---|---|
| `characters/<이름>/parts.py` | 캐릭터의 색, 격자, 뼈대, 머리카락 줄 |
| `characters/<이름>/moves.py` | 그 캐릭터만의 기술 (있는 경우) |
| `characters/<이름>/DESIGN.md` | 도트를 찍기 전에 쓴 디자인 시트 |
| `characters/<이름>/out/` | GIF, 전체 그림표, PNG |
| `gen/px_*.py` | 도구: 뼈대에 격자 입히기, 공통 동작, 데모 영상, 측정, 검토 |
| `.claude/skills/pixel-action/` | 모델이 따르는 작업 지침과 지금까지의 수정 기록 |
| `play/` | 게임을 고르는 화면, 우산 배달부 스테이지와 소리와 그것을 묶는 스크립트, 그리고 `play/captain/`의 항구 경비대장 |
| `docs/` | 이 페이지의 그림과 첫 실험 기록 |

`characters/`의 나머지 폴더는 시험용 캐릭터입니다.

## 라이선스

코드와 직접 만든 그림은 두 그림체의 우산 배달부까지 모두 [MIT 라이선스](LICENSE)입니다. 저작권 표시만 남기면 쓰고, 고치고, 팔아도 됩니다.

`play/`의 소리는 Stable Audio 3 Medium으로 만들었고 MIT에 포함되지 않습니다. 써도 되지만 생성형 AI 모델 학습에는 쓸 수 없습니다. [Stability AI 커뮤니티 라이선스](https://stability.ai/community-license-agreement)의 조건입니다.

초기 커밋에는 다른 사람의 캐릭터나 그림을 바탕으로 한 연습작도 있습니다. 이 라이선스에 포함되지 않습니다.
