<h1 align="center">Pixel Character Lab</h1>

<p align="center">
  <a href="README.md">English</a> · <b>한국어</b>
</p>

<p align="center">
  <img src="docs/film-umbrella-courier-small-skills.gif" width="640" alt="작은 우산 배달부가 걷고, 탄을 막고, 드론을 밟고 튀고, 가로등에 매달렸다가 앉아 쉬는 영상">
</p>

액션 게임용 동작을 모두 갖춘 아니메풍 도트 캐릭터를 만드는 저장소입니다. 방향은 사람이 정하고, 언어 모델(Claude)이 캐릭터를 작은 글자 격자로 찍은 뒤 움직이는 코드까지 씁니다.

이 캐릭터들은 이미지 생성 모델로 그리지 않았습니다. 모든 픽셀이 격자의 글자 하나나 짧은 그리기 코드에서 나오기 때문에, 어느 그림에서도 얼굴과 색과 비율이 그대로입니다.

<p align="center">
  <img src="docs/lineup.gif" width="784" alt="네 캐릭터가 같은 배율로 나란히 서 있는 모습">
</p>

| 캐릭터 | 키 | 무기 | 클립 |
|---|---|---|---|
| **[작은 우산 배달부](#작은-우산-배달부)** | 35px | 접거나 펴서 쓰는 우산 | 15개 |
| **[우산 배달부](#우산-배달부)** (Umbrella Courier) | 48px | 검처럼 쓰는 접은 우산 | 14개 |
| **[건널목 창수](#건널목-창수)** (Gate Lancer) | 약 48px | 건널목 차단봉 | 10개 |
| **[등불 낭인](#등불-낭인)** (Lamp Ronin) | 약 50px | 장검 | 9개 |

영상을 빼고도 클립 48개, 그림 930장입니다. 모두 실제 크기의 투명 PNG로 저장소에 들어 있습니다.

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

액션 동작도 전부 있습니다.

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

<details>
<summary>달리기, 대시, 연속 공격 데모 영상</summary>

<table align="center">
  <tr>
    <td align="center" valign="bottom"><img src="characters/umbrella-courier-small/out/combo.gif" width="302" alt="작은 우산 배달부, 연속 공격"><br><b>연속 공격</b></td>
  </tr>
</table>

<p align="center">
  <img src="docs/film-umbrella-courier-small-scene.gif" width="640" alt="달리기, 대시, 3단 공격으로 드론을 부수는 데모 영상">
</p>

</details>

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

<details>
<summary>나머지 동작 모두 보기</summary>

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

</details>

## 건널목 창수

한밤중 철길의 건널목지기입니다. 차단봉을 그대로 창으로 씁니다. 필살기를 쓰면 머리에 단 등이 번갈아 깜빡이고, 차단봉이 내려오고, 야간 급행이 지나갑니다.

<p align="center">
  <img src="characters/gate-lancer/out/express.gif" width="680" alt="건널목 창수가 빛으로 된 열차를 부르는 장면">
</p>

<details>
<summary>나머지 동작 모두 보기</summary>

<table align="center">
  <tr>
    <td align="center" valign="bottom"><img src="characters/gate-lancer/out/idle.gif" width="140" alt="건널목 창수, 대기"><br><b>대기</b></td>
    <td align="center" valign="bottom"><img src="characters/gate-lancer/out/run.gif" width="154" alt="건널목 창수, 달리기"><br><b>달리기</b></td>
    <td align="center" valign="bottom"><img src="characters/gate-lancer/out/jump.gif" width="182" alt="건널목 창수, 점프"><br><b>점프</b></td>
    <td align="center" valign="bottom"><img src="characters/gate-lancer/out/hurt.gif" width="154" alt="건널목 창수, 피격"><br><b>피격</b></td>
  </tr>
</table>

<table align="center">
  <tr>
    <td align="center" valign="bottom"><img src="characters/gate-lancer/out/dash.gif" width="346" alt="건널목 창수, 대시"><br><b>대시</b></td>
    <td align="center" valign="bottom"><img src="characters/gate-lancer/out/attack1.gif" width="456" alt="건널목 창수, 공격 1"><br><b>공격 1</b></td>
  </tr>
</table>

<table align="center">
  <tr>
    <td align="center" valign="bottom"><img src="characters/gate-lancer/out/attack2.gif" width="356" alt="건널목 창수, 공격 2"><br><b>공격 2</b></td>
    <td align="center" valign="bottom"><img src="characters/gate-lancer/out/attack3.gif" width="492" alt="건널목 창수, 공격 3"><br><b>공격 3</b></td>
  </tr>
</table>

<table align="center">
  <tr>
    <td align="center" valign="bottom"><img src="characters/gate-lancer/out/combo.gif" width="518" alt="건널목 창수, 연속 공격"><br><b>연속 공격</b></td>
  </tr>
</table>

<p align="center">
  <img src="docs/film-gate-lancer-scene.gif" width="640" alt="달리기, 대시, 3단 공격으로 드론을 부수는 데모 영상">
</p>

</details>

## 등불 낭인

짧고 뾰족한 머리, 넓은 소매, 아주 긴 목도리가 특징입니다. 배달부와 닮은 데가 하나도 없는 캐릭터도 같은 도구로 만들 수 있는지 확인하려고 그렸습니다.

<p align="center">
  <img src="docs/film-lamp-ronin-scene.gif" width="640" alt="달리기, 대시, 3단 공격으로 드론을 부수는 데모 영상">
</p>

<details>
<summary>나머지 동작 모두 보기</summary>

<table align="center">
  <tr>
    <td align="center" valign="bottom"><img src="characters/lamp-ronin/out/idle.gif" width="158" alt="등불 낭인, 대기"><br><b>대기</b></td>
    <td align="center" valign="bottom"><img src="characters/lamp-ronin/out/run.gif" width="130" alt="등불 낭인, 달리기"><br><b>달리기</b></td>
    <td align="center" valign="bottom"><img src="characters/lamp-ronin/out/jump.gif" width="168" alt="등불 낭인, 점프"><br><b>점프</b></td>
    <td align="center" valign="bottom"><img src="characters/lamp-ronin/out/hurt.gif" width="192" alt="등불 낭인, 피격"><br><b>피격</b></td>
  </tr>
</table>

<table align="center">
  <tr>
    <td align="center" valign="bottom"><img src="characters/lamp-ronin/out/dash.gif" width="296" alt="등불 낭인, 대시"><br><b>대시</b></td>
    <td align="center" valign="bottom"><img src="characters/lamp-ronin/out/attack1.gif" width="346" alt="등불 낭인, 공격 1"><br><b>공격 1</b></td>
  </tr>
</table>

<table align="center">
  <tr>
    <td align="center" valign="bottom"><img src="characters/lamp-ronin/out/attack2.gif" width="296" alt="등불 낭인, 공격 2"><br><b>공격 2</b></td>
    <td align="center" valign="bottom"><img src="characters/lamp-ronin/out/attack3.gif" width="332" alt="등불 낭인, 공격 3"><br><b>공격 3</b></td>
  </tr>
</table>

<table align="center">
  <tr>
    <td align="center" valign="bottom"><img src="characters/lamp-ronin/out/combo.gif" width="354" alt="등불 낭인, 연속 공격"><br><b>연속 공격</b></td>
  </tr>
</table>

</details>

## 만드는 방법

캐릭터 하나는 작은 글자 격자 11개에서 15개로 되어 있습니다. 글자 하나가 픽셀 하나이고, 글자마다 색이 하나씩 정해져 있습니다. 색은 모두 14가지에서 20가지입니다. 아래는 작은 배달부의 머리를 실제로 입력한 그대로입니다.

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

그다음은 [pixel-action 스킬](.claude/skills/pixel-action/SKILL.md)이 이끕니다. 모델이 디자인 시트부터 쓰고, 격자를 그리고, 모든 동작을 뽑아서 살펴본 뒤 GIF를 보여 줍니다. 건널목 창수도 처음에는 별도의 에이전트가 이 스킬을 보고 만들었습니다.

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
- 등불 낭인과 건널목 창수는 아직 예전의 좁은 눈 모양입니다.

## 폴더 안내

| 경로 | 내용 |
|---|---|
| `characters/<이름>/parts.py` | 캐릭터의 색, 격자, 뼈대, 머리카락 줄 |
| `characters/<이름>/moves.py` | 그 캐릭터만의 기술 (있는 경우) |
| `characters/<이름>/DESIGN.md` | 도트를 찍기 전에 쓴 디자인 시트 |
| `characters/<이름>/out/` | GIF, 전체 그림표, PNG |
| `gen/px_*.py` | 도구: 뼈대에 격자 입히기, 공통 동작, 데모 영상, 측정, 검토 |
| `.claude/skills/pixel-action/` | 모델이 따르는 작업 지침과 지금까지의 수정 기록 |
| `docs/` | 이 페이지의 그림과 첫 실험 기록 |

`characters/`의 나머지 폴더는 예전 연습작이고, 일부는 기존 캐릭터를 보고 그린 것입니다. 지금 도구에서는 쓰지 않습니다.

## 처음 모습

약 3주 전의 첫 시험작은 두건을 쓰고 서 있는 전령이었습니다. 48×48px, 그림 8장입니다.

<img src="artifacts/v3/idle.gif" width="144" alt="Moss Courier">

그때의 기록은 [docs/first-experiment.md](docs/first-experiment.md)에 있습니다.

## 라이선스

아직 라이선스 파일이 없습니다. 그림이나 코드를 가져다 쓰기 전에 먼저 물어봐 주세요.
