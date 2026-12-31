# Pixel UI

[English](README.md)

![싸우다가 환경설정을 열어 전투 화면과 대화창을 바꾸고, 바뀐 화면으로 이어서 싸운다](Documentation~/settings.ko.gif)

2D 도트 게임의 화면 표시를 담은 유니티 패키지입니다. 소포 꼬리표와 우표, 끈으로 만든 **제목**, **전투 화면**, 움직이는 **포트레잇**이 붙은 **대화창**, **일시정지**, **환경설정**, **결과**, **순위표**가 들어 있습니다. 전투 화면과 대화창은 모양이 세 가지씩 있습니다. 플레이어에게 무엇을 고르게 할지는 에셋 하나에서 미리 정하고, 플레이어는 게임을 하다가 환경설정에서 바로 바꿉니다.

| | 모양 |
|---|---|
| 전투 화면 | **Tag** 붙인 꼬리표: 구석에 꼬리표 하나, 보스 체력은 긴 꼬리표가 뜯겨 나간다 · **Hanging** 매단 꼬리표: 작은 꼬리표들이 줄에서 흔들린다 · **Bare** 바탕 없음 |
| 대화창 | **ParcelTag** 소포 꼬리표 · **ShipLamps** 뱃전 등 · **RainLedge** 빗물 턱 |
| 인물 | **Captain** 진홍, 달 · **Courier** 청록, 우산 |

640×360 도트 게임에 맞췄습니다. 색을 빼도 읽힙니다. 잃은 것이나 아직 못 쓰는 것은 어두워지기만 하는 게 아니라 모양이 다릅니다.

## 설치

Package Manager의 **Install package from git URL**에 `https://github.com/SkylightStudio07/pixel-character-lab.git?path=/unity/PixelUI`를 넣습니다. 이 폴더를 프로젝트의 `Packages/com.pixelcharacterlab.ui`로 복사해도 됩니다.

먼저 보고 싶으면 패키지의 **Samples** 탭에서 **Pier**를 가져와 `Pier.unity`를 열고 Play를 누릅니다. 방향키와 Z로 고르고 Esc로 돌아갑니다. 싸울 때는 X 베기, C 맞기, V 회복, B 큰 기술, T 대화, Tab 인물 바꾸기, Esc 일시정지입니다.

## 플레이어가 고를 것 정하기

1. Create > Pixel UI > **Style**로 에셋을 만듭니다. 이름은 `PixelUIStyle` 그대로 두고 `Resources`라는 폴더에 넣습니다.
2. 인스펙터에서 정합니다.

| 항목 | 뜻 |
|---|---|
| `hud`, `dialogue`, `textSpeed` | 처음 값 |
| `huds`, `dialogues`, `textSpeeds` | 플레이어가 고를 수 있는 것. **하나만 두면 환경설정에 그 줄이 나오지 않는다** |
| `portraits` | 대화창 옆에 인물을 세운다 |
| `captain`, `courier` | 그 자리에 직접 만든 포트레잇을 쓸 때. 비우면 패키지에 든 인물 |
| `clock`, `hints`, `shake` | `AskOn`, `AskOff`는 플레이어가 정하고 처음에 켜짐, 꺼짐. `AlwaysOn`, `AlwaysOff`는 만드는 쪽이 정한다 |
| `language` | 환경설정의 글, 한국어나 영어 |
| `body`, `bold`, `small` | 갈무리 말고 다른 글꼴을 쓸 때 |
| `saveAs` | 고른 것을 PlayerPrefs에 이 이름으로 저장한다. 비우면 저장하지 않는다 |

에셋이 없으면 패키지에 든 것을 씁니다. 모두 고를 수 있고, 처음 값은 붙인 꼬리표와 소포 꼬리표입니다. 패키지를 복사해 넣었다면 `Runtime/Resources/PixelUI/Style.asset`을 바로 고쳐도 됩니다.

나중에 선택지 하나를 빼면, 그것을 골라 두었던 플레이어는 처음 값으로 돌아갑니다.

## 쓰기

빈 오브젝트에 **Pixel UI > Pixel Screen**을 붙입니다. 지금 값만 알려 주면 바뀌는 모습은 알아서 그립니다.

```csharp
using System.Collections; using PixelUI; using UnityEngine;

public class UIExample : MonoBehaviour
{
    public PixelScreen ui;

    void Start() { ui.Hud.Person = PixelPerson.Captain; ui.Settings.Closed += () => Time.timeScale = 1; }

    public void Fight()
    {
        ui.Hud.Health = 2;                              // 0~3. 우표가 뜯긴다
        ui.Hud.Gauge += 1;                              // 0~12. 달 두 개, 여섯 단계씩
        ui.Hud.Use(0);                                  // 첫 번째 큰 기술을 시작했다
        ui.Hud.ShowBoss("심해의 잠수부", 30); ui.Hud.BossHealth -= 5;
        ui.Hud.Seconds = Time.timeSinceLevelLoad;
        ui.Hud.ShowHint("Z", "점프", ui.Dots(Camera.main, transform.position));
    }

    public IEnumerator Talk()
    {
        ui.Dialogue.Say(PixelPerson.Captain, "항구 경비대장", "이 시간에 배달이야?", PixelFace.Annoyed); while (ui.Dialogue.Busy) yield return null;
        ui.Dialogue.Ask("소포를 보여 준다", "그냥 돌아간다"); while (ui.Dialogue.Busy) yield return null;
        Debug.Log(ui.Dialogue.Picked); ui.Dialogue.Close();
    }

    public void Pause() { Time.timeScale = 0; ui.Settings.Open(); }
}
```

**키 입력은 게임이 읽어서** 넘겨 줍니다. 그래서 어떤 입력 방식이든 됩니다.

| 언제 | 부를 것 |
|---|---|
| 방향키 | `ui.Move(가로, 세로)`, 값은 -1, 0, 1 |
| 확인 | `ui.Press()` |
| 뒤로 | `ui.Back()`. 닫을 것이 없었으면 false이니 그때 일시정지를 연다 |
| 키가 누구 것인지 | `ui.Busy`가 참이면 열린 화면이 있으니 캐릭터를 움직이지 않는다 |
| `ui.Board.Writing`인 동안 | 먼저 `ui.Board.Type(Input.inputString)`과 `ui.Board.Composing = Input.compositionString`을 부르고, 그다음 Enter에만 `ui.Press()`. Input System이면 샘플처럼 `Keyboard.onTextInput`과 `onIMECompositionChange`를 쓴다 |

맨 위에 열린 화면이 받습니다. 일시정지에서 뒤로를 누르면 첫 줄을 고른 것이 됩니다.

- **환경설정 화면을 따로 만들 때:** `PixelChoices.Hud`, `PixelChoices.Dialogue` 등에 값을 넣으면 바로 바뀝니다. 고를 수 있는 값과 이름은 `PixelChoices.Offered`와 `PixelSettings.Label`이 알려 줍니다.
- **카메라 흔들림:** 카메라를 흔들기 전에 `PixelChoices.Shake`도 확인합니다.
- **큰 기술:** `Hud.Moves = new[] { new PixelMove("cross", "↔B") }`. 그림은 `cross`, `veil`, `anchor`, `throw`, `whirl`, `dive`, 키는 영문자, 숫자, ↔ ← → ↑ ↓.
- **소리:** 패키지는 소리를 내지 않습니다. 대신 `ui.Heard += sound => …`가 소리를 낼 순간을 알려 줍니다. 줄을 고를 때, 글자가 써질 때, 우표가 뜯길 때, 도장이 찍힐 때 등 열여섯 가지이며 `PixelSound`에 모두 있습니다.
- **작은 화면에 먼저 그리는 게임:** 그 카메라를 `drawnBy`에 넣습니다.
- **부품만 쓸 때:** 모든 부품이 `Runtime/Resources/PixelUI/parts.png` 안에 스프라이트로 나뉘어 있습니다. 늘어나는 테두리도 잡혀 있어 Image Type을 Sliced로 두면 됩니다.

## 포트레잇

![경비대장은 못마땅하고 우산 소녀는 걱정스럽다. 소포를 보여 주자 둘 다 놀라고, 곧 웃는다](Documentation~/portraits.ko.gif)

말하는 사람이 옆에서 들어옵니다. 글자가 나오는 동안 입이 움직이고 띄어쓰기에서는 다뭅니다. 눈을 깜빡이고 머리카락이 흔들리며, 듣는 사람은 어두워집니다. 게임에서는 기분만 정하면 됩니다.

```csharp
IEnumerator Surprise()
{
    var talk = ui.Dialogue;
    talk.Say(PixelPerson.Captain, "항구 경비대장", "잠깐, 이거 내 앞으로 온 소포잖아!", PixelFace.Startled);
    talk.Look(PixelPerson.Courier, PixelFace.Startled);        // 듣는 사람도 같이 놀란다
    while (talk.Busy) yield return null;
    talk.Leave(PixelPerson.Courier);                           // 한 사람만 나간다. Close()는 둘 다 끝낸다
}
```

- **기분:** `Calm` 평소, `Smile` 미소, `Glad` 활짝 웃음, `Sly` 떠보는 웃음, `Worried` 걱정, `Annoyed` 못마땅함, `Startled` 놀람, `Quiet` 눈 감음. 적지 않으면 `Calm`이고, 말이 끝나도 그 표정이 남습니다.
- **다른 인물:** Create > Pixel UI > **Portrait**로 에셋을 만들고, 그림을 스프라이트로 나눠 `parts`에 모두 끌어다 넣습니다. `body` 하나로 시작해도 됩니다. 나머지 이름은 `eyes_open`, `eyes_half`, `eyes_closed`, `mouth_shut`, `mouth_talk`, `brows_calm`, `blush`, `behind`(숨 쉴 때 움직이지 않는 것), `lock0_0`~`lock0_4`(머리카락 한 가닥, 왼쪽에서 오른쪽으로)입니다. 어떤 눈, 눈썹, 입이 어떤 기분인지는 `looks`에 적습니다.
- **부품의 자리:** 모든 스프라이트의 피벗을 포트레잇 전체의 왼쪽 위 모서리에 둡니다. 그래서 피벗은 대개 스프라이트 바깥에 있습니다. `Runtime/Portraits`를 보면 됩니다. 모든 부품을 전체 크기 그대로 그렸다면 피벗은 그냥 Top Left입니다.
- **넣는 곳:** 스타일의 `captain`이나 `courier`에 넣거나, 게임 중에 `Dialogue.Portrait(PixelPerson.Courier, portrait)`를 부릅니다. 왼쪽이 경비대장, 오른쪽이 우산 소녀의 자리입니다.

## 제목, 일시정지, 결과, 순위표

![제목에서 싸움을 시작해 일시정지를 거치고, 결과 영수증에 도장이 찍힌 뒤 순위표에 이름을 쓴다](Documentation~/menus.ko.gif)

```csharp
void Start()
{
    ui.Menu.OpenTitle("항구 경비대장", "제4부두 야간 경비", new[] { "시작하기", "순위표" });
    ui.Menu.Chose += line => { if (!ui.Menu.IsTitle) return; if (line == 0) ui.Menu.Close(); else ShowBoard(); };
    ui.Result.Chose += line => ui.Result.Close();
    ui.Board.Wrote += name => Debug.Log(name);          // 저장은 게임에서
}

void Pause() { Time.timeScale = 0; ui.Menu.OpenPause("일시정지", "계속하기", "환경설정", "제목으로"); }

void Finish()
{
    ui.Result.Open(new PixelRun { heading = "임무 완료", seconds = 37.48, health = 2, seal = "새 기록",
        names = new[] { "쓰러뜨린 적", "맞은 횟수" }, numbers = new[] { "14", "1" } }, "다시 하기", "제목으로");
}

void ShowBoard()
{
    ui.Board.Open("순위표", "전체 기록", "내 기록");                  // 뒤의 둘은 탭
    ui.Board.Show(new[] { new PixelRecord("moonhop", 33.87), new PixelRecord("", 37.48) }, 1);
    ui.Board.Write();                                   // 플레이어가 둘째 줄에 이름을 쓴다
}
```

- **닫을 때까지 열려 있습니다.** 그래서 제목이나 일시정지 위에 환경설정이나 순위표를 열었다가 닫으면 그대로 돌아옵니다.
- **`Menu.Chose`는 제목과 일시정지가 함께 씁니다.** 어느 쪽인지는 `Menu.IsTitle`로 압니다.
- **게임 이름:** 이 패키지의 두 인물은 그려 둔 제목 글자가 있습니다. 다른 이름은 큰 글꼴로 씁니다. 직접 그린 그림을 쓰려면 `OpenTitle`의 마지막 인수로 넣습니다. 크기는 340×40도트쯤까지입니다.
- **졌을 때:** `lost = true`면 영수증이 찢어지고 도장이 네모가 됩니다. `Result.Sealed`는 도장이 찍히는 순간이라 소리를 넣기 좋습니다.
- **기록:** 이 패키지는 기록을 저장하거나 보내지 않습니다. 플레이어가 탭을 넘기면 `Board.Turned`로 알려 주고, `Show`를 부를 때까지 불러오는 중이라고 씁니다. 순위가 한참 아래면 앞뒤 기록과 함께 보여 줍니다.

## 안 되는 것

- 우표는 언제나 세 장, 달은 두 개, 큰 기술은 세 개까지입니다.
- 포트레잇은 양쪽에 한 명씩, 둘까지입니다. 대화창 색도 자리를 따라갑니다.
- 마우스와 터치는 없습니다.
- 결과 영수증은 여섯 줄까지, 순위표는 한 번에 여덟 줄까지 보입니다.
- 화면이 640×360 픽셀보다 작으면 다 들어가지 않습니다.
- 키 안내, 보스 이름, 메뉴의 줄은 줄을 바꾸지 않습니다.
- Linear 색 공간에서는 비치는 부분(환경설정 뒤의 어둠, 빗물 턱)이 조금 다르게 보입니다. 그림은 Gamma에 맞춰 그렸습니다.

## 확인한 것

유니티 6000.3.13f1, 윈도우에서:

- **원래 그림과 비교:** 녹화한 전투 720장, 대화 216장, 포트레잇 480장, 환경설정 12장, 메뉴 14장. 포트레잇과 환경설정은 모두 같았고, 메뉴도 긴 순위표 아래에 유니티 쪽만 그리는 화살표를 빼면 같았습니다. 전투는 한 장 230,400도트 가운데 많아야 123도트가 달랐고, 떨어지는 조각 위에 글자가 겹친 자리였습니다. 대화는 129,600도트 가운데 많아야 80도트로, 밑줄이 자라는 동안이었습니다. Built-in과 URP 2D의 결과가 같습니다.
- **빌드한 윈도우 게임:** 멈춘 동안 모양 바꾸기, 1706×720 화면, 껐다 켜도 고른 것이 남아 있는지. 샘플을 제목부터 순위표까지, 한글 이름 쓰기를 포함해 Input System 1.19.0의 가상 키 입력으로 해 보았습니다.
- **비용:** 바뀐 화면 한 장에 CPU 1ms쯤. 전투 화면은 많아야 1초에 25번 바뀝니다.

확인하지 않은 것: 실제 한글 키보드 입력(두 입력 방식 모두, 검사에서는 글자를 만들어 넣었습니다), 모바일, 웹, 콘솔, 다른 유니티 버전.

## 라이선스

코드와 그림은 MIT입니다. 두 포트레잇의 원화는 이미지 생성 모델 NovelAI가 그렸고, 스크립트로 픽셀로 바꾼 뒤 눈, 눈썹, 입, 머리카락 결, 휘장은 코드로 그렸습니다. 글꼴 **갈무리**(이민서)는 SIL Open Font License 1.1입니다. 라이선스 전문은 `Runtime/Resources/PixelUI/Galmuri-LICENSE.txt`에 있고, 글꼴과 함께 두어야 합니다.
