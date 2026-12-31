<h1 align="center">Pixel Character Lab</h1>

<p align="center">
  <a href="README.md">English</a> · <b>한국어</b>
</p>

<p align="center">
  <img src="docs/film-umbrella-courier-small-skills.gif" width="640" alt="작은 우산 배달부가 걷고, 탄을 막고, 드론을 밟고 튀고, 가로등에 매달렸다가 앉아 쉬는 영상">
</p>

2D 도트 게임에 쓸 **유니티 패키지**와 **캐릭터**, 그리고 캐릭터를 만드는 **도구**를 모은 저장소입니다. 코드와 직접 만든 그림은 [MIT 라이선스](#라이선스)라서 상업 게임에도 쓸 수 있습니다.

| 들어 있는 것 | 하는 일 |
|---|---|
| **[Pixel Light](#pixel-light)** | 유니티 패키지. 움직이는 빛, 벽에 막히는 그림자, 빛 번짐 |
| **[Pixel Weather](#pixel-weather)** | 유니티 패키지. 비, 젖은 바닥에 비치는 모습, 눈과 발자국, 바람, 안개 |
| **[Pixel Palette](#pixel-palette)** | 유니티 패키지. 적의 색 변형, 맞았을 때 번쩍임, 발끝부터 얼어붙기 |
| **[Pixel UI](#pixel-ui)** | 유니티 패키지. 제목, 전투 화면, 대화창, 일시정지, 환경설정, 결과, 순위표 |
| **[풍경과 효과](#풍경과-효과)** | 달빛 비친 밤바다, 비 내리는 부두, 번개. 브라우저에서 코드가 실시간으로 그린 배경 |
| **[캐릭터](#캐릭터)** | 동작을 모두 갖춘 아니메풍 도트 캐릭터 둘과 대화창 포트레잇 |
| **[브라우저 게임](#브라우저-게임)** | 그 캐릭터를 움직여 보는 짧은 게임 두 개 |
| **[캐릭터 만들기](#캐릭터-만들기)** | 말로 부탁해 새 캐릭터를 만드는 Claude Code 스킬과 파이썬 도구 |

## 유니티 패키지

필요한 것만 골라 설치할 수 있습니다. 네 개 모두 Built-in과 URP 2D에서 돌고, 렌더러 설정이나 Renderer Feature는 필요 없습니다. 열어서 바로 돌려 볼 예제 장면도 하나씩 들어 있습니다. 한 장면에서 함께 쓸 수 있고, Light와 Weather와 Palette에는 직접 만든 셰이더에 넣을 함수도 있습니다.

설치는 Package Manager의 **Install package from git URL**에 각 항목의 주소를 넣으면 됩니다. Unity 6000.3과 Windows에서 확인했고, 모바일과 웹에서는 아직 돌려 보지 않았습니다.

### Pixel Light

<p align="center">
  <img src="docs/shots/light-door.png" width="400" alt="등불을 든 경비대장이 문을 지나며 작업실 벽을 계단식 빛으로 비추고, 문틀이 창고 쪽으로 그림자를 드리움">
  <img src="docs/shots/light-slash.png" width="400" alt="붉은 베기가 어두운 창고의 벽돌을 비추고, 선반이 그 빛을 막음">
</p>

- **계단식 빛:** 등불, 총구, 베기의 빛이 면의 방향에 맞춰 8단계로 끊겨 비칩니다. 한 화면에 16개까지 됩니다.
- **그림자:** 벽, 바닥, 닫힌 문이 빛을 막습니다. 문을 열면 빛이 새어 나갑니다.
- **빛 번짐:** 스스로 빛나는 것만 번집니다. 번진 빛도 단색 띠로 끊깁니다.
- **인물의 빛:** 캐릭터의 몸과 빛 쪽 가장자리 1px을 밝힐 수 있습니다. 처음에는 꺼져 있습니다.

벽돌 하나하나의 방향까지 빛을 받게 하려면 맵 그림을 네 장(완성색, 빛을 뺀 색, 면의 방향, 빛을 막는 자리)으로 준비합니다. 그런 그림이 없는 맵에는 막는 모양을 따로 놓고 셰이더에 빛을 더하면 됩니다. Color Space는 Gamma여야 합니다.

```text
https://github.com/SkylightStudio07/pixel-character-lab.git?path=/unity/PixelLight
```

[영상과 쓰는 법](unity/PixelLight/README.ko.md)

### Pixel Weather

<p align="center">
  <img src="docs/shots/weather-rain.webp" width="400" alt="비 오는 밤거리 영상. 젖은 바닥에 배달부와 자판기와 가게 불빛이 비치고, 돌풍에 깃발이 기울어짐">
  <img src="docs/shots/weather-snow.webp" width="400" alt="같은 거리에 눈이 쌓이는 영상. 등불 아래가 단계별로 밝고, 배달부 뒤로 발자국이 이어짐">
</p>

- **비:** 빗줄기, 튀는 물, 물결, 웅덩이가 나옵니다. 젖은 바닥에는 장면과 등불 빛이 비칩니다.
- **눈:** 바닥과 물건 윗면에 쌓이고, 밟으면 발자국이 남습니다. 직접 그린 눈과 고드름을 자라나게 할 수도 있습니다.
- **바람:** 돌풍이 지나가면 깃발, 간판, 나뭇잎이 움직이고 비가 기울어집니다. 낙엽은 발과 칼날에도 날립니다.
- **그 밖의 효과:** 비에 젖어 짙어지는 옷, 처마의 물방울, 먼 곳의 안개, 옆 물건의 색이 물드는 간접광이 있습니다.
- **게임과 연결:** 코드로 날씨를 서서히 바꾸고 돌풍을 일으킵니다. 어떤 자리에 비가 오는지, 바람이 얼마나 센지도 물어볼 수 있습니다.
- **쓸 수 있는 곳:** 비스듬히 내려다본 장면과 옆에서 본 장면에 모두 됩니다. 옆에서 본 장면에서는 반사와 발자국이 나오지 않습니다. 움직이는 배경 층 하나에만 입힐 수도 있습니다.

Color Space는 Gamma여야 합니다. 날씨 계산은 [Wet Pixels](https://github.com/DeadInternetStudios/wet-pixels)(Godot, MIT)를 옮긴 것입니다.

```text
https://github.com/SkylightStudio07/pixel-character-lab.git?path=/unity/PixelWeather
```

[영상과 쓰는 법](unity/PixelWeather/README.ko.md)

### Pixel Palette

<p align="center">
  <img src="docs/shots/palette-gang.png" width="400" alt="같은 스프라이트 시트를 쓰는 밀수꾼 네 명. 위에서는 한 명이 맞아서 하얗게 번쩍이고, 아래에서는 차례로 발끝부터 파랗게 얼어붙음">
  <img src="unity/PixelPalette/Documentation~/rows.png" width="400" alt="색표 여섯 줄과, 줄마다 달라지는 밀수꾼의 색">
</p>

- **색 변형:** 그림 한 벌에 작은 색표 PNG를 붙입니다. 색표의 줄마다 옷 색이 하나씩입니다.
- **번쩍임:** 맞았을 때 흰 줄로 바꿨다가 되돌립니다. 흰 그림을 따로 그리지 않아도 됩니다.
- **번지는 변화:** 색이 위, 아래, 왼쪽, 오른쪽으로 번집니다. 회색 그림을 한 장 그려 두면 어두운 곳부터 번집니다.
- **색표 만들기:** 그림을 고르고 메뉴를 누르면 쓰인 색을 모두 모아 색표를 만듭니다.
- **플레이어가 고르는 색:** 게임 중에 코드로 만든 색표도 바로 쓸 수 있습니다.

SpriteRenderer, Tilemap, 메시에 쓸 수 있고 UI의 Image에는 쓸 수 없습니다. Color Space는 Gamma와 Linear 모두 됩니다. 색을 찾아 바꾸는 계산은 Wet Pixels를 옮긴 것입니다.

```text
https://github.com/SkylightStudio07/pixel-character-lab.git?path=/unity/PixelPalette
```

[영상과 쓰는 법](unity/PixelPalette/README.ko.md)

### Pixel UI

<p align="center">
  <img src="docs/shots/ui-hud.ko.png" width="400" alt="전투 화면. 왼쪽 위에 체력 우표와 달 게이지, 아래에 보스 체력, 오른쪽 아래에 큰 기술 세 개">
  <img src="docs/shots/ui-talk.ko.png" width="400" alt="대화창. 항구 경비대장이 말하고 우산 배달부가 걱정스럽게 들음">
  <img src="docs/shots/ui-title.ko.png" width="400" alt="제목 화면">
  <img src="docs/shots/ui-result.ko.png" width="400" alt="새 기록 도장이 찍힌 결과 영수증">
</p>

전투 화면과 대화창은 모양이 세 가지씩 있습니다. 플레이어가 게임을 하다가 환경설정에서 바꿉니다.

<p align="center">
  <img src="docs/shots/ui-looks.ko.png" width="800" alt="왼쪽부터 붙인 꼬리표, 매단 꼬리표, 바탕 없음의 체력과 보스 체력. 맨 아랫줄은 소포 꼬리표, 뱃전 등, 빗물 턱 대화창">
</p>

- **화면 일곱 가지:** 제목, 전투 화면, 대화창, 일시정지, 환경설정, 결과, 순위표가 들어 있습니다.
- **설정:** 플레이어가 무엇을 고를 수 있는지는 설정 에셋 하나에서 정합니다. 고른 것은 저장됩니다.
- **전투 화면:** 체력, 게이지, 큰 기술, 보스 체력, 시간, 키 안내를 보여 줍니다.
- **대화창:** 포트레잇이 눈을 깜빡이고 말할 때 입을 움직입니다. 표정은 여덟 가지이고, 선택지를 넣을 수 있고, 직접 만든 인물로 바꿀 수도 있습니다.
- **입력과 소리:** 키는 게임이 읽어서 넘겨 줍니다. 소리 파일은 없지만, 소리를 낼 순간 열여섯 가지를 이벤트로 알려 줍니다.
- **언어와 글꼴:** 환경설정은 한국어와 영어로 나옵니다. 글꼴은 [갈무리](https://github.com/quiple/galmuri)이고 다른 것으로 바꿀 수 있습니다.
- **부품만 쓰기:** 테두리와 아이콘이 스프라이트로 나뉘어 있어, 필요한 것만 꺼내 다른 화면을 만들어도 됩니다.

640×360 화면에 맞췄고, 마우스와 터치는 없습니다.

```text
https://github.com/SkylightStudio07/pixel-character-lab.git?path=/unity/PixelUI
```

[영상과 쓰는 법](unity/PixelUI/README.ko.md)

## 풍경과 효과

<p align="center">
  <img src="docs/shots/scene-night-sea.webp" width="640" alt="밤바다 영상. 큰 달 아래 도시와 다리가 보이고, 달빛이 물결에 흔들리고, 탐조등이 하늘을 훑고, 부두 끝의 붉은 등이 깜박임">
</p>
<p align="center">
  <img src="docs/shots/scene-rain-pier.webp" width="400" alt="비 내리는 부두 영상. 불 켜진 초소와 '제4부두' 간판 위로 비가 내리고, 번개가 쳐서 하늘이 밝아짐">
  <img src="docs/shots/scene-ship.webp" width="400" alt="비를 맞는 화물선 영상. 선교와 둥근 창에 불이 켜져 있고, 가로등이 컨테이너를 비춤">
</p>

항구 경비대장 [브라우저 게임](#브라우저-게임)의 배경입니다. 코드로 그린 배경 그림 위에 비와 빛을 실시간으로 더합니다. 배경 그림에는 이미지 생성 모델을 쓰지 않았습니다.

- **밤바다:** 달빛이 물결을 따라 흔들리고, 부두 아래의 물은 위쪽 풍경을 일렁이며 비춥니다.
- **비:** 멀고 가까운 빗줄기가 세 겹으로 내리고, 빗방울이 바닥과 지붕에서 튑니다. 창고 안에는 들이치지 않습니다.
- **번개와 등불:** 번개가 치면 하늘과 부두가 함께 밝아집니다. 가로등과 창문의 불빛은 주변에 번집니다.
- **깊이:** 카메라가 움직이면 하늘, 도시, 크레인, 컨테이너가 서로 다른 속도로 지나갑니다.

영상은 인물과 글자를 빼고 찍었고, 탐조등과 붉은 등의 움직임은 영상에 맞게 조절했습니다. 외부 라이브러리 없이 WebGL2로 그리며, 코드는 [gl.js](play/captain/gl.js)와 [fx.js](play/captain/fx.js)에 있습니다. 유니티에서 비와 눈과 반사는 [Pixel Weather](#pixel-weather)로, 빛과 그림자는 [Pixel Light](#pixel-light)로 만들 수 있습니다.

## 캐릭터

<p align="center">
  <img src="docs/lineup.gif" width="640" alt="왼쪽부터 우산 배달부, 작은 우산 배달부, 항구 경비대장이 같은 배율로 서 있는 모습">
</p>

| 캐릭터 | 키 | 어울리는 게임 | 클립 |
|---|---|---|---|
| **[우산 배달부](docs/characters.ko.md#우산-배달부)** | 48px | 카메라가 가까운 빠른 액션 | 14개 |
| **[작은 우산 배달부](docs/characters.ko.md#작은-우산-배달부)** | 35px | 넓고 어두운 화면의 조용한 게임 | 15개 |
| **[항구 경비대장](docs/characters.ko.md#항구-경비대장)** | 46px | 적과 싸우며 나아가는 액션 스테이지 | 23개 |

**[동작 전체를 GIF로 보기](docs/characters.ko.md)**

사람이 방향을 정하고 언어 모델(Claude)이 글자 격자로 찍었습니다. 이 스프라이트에는 이미지 생성 모델을 쓰지 않았습니다.

- **기본 동작:** 대기, 달리기, 점프, 대시, 연속 공격, 피격은 셋 모두 있습니다.
- **고유 기술:** 우산 배달부는 우산과 비로 하는 기술 다섯 가지, 작은 우산 배달부는 활공, 막기, 밟고 튀기, 가로등에 매달리기, 항구 경비대장은 갈고리와 패링과 큰 기술 여덟 가지가 있습니다.
- **파일:** 우산 배달부 두 버전의 그림 612장은 [characters/](characters/)에 실제 크기의 투명 PNG로 있고, 그림마다 보여 줄 시간도 적혀 있습니다. 항구 경비대장의 그림은 게임 파일에 묶여 있습니다.

### 대화창 포트레잇

<p align="center">
  <img src="docs/dialogue.ko.gif" width="640" alt="비 오는 부두의 대화 장면. 항구 경비대장과 우산 배달부의 큰 도트 포트레잇이 소포 꼬리표 모양 대화창에서 번갈아 말함">
</p>

두 캐릭터에게는 높이 200px쯤 되는 큰 얼굴 그림도 있습니다. 눈과 눈썹과 입이 따로 나뉘어 있어, 표정을 바꾸고 눈을 깜빡이고 숨을 쉬고 말할 때 입을 움직입니다. [Pixel UI](#pixel-ui)에 표정 여덟 가지가 들어 있어 유니티에서 바로 쓸 수 있습니다.

스프라이트와 달리 원화는 이미지 생성 모델 NovelAI Diffusion V5가 그렸습니다. 그것을 스크립트로 픽셀로 바꾼 뒤 눈과 입은 글자 격자로, 머리카락 결과 옷 주름은 코드로 다시 그렸습니다.

### 팬아트: 아즈사

<p align="center">
  <img src="docs/azusa.gif" width="312" alt="블루 아카이브의 아즈사가 이벤트 복장으로 소총을 들어 쏘고 내리는 도트 그림">
</p>

블루 아카이브의 아즈사를 이벤트 복장으로 그린 팬아트입니다. 얼굴 배치와 비율은 다른 사람이 만든 같은 게임의 다른 캐릭터 스프라이트를 따랐고, 자세는 이미지 생성기의 그림을 밑그림으로 삼았습니다. 이 그림은 [MIT 라이선스가 아닙니다](#라이선스).

## 브라우저 게임

<p align="center">
  <a href="https://skylightstudio07.github.io/pixel-character-lab/play/courier.html"><img src="docs/play.gif" width="400" alt="우산 배달부 스테이지: 드론을 밟고 튀고, 총알을 되돌리고, 가로등에 매달림"></a>
  <a href="https://skylightstudio07.github.io/pixel-character-lab/play/captain/"><img src="docs/play-captain.webp" width="400" alt="항구 경비대장 스테이지: 컨테이너 위의 드론을 베고, 크레인 고리에 매달리고, 잠수부와 싸움"></a>
</p>

**[브라우저에서 바로 하기](https://skylightstudio07.github.io/pixel-character-lab/play/)**

- **우산 배달부:** 부두 끝 우체통에 편지를 배달하는 짧은 스테이지입니다.
- **항구 경비대장:** 비 오는 부두에서 밀수꾼과 싸우고, 마지막에 보스 '심해의 잠수부'를 만납니다. 잘하면 40초쯤 걸립니다.
- **공통:** 컴퓨터와 휴대폰에서 되고, 키보드, 게임패드, 터치 버튼을 쓸 수 있습니다. 클리어 시간을 겨루는 순위표가 있습니다. 인터넷 없이 하려면 저장소를 받아 `play/index.html`을 여세요.

<details>
<summary>조작키</summary>

| 키 | 우산 배달부 | 항구 경비대장 |
|---|---|---|
| ← → | 이동. V를 같이 누르면 걷기 | 이동 |
| Z | 점프. 공중에서 길게 누르면 우산을 펴거나 가로등에 매달리기 | 점프 |
| X | 공격. 공중에서는 드론 밟기 | 베기. 연달아 누르면 4연속 공격 |
| C | 우산으로 막기. 총알을 되돌려 보내기 | 맞기 직전에 누르면 패링, 길게 누르면 방어 |
| Shift | 대시 | 대시. 이어서 X를 누르면 돌진 베기 |
| V | | 갈고리. 멀리 있는 적을 끌어오거나 고리에 매달리기 |
| B | | 달 게이지가 차면 큰 기술. 제자리에서는 '닻 내리기', 이동 중에는 '교차베기', 방어 중에는 '망토 뒤에서' |
| ↓ | 앉기, 편지 넣기 | |
| M | 소리 켜고 끄기 | 소리 켜고 끄기 |
| P | | 일시정지 |
| R | 다시 시작 | 다시 시작 |

WASD와 J, K, L로도 됩니다.

</details>

## 캐릭터 만들기

이 저장소를 [Claude Code](https://claude.com/claude-code)로 열고 말로 부탁하면 됩니다.

> 새 도트 캐릭터 만들어 줘. 작살을 든 등대지기로.

[pixel-action 스킬](.claude/skills/pixel-action/SKILL.md)에 따라 모델이 디자인 시트를 쓰고, 도트를 찍고, 모든 동작을 뽑아 살펴본 뒤 GIF를 보여 줍니다. 모델이 글자 격자 열댓 개를 그리면, 도구가 그것을 뼈대에 붙여 움직입니다. 글자 하나가 픽셀 하나입니다.

<p align="center">
  <img src="docs/how.png" width="763" alt="왼쪽은 글자 격자, 가운데는 뼈대와 머리카락 줄, 오른쪽은 완성된 그림">
</p>

- **얼굴이 바뀌지 않습니다.** 같은 격자를 계속 쓰므로 모든 동작에서 얼굴, 색, 비율이 같습니다.
- **머리카락과 옷은 물리로 움직입니다.** 달리면 뒤로 끌리고, 떨어지면 떠오르고, 멈추면 가라앉습니다.
- **공통 동작이 따라옵니다.** 격자를 그리면 대기, 달리기, 점프, 대시, 피격, 3단 공격이 바로 나옵니다. 고유 기술은 따로 더합니다.
- **그림마다 시간이 다릅니다.** 번쩍임은 30ms, 큰 공격 직전의 멈춤은 80~200ms입니다.
- **살펴보는 도구:** 데모 영상 만들기, 확대해서 나란히 보기, 크기와 색 재기, 다른 모델에게 검토받기가 있습니다.
- **동작 연구:** 가지고 있는 스프라이트나 애니메이션을 `refs/study/`에 넣고, 발이 땅에 닿는 시점이나 타이밍을 비교해 달라고 할 수도 있습니다.

오른쪽을 보는 옆모습만 되고, 무기는 하나입니다. 총을 쓰려면 코드를 고쳐야 합니다. 잘 그렸는지는 사람이 직접 봐야 합니다.

### 직접 돌려 보기

Python(3.12에서 확인), numpy, Pillow가 필요합니다.

```bash
git clone https://github.com/SkylightStudio07/pixel-character-lab.git
cd pixel-character-lab
pip install -r requirements.txt

python characters/umbrella-courier-small/build.py walk swing      # 고른 클립만. 이름을 빼면 전부
python gen/px_scene.py characters/umbrella-courier-small skills   # 이 페이지 맨 위의 영상
```

결과는 `characters/<이름>/out/`에 생깁니다. 네 배로 키운 `walk.gif`, 게임에 넣을 투명 그림 `walk/00.png`, 그림마다 보여 줄 시간을 적은 `walk/clip.json`입니다.

손으로 만들려면 `characters/`에서 가장 비슷한 폴더를 복사해 `parts.py`의 격자를 다시 그리세요. 큰 기술은 `moves.py`에 넣습니다. 그림체 두 가지의 규격은 [캐릭터 문서](docs/characters.ko.md#두-그림체)에 있습니다.

## 폴더 안내

| 경로 | 내용 |
|---|---|
| `unity/` | 유니티 패키지 네 개 |
| `characters/` | 캐릭터마다 격자(`parts.py`), 고유 기술(`moves.py`), 디자인 시트(`DESIGN.md`), 완성된 그림(`out/`). 우산 배달부 둘을 뺀 나머지는 시험용입니다 |
| `gen/` | 캐릭터 도구(`px_*.py`)와 초기 실험 |
| `.claude/skills/` | 모델이 따르는 작업 지침. `pixel-action`은 캐릭터 전체, `snap-attack`은 한순간에 꽂히는 베기 |
| `play/` | 브라우저 게임. `export.py`는 우산 배달부의 그림을 한 장으로 모으고 시간과 위치를 목록으로 적어, 다른 엔진에서도 읽을 수 있게 합니다 |
| `docs/` | 이 페이지의 그림, [동작 목록](docs/characters.ko.md), [첫 실험 기록](docs/first-experiment.md) |
| `refs/` | 연구용 폴더. 직접 만들어 쓰고, Git이 추적하지 않아서 참고 그림이 올라가지 않습니다 |

## 라이선스

코드와 직접 만든 그림은 우산 배달부와 항구 경비대장까지 모두 [MIT 라이선스](LICENSE)입니다. 저작권 표시만 남기면 쓰고, 고치고, 팔아도 됩니다.

`play/`의 소리는 Stable Audio 3 Medium으로 만들었고 MIT에 포함되지 않습니다. 써도 되지만 생성형 AI 모델 학습에는 쓸 수 없습니다. [Stability AI 커뮤니티 라이선스](https://stability.ai/community-license-agreement)의 조건입니다.

`unity/PixelUI/`에 든 갈무리 글꼴(이민서)은 MIT가 아니라 [SIL Open Font License 1.1](unity/PixelUI/Runtime/Resources/PixelUI/Galmuri-LICENSE.txt)입니다.

`unity/PixelWeather/`의 날씨 계산과 `unity/PixelPalette/`의 색 바꾸기는 Wet Pixels를 옮긴 것으로, 저작권은 Dead Internet Studios(2026)에 있고 역시 [MIT](unity/PixelWeather/LICENSE.md)입니다.

아즈사(`docs/azusa.gif`)는 블루 아카이브의 캐릭터를 그린 비공식 팬아트이고 MIT에 포함되지 않습니다. 블루 아카이브와 캐릭터의 권리는 NEXON Games 등 원작 권리자에게 있습니다.

초기 커밋에는 다른 사람의 캐릭터나 그림을 바탕으로 한 연습작도 있습니다. 해당 연습작과 다른 사람이 만든 참고 자료는 이 프로젝트의 MIT 라이선스 적용 대상에서 제외됩니다.
