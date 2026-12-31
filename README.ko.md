<h1 align="center">Pixel Character Lab</h1>

<p align="center">
  <a href="README.md">English</a> · <b>한국어</b>
</p>

<p align="center">
  <img src="docs/film-umbrella-courier-small-skills.gif" width="640" alt="작은 우산 배달부가 걷고, 탄을 막고, 드론을 밟고 튀고, 가로등에 매달렸다가 앉아 쉬는 영상">
</p>

액션 게임용 동작을 모두 갖춘 아니메풍 도트 캐릭터를 만드는 저장소입니다. 방향은 사람이 정하고, 언어 모델(Claude)이 캐릭터를 작은 글자 격자로 찍은 뒤 움직이는 코드까지 씁니다. 지금은 두 가지 그림체로 그린 '우산 배달부(Umbrella Courier)'와 '항구 경비대장(Harbour Captain)'이 있고, 둘 다 [브라우저에서 게임으로](#직접-해-보기) 해 볼 수 있습니다.

두 캐릭터의 게임용 도트에는 이미지 생성 모델을 쓰지 않았습니다. 모든 픽셀이 격자의 글자 하나나 짧은 그리기 코드에서 나오기 때문에, 어느 그림에서도 얼굴과 색과 비율이 그대로입니다. 크게 그린 [대화창 포트레잇](#대화창-포트레잇)만 생성한 그림에서 출발했습니다.

<p align="center">
  <img src="docs/lineup.gif" width="696" alt="두 그림체의 우산 배달부가 같은 배율로 나란히 서 있는 모습">
</p>

| 버전 | 키 | 어울리는 게임 | 클립 |
|---|---|---|---|
| **[작은 우산 배달부](#작은-우산-배달부)** | 35px | 넓고 어두운 화면의 조용한 게임 | 15개 |
| **[우산 배달부](#우산-배달부)** | 48px | 카메라가 가까운 빠른 액션 | 14개 |
| **[항구 경비대장](#항구-경비대장)** | 46px | 적과 싸우며 나아가는 액션 스테이지 | 23개 |

우산 배달부의 그림은 영상을 빼고도 클립 29개, 612장이고, 모두 실제 크기의 투명 PNG로 저장소에 들어 있습니다. 항구 경비대장의 그림은 게임 파일에 묶여 있습니다. 마지막에는 팬아트로 찍은 [아즈사](#팬아트-아즈사)도 있습니다.

## 직접 해 보기

**[브라우저에서 바로 하기](https://skylightstudio07.github.io/pixel-character-lab/play/)** (컴퓨터, 휴대폰). 들어가면 두 게임 중 하나를 고릅니다. 둘 다 클리어 시간을 겨루는 순위표가 있습니다. 인터넷 없이 하려면 저장소를 받아 `play/index.html`을 여세요.

### 우산 배달부 스테이지

부두 끝 우체통에 편지를 배달하는 짧은 스테이지입니다.

<p align="center">
  <a href="https://skylightstudio07.github.io/pixel-character-lab/play/courier.html"><img src="docs/play.gif" width="640" alt="직접 해 보는 스테이지: 드론을 밟고 튀고, 총알을 되돌리고, 가로등 두 개에 차례로 매달린다"></a>
</p>

| 키 | |
|---|---|
| ← → | 이동. V를 같이 누르면 걷기 |
| Z | 점프. 공중에서 길게 누르면 우산을 펴거나 가로등에 매달리기 |
| X | 공격. 공중에서는 드론 밟기 |
| C | 우산으로 막기. 총알을 되돌려 보내기 |
| Shift | 대시 |
| ↓ | 앉기, 편지 넣기 |
| M, R | 소리 켜고 끄기, 다시 시작 |

### 항구 경비대장 스테이지

비 오는 부두에서 밀수꾼을 쓰러뜨리며 나아가, 마지막에 보스 '심해의 잠수부'와 싸웁니다. 잘하면 40초쯤 걸립니다.

<p align="center">
  <a href="https://skylightstudio07.github.io/pixel-character-lab/play/captain/"><img src="docs/play-captain.webp" width="640" alt="항구 경비대장이 컨테이너 위에서 드론을 베고, 크레인 고리에 매달려 건너가고, 창고에서 총알을 막고, 잠수부와 싸우는 장면"></a>
</p>

| 키 | |
|---|---|
| ← → | 이동 |
| Z | 점프 |
| X | 베기. 연달아 누르면 4연속 공격 |
| C | 맞기 직전에 누르면 패링, 길게 누르면 방어 |
| Shift | 대시. 이어서 X를 누르면 돌진 베기 |
| V | 갈고리. 멀리 있는 적을 끌어오거나 고리에 매달리기 |
| B | 달 게이지가 차면 큰 기술. 제자리에서는 닻 내리기, 이동 중에는 교차베기, 방어 중에는 망토 뒤에서 |
| P, R | 일시정지, 다시 시작 |

두 게임 모두 WASD와 J, K, L, 게임패드, 터치 버튼으로도 됩니다.

게임은 아래 클립과 똑같은 그림을 씁니다. 우산 배달부는 `play/export.py`가 그림을 한 장으로 모으고, 그림마다 보여 줄 시간과 위치, 움직이는 거리를 목록으로 적습니다. 다른 게임 엔진에서도 읽을 수 있습니다.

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

## 항구 경비대장

밤 항구를 지키는 대장입니다. 작은 우산 배달부와 같은 그림체이고, 키가 더 크고 다리가 깁니다. 갈고리 달린 장대 하나로 베고, 쳐내고, 끌어당기고, 매달립니다.

<table align="center">
  <tr>
    <td align="center" valign="bottom"><img src="docs/captain/combo.gif" width="544" alt="항구 경비대장, 4단 베기"><br><b>4단 베기</b><br>횡베기와 종베기를 번갈아, 세 번째는 한 바퀴 돌며 벤다</td>
  </tr>
</table>

<table align="center">
  <tr>
    <td align="center" valign="bottom"><img src="docs/captain/cast.gif" width="382" alt="항구 경비대장, 갈고리"><br><b>갈고리</b><br>멀리 있는 적을 끌어온다</td>
    <td align="center" valign="bottom"><img src="docs/captain/parry.gif" width="166" alt="항구 경비대장, 패링"><br><b>패링</b><br>총알은 쏜 사람에게 돌아간다</td>
  </tr>
</table>

<table align="center">
  <tr>
    <td align="center" valign="bottom"><img src="docs/captain/dash.gif" width="312" alt="항구 경비대장, 대시"><br><b>대시</b></td>
    <td align="center" valign="bottom"><img src="docs/captain/mill.gif" width="174" alt="항구 경비대장, 방어"><br><b>방어</b><br>장대를 돌려 총알을 막는다</td>
  </tr>
</table>

<table align="center">
  <tr>
    <td align="center" valign="bottom"><img src="docs/captain/moon.gif" width="468" alt="항구 경비대장, 마지막 일격"><br><b>마지막 일격</b><br>보스를 쓰러뜨릴 때</td>
    <td align="center" valign="bottom"><img src="docs/captain/salute.gif" width="114" alt="항구 경비대장, 경례"><br><b>경례</b></td>
  </tr>
</table>

<table align="center">
  <tr>
    <td align="center" valign="bottom"><img src="docs/captain/idle.gif" width="98" alt="항구 경비대장, 대기"><br><b>대기</b></td>
    <td align="center" valign="bottom"><img src="docs/captain/walk.gif" width="114" alt="항구 경비대장, 걷기"><br><b>걷기</b></td>
    <td align="center" valign="bottom"><img src="docs/captain/run.gif" width="114" alt="항구 경비대장, 달리기"><br><b>달리기</b></td>
    <td align="center" valign="bottom"><img src="docs/captain/jump.gif" width="134" alt="항구 경비대장, 점프"><br><b>점프</b></td>
    <td align="center" valign="bottom"><img src="docs/captain/hurt.gif" width="130" alt="항구 경비대장, 피격"><br><b>피격</b></td>
  </tr>
</table>

### 큰 기술 여덟 가지

<p align="center">
  <img src="docs/captain-moves.webp" width="720" alt="항구 경비대장이 밤 부두에서 밀수꾼들에게 큰 기술 여덟 가지를 차례로 쓰는 장면">
</p>

기술마다 다른 기술에는 없는 그림이 한 장씩 있습니다. 교차베기, 닻 내리기, 망토 뒤에서는 게임에서도 쓸 수 있습니다.

<table align="center">
  <tr>
    <td align="center" valign="bottom"><img src="docs/captain/cross.gif" width="393" alt="항구 경비대장, 교차베기"><br><b>교차베기</b><br>두 번 그은 X가 공중에 남았다가 날아간다</td>
    <td align="center" valign="bottom"><img src="docs/captain/anchor.gif" width="304" alt="항구 경비대장, 닻 내리기"><br><b>닻 내리기</b><br>던져 올린 장대가 닻이 되어 떨어진다</td>
  </tr>
</table>

<table align="center">
  <tr>
    <td align="center" valign="bottom"><img src="docs/captain/veil.gif" width="369" alt="항구 경비대장, 망토 뒤에서"><br><b>망토 뒤에서</b><br>망토만 남은 자리에서 찌르기가 뚫고 나온다</td>
    <td align="center" valign="bottom"><img src="docs/captain/toss.gif" width="301" alt="항구 경비대장, 메치기"><br><b>메치기</b><br>갈고리로 걸어 등 뒤로 내리꽂는다</td>
  </tr>
</table>

<table align="center">
  <tr>
    <td align="center" valign="bottom"><img src="docs/captain/furrow.gif" width="376" alt="항구 경비대장, 고랑"><br><b>고랑</b><br>갈고리로 땅을 긁으며 달려 올려 벤다</td>
    <td align="center" valign="bottom"><img src="docs/captain/beacon.gif" width="324" alt="항구 경비대장, 등대"><br><b>등대</b><br>땅에 꽂은 장대를 잡고 돌며 찬다</td>
  </tr>
</table>

<table align="center">
  <tr>
    <td align="center" valign="bottom"><img src="docs/captain/wheel.gif" width="357" alt="항구 경비대장, 수레바퀴"><br><b>수레바퀴</b><br>몸째로 구르며 앞으로 벤다</td>
    <td align="center" valign="bottom"><img src="docs/captain/orbit.gif" width="366" alt="항구 경비대장, 밧줄 돌리기"><br><b>밧줄 돌리기</b><br>갈고리가 밧줄 끝에서 점점 넓게 돈다</td>
  </tr>
</table>

게임에서는 동작들을 더 잘게 나눠 50가지로 씁니다. 밀수꾼, 드론, 잠수부와 이펙트까지 합치면 그림이 714장이고, 4160px 길이의 스테이지와 조명도 전부 코드로 그렸습니다.

## 대화창 포트레잇

<p align="center">
  <img src="docs/dialogue.ko.gif" width="720" alt="비 오는 부두의 대화 장면. 항구 경비대장과 우산 배달부의 큰 도트 얼굴이 소포 꼬리표 모양 대화창에서 번갈아 말하고, 그 사이에 작은 도트 두 명이 서 있다">
</p>

두 캐릭터에는 대화 장면에 쓰는 큰 얼굴 그림도 있습니다. 높이는 200픽셀쯤, 색은 40가지 안팎입니다. 눈, 눈썹, 입이 따로 떨어져 있어서 바꿔 끼울 수 있고, 표정은 지금 아홉 개씩입니다. 말하는 동안 눈을 깜빡이고, 숨을 쉬고, 입을 움직입니다. 가운데 서 있는 작은 두 명은 게임에 나오는 도트입니다. 대화창은 말하는 사람 쪽을 가리키는 소포 꼬리표이고, 말하는 사람이 바뀌면 새 꼬리표가 헌 것을 밀어냅니다. 창은 코드로 그렸고, 글꼴은 [갈무리](https://github.com/quiple/galmuri)입니다. 이 장면은 견본이고, 게임에는 아직 대화가 없습니다.

포트레잇은 게임용 도트와 만드는 방법이 다릅니다. 게임용 도트의 디자인을 바탕으로 NovelAI Diffusion V5가 평평한 원화를 그리고, 스크립트가 그것을 적은 색의 픽셀로 바꿉니다. 그 위에 모델이 눈과 입을 글자 격자로 찍고, 머리카락 결, 옷 주름, 모자 휘장, 갈고리를 코드로 그려 넣었습니다.

## 팬아트: 아즈사

<p align="center">
  <img src="docs/azusa.gif" width="416" alt="이벤트 복장을 입은 블루 아카이브 아즈사의 도트. 총을 들어 쏘고 다시 내린다">
</p>

블루 아카이브의 아즈사(이벤트 복장)를 128×64 칸 안에 찍었습니다. 사격 동작은 그림 10장입니다. 위의 두 캐릭터와는 그림체가 달라서 외곽선과 입이 있고, 몸을 비스듬히 돌리고 섭니다.

만든 방법도 다릅니다. 얼굴 배치와 비율은 다른 사람이 만든 같은 게임 캐릭터의 도트를 따랐고, 자세는 이미지 생성 모델로 만든 그림을 밑그림으로 썼습니다. 그 위에 픽셀은 하나씩 직접 찍었습니다. 캐릭터의 권리는 원작사에 있고, 이 그림은 [MIT 라이선스에 포함되지 않습니다](#라이선스).

## 만드는 방법

우산 배달부는 버전마다 작은 글자 격자 13개나 15개로 되어 있습니다. 글자 하나가 픽셀 하나이고, 글자마다 색이 하나씩 정해져 있습니다. 색은 큰 버전이 15가지, 작은 버전이 20가지입니다. 아래는 작은 배달부의 머리를 실제로 입력한 그대로입니다.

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

## 로컬 도트·동작 연구

기존 캐릭터를 연구할 때는 참고 시트, 애니메이션, 그리는 코드를 `refs/study/<대상>/`에 모아 두세요.
예를 들어 Claude Code에 달리기에서 발이 땅에 닿는 시점과 상체 움직임을 비교하고, 타이밍을 조절한 뒤
두 버전을 같은 배율과 속도로 보여 달라고 요청할 수 있습니다. [pixel-action 스킬](.claude/skills/pixel-action/SKILL.md)은
제공한 시트의 얼굴, 등신, 색, 외곽선을 기준으로 삼습니다.

실험마다 하위 폴더를 따로 만드세요. Git은 `refs/`를 추적하지 않으므로 참고 그림과 연구 결과는 로컬에 보관됩니다.
공개 갤러리에는 우산 배달부와 항구 경비대장을 소개하고, 이런 연구에서 나온 그림은 아즈사 하나만 넣었습니다. 연구에서 얻은 수치, 타이밍, 제작 기법은 프로젝트 노트에 기록할 수 있습니다.

## 우산 배달부의 두 그림체

| | 또렷한 눈 | 작은 달밤 |
|---|---|---|
| 예시 | 우산 배달부 | 작은 우산 배달부 |
| 어울리는 게임 | 카메라가 가까운 액션, 큰 이펙트 | 조용한 게임이나 탐험, 넓은 화면, 어두운 배경 |
| 키 | 48px, 약 2.7등신 | 35px, 2.5등신 |
| 얼굴 | 폭 10px, 움직이는 쪽으로 돌림 | 폭 8px, 거의 정면 |
| 머리카락 | 밝은색, 기본색, 그늘색에 짧은 윤기 | 넓고 평평한 색 띠 세 개 |

둘 다 외곽선, 입, 코가 없습니다. 항구 경비대장도 작은 달밤으로 그렸고, 모자까지 46px, 약 3등신으로 키만 늘렸습니다. 자세한 규칙은 스킬에 있습니다.

## 공용 엔진의 한계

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
| `unity/PixelLight/` | 도트 맵용 [유니티 패키지](unity/PixelLight/README.ko.md): 계단식 빛, 벽 그림자, 띠로 끊긴 번짐 |
| `unity/PixelWeather/` | 도트 장면에 날씨를 입히는 [유니티 패키지](unity/PixelWeather/README.ko.md): 비, 젖은 바닥 반사, 눈과 발자국, 바람, 안개. [Wet Pixels](https://github.com/DeadInternetStudios/wet-pixels)를 옮긴 것 |
| `unity/PixelPalette/` | 색표 한 장으로 스프라이트의 색을 바꾸는 [유니티 패키지](unity/PixelPalette/README.ko.md): 적의 색 변형, 맞았을 때 번쩍임, 발끝부터 얼어붙기. 역시 Wet Pixels에서 옮긴 것 |
| `unity/PixelUI/` | 소포 꼬리표로 만든 제목, 전투 화면, 움직이는 포트레잇이 붙은 대화창, 일시정지, 환경설정, 결과, 순위표를 담은 [유니티 패키지](unity/PixelUI/README.ko.md): 전투 화면과 대화창은 모양이 세 가지씩 있고, 플레이어가 무엇을 고를 수 있는지 미리 정한다 |
| `docs/` | 이 페이지의 그림과 첫 실험 기록 |

`characters/`의 나머지 폴더는 시험용 캐릭터입니다.

## 라이선스

코드와 직접 만든 그림은 우산 배달부와 항구 경비대장까지 모두 [MIT 라이선스](LICENSE)입니다. 저작권 표시만 남기면 쓰고, 고치고, 팔아도 됩니다.

`play/`의 소리는 Stable Audio 3 Medium으로 만들었고 MIT에 포함되지 않습니다. 써도 되지만 생성형 AI 모델 학습에는 쓸 수 없습니다. [Stability AI 커뮤니티 라이선스](https://stability.ai/community-license-agreement)의 조건입니다.

`unity/PixelUI/`에 든 갈무리 글꼴(이민서)은 MIT가 아니라 [SIL Open Font License 1.1](unity/PixelUI/Runtime/Resources/PixelUI/Galmuri-LICENSE.txt)입니다.

`unity/PixelWeather/`의 날씨 계산과 `unity/PixelPalette/`의 색 바꾸기는 Wet Pixels를 옮긴 것으로, 저작권은 Dead Internet Studios(2026)에 있고 역시 [MIT](unity/PixelWeather/LICENSE.md)입니다.

아즈사(`docs/azusa.gif`)는 블루 아카이브의 캐릭터를 그린 비공식 팬아트이고 MIT에 포함되지 않습니다. 블루 아카이브와 캐릭터의 권리는 NEXON Games 등 원작 권리자에게 있습니다.

초기 커밋에는 다른 사람의 캐릭터나 그림을 바탕으로 한 연습작도 있습니다. 해당 연습작과 다른 사람이 만든 참고 자료는 이 프로젝트의 MIT 라이선스 적용 대상에서 제외됩니다.
