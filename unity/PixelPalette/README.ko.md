# Pixel Palette

[English](README.md)

![색이 다른 밀수꾼 네 명이 달려와 서고, 차례로 하얗게 번쩍이며 맞고, 발끝부터 얼어붙었다가 녹아서 달려 나감](Documentation~/gang.webp)

도트 그림 한 벌에 작은 색표를 붙여 색만 바꾸는 유니티 패키지입니다. 위 네 명은 같은 스프라이트 시트입니다.

- **색 변형:** 적의 복장, 팀 색, 플레이어 2의 색.
- **맞았을 때 번쩍임:** 흰 줄로 바꿨다가 0.1초쯤 뒤에 되돌립니다. 흰 그림을 따로 그리지 않아도 됩니다.
- **번지는 변화:** 발끝부터 얼어붙기, 머리부터 녹기, 직접 그린 순서대로 물들기.

Built-in과 URP, Gamma와 Linear에서 모두 같은 색이 나옵니다. 렌더러 설정이나 Renderer Feature는 필요 없습니다.

색을 찾아 바꾸는 계산은 Dead Internet Studios의 [Wet Pixels](https://github.com/DeadInternetStudios/wet-pixels)(Godot, MIT)를 옮긴 것입니다.

## 넣기

1. 이 폴더를 프로젝트의 `Packages/com.pixelcharacterlab.palette`로 복사합니다. **폴더 이름을 바꾸거나 `Assets`에 넣지 마세요.** 셰이더가 이 경로를 읽습니다. 복사하는 대신 Package Manager의 Install package from git URL에 `https://github.com/SkylightStudio07/pixel-character-lab.git?path=/unity/PixelPalette`를 넣어도 됩니다.
2. 그림은 **Filter Mode를 Point, Compression을 None으로** 가져옵니다. 압축하면 색이 조금씩 달라져서 색표와 맞지 않습니다.

Package Manager의 **Samples** 탭에서 **Gang**을 가져와 `Gang.unity`를 열고 Play를 누르면 위 장면이 나옵니다. Game 화면은 320×180의 배수로 맞추세요.

## 색표

![색표 여섯 줄과, 줄마다 달라지는 밀수꾼의 색. 빈칸은 점으로 표시됨](Documentation~/rows.png)

색표는 작은 PNG입니다. 한 칸이 색 하나입니다.

- **맨 윗줄(0번)** 은 그림에 쓰인 색입니다.
- **그 아래 줄마다** 색 한 벌입니다. 윗줄의 색이 같은 칸의 색으로 바뀝니다.
- **투명한 칸** 은 원래 색 그대로 둡니다. 위 그림에서 점으로 보이는 칸입니다.

만드는 순서는 이렇습니다.

1. Project 창에서 캐릭터 그림을 모두 고르고 **Assets > Pixel Palette > Make Table**을 누릅니다. 그림 옆에 `이름_table.png`가 생깁니다. 윗줄에 모든 색이 들어 있고, 1번 줄은 똑같은 색으로 채워져 있습니다.
2. 도트 프로그램에서 1번 줄을 칠합니다. 더 필요하면 캔버스를 아래로 늘립니다.

나중에 그림에 새 색이 생기면 같은 그림을 고르고 다시 누르세요. 없던 색만 오른쪽에 붙고 칠해 둔 것은 그대로입니다. 직접 그린 색표는 **Use as Table**을 누르면 가져오기 설정이 맞춰집니다.

## 쓰기

스프라이트에 **Pixel Palette > Palette Swap**을 붙이고, `Table`에 색표를 넣고, `Row`에 줄 번호를 적습니다. Play를 누르지 않아도 보입니다. 재질이 유니티 기본 스프라이트 재질이면 알아서 바꿉니다.

```csharp
using System.Collections; using PixelPalette; using UnityEngine;

public class PaletteExample : MonoBehaviour
{
    public PaletteSwap body; public int coat = 2;               // 이 적의 색

    void Start() => body.Turn(coat);

    public IEnumerator Hit()
    {
        body.way = PaletteSwap.Way.Everywhere;
        body.Turn(5); yield return new WaitForSeconds(.08f);    // 흰 줄로 바로
        body.Turn(coat, .16f);                                  // 0.16초에 걸쳐 되돌아감
    }

    public void Freeze() { body.way = PaletteSwap.Way.Up; body.Turn(4, .6f); }      // 발끝부터 0.6초 동안
}
```

| 값 | 하는 일 |
|---|---|
| `Row` | 보여 줄 줄. 0은 그린 그대로 |
| `From`, `Arrived` | 어느 줄에서 넘어오는 중이고 얼마나 왔는지. `Turn`이 알아서 움직이고, 애니메이션으로 직접 움직여도 됨 |
| `Way` | `Everywhere`는 전체가 함께, `Up` `Down` `Right` `Left`는 그쪽으로 번짐, `Picture`는 `Arrival` 그림의 어두운 점부터 |
| `Softness` | 1이면 점마다 한 번에 바뀌어 색표에 있는 색만 나옴. 높이면 부드럽게 바뀌는 대신 중간색이 생김. `Everywhere`는 늘 중간색을 거침 |
| `Arrival` | `Picture`에 쓰는 회색 그림. 캐릭터 한 장과 같은 크기 |

- 번지는 동안 동작이 바뀌어도 경계는 몸의 같은 높이에 머뭅니다. 기준은 스프라이트의 Pivot입니다.
- `Right`와 `Left`는 그림 기준이라 Flip X를 켜면 함께 뒤집힙니다.
- 코드로 만든 `Texture2D`도 색표로 쓸 수 있습니다. 플레이어가 색을 고르는 화면에 쓰세요. `Apply()`를 부르면 바로 반영됩니다.
- `Turn`은 게임 시간을 따릅니다. `Time.timeScale`이 0이면 멈춥니다.

## 직접 만든 셰이더에서

```hlsl
#include "Packages/com.pixelcharacterlab.palette/Runtime/Shaders/PixelPalette.hlsl"

float4 q = _MainTex.Sample(sampler_MainTex, uv);
q.rgb = PixelPalette(q.rgb, uv, _MainTex_TexelSize);      // 그림을 읽은 바로 다음, 색이나 빛을 곱하기 전에
```

이 패키지의 재질은 빛을 받지 않습니다. [Pixel Light](../PixelLight/README.ko.md)의 빛을 받는 인물이라면 `PixelLight/Sprite` 셰이더를 복사해 이 두 줄을 넣으세요. URP의 2D Light를 받는 셰이더에 넣는 것은 확인하지 않았습니다.

## 되지 않는 것

- UI의 Image에는 쓸 수 없습니다. SpriteRenderer, Tilemap, 메시만 됩니다.
- 번지는 변화는 SpriteRenderer에서만 됩니다. Tight로 묶은 Sprite Atlas의 그림은 번지지 않고 전체가 함께 바뀝니다.
- 색이 정확히 같아야 바뀝니다. 그림을 Bilinear로 가져오면 가장자리 색이 섞여서 맞지 않습니다.
- 색표를 붙인 스프라이트는 서로 묶이지 않아 하나마다 Draw Call이 하나씩 듭니다.
- [Pixel Weather](../PixelWeather/README.ko.md)와 함께 쓰면 반사에도 바뀐 색이 비칩니다. 다만 간접광(`bounce`)을 받는 양은 원래 색으로 계산합니다. `Cloth` 색도 원래 색으로 적으세요.

## Wet Pixels와 다른 점

- 두 줄 사이를 바로 오갑니다. 원본은 1번에서 4번으로 갈 때 2번과 3번 색을 거칩니다.
- 투명한 칸, `Up` 같은 방향, 몸에 붙어 있는 경계, Linear 색 공간은 새로 넣었습니다.

## 확인한 것

Unity 6000.3.13f1, Windows, RTX 5060 Ti에서 확인했습니다.

- **원본과 비교:** 색 300개, 여섯 줄짜리 색표로 만든 그림 64장을 Wet Pixels의 파이썬 코드가 만든 그림과 비교했습니다. 불투명한 점 20만 개가 모두 같았습니다. Built-in과 URP, Gamma와 Linear의 네 조합에서 결과가 같습니다.
- **그래픽 API:** 예제에서 뽑은 110장이 Direct3D 11, Direct3D 12, Vulkan, OpenGL에서 완전히 같았습니다. Built-in과 URP도 같습니다.
- **그 밖:** Sprite Atlas, Tilemap, Flip X, 색과 투명도, 코드로 만든 색표, 크기가 다른 동작 사이에서 경계가 그대로인지.
- **비용:** 색 4,096개짜리 색표로 640×360 화면을 가득 채워도 0.02ms가 안 됩니다. 스프라이트 1,000개를 바꾸는 CPU 시간은 에디터에서 2~5ms입니다.

확인하지 않은 것: 모바일과 웹에서 실제로 돌리기(셰이더가 컴파일되는 것까지만 확인), 다른 그래픽 카드.

## 라이선스

[MIT](LICENSE.md). Wet Pixels의 저작권 고지도 같은 파일에 있습니다. 예제의 그림은 이 저장소에서 직접 그린 것입니다.
