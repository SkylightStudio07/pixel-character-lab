# Pixel Light

[English](README.md)

![경비대장이 등불을 들고 어두운 창고를 지나 불 켜진 작업실의 셔터를 열고, 돌아와서 베는 장면](Documentation~/room.webp)

도트 맵에 움직이는 빛을 비추는 유니티 패키지입니다. 하는 일은 세 가지입니다.

- **계단식 빛:** 등불, 총구, 베기의 빛을 면이 보는 방향에 맞춰 비추고, 밝기를 8단계로 끊습니다.
- **그림자:** 벽, 바닥, 닫힌 문이 빛을 막습니다. 벽과 바닥의 표면은 10px 깊이까지만 밝아집니다.
- **빛 번짐:** 스스로 빛나는 것만 번집니다. 흰 옷이나 밝은 벽은 번지지 않습니다. 번진 빛도 부드럽게 퍼지지 않고 단색 띠로 끊깁니다.

Built-in과 URP 2D에서 같은 그림이 나옵니다. 렌더러 설정이나 Renderer Feature는 필요 없습니다. Unity 2D 라이트와는 따로 돌고, 서로 영향을 주지 않습니다.

## 넣기

1. 이 폴더를 프로젝트의 `Packages/com.pixelcharacterlab.light`로 복사합니다. **폴더 이름을 바꾸거나 `Assets`에 넣지 마세요.** 셰이더가 이 경로를 읽습니다. 복사하는 대신 Package Manager의 Install package from git URL에 `https://github.com/SkylightStudio07/pixel-character-lab.git?path=/unity/PixelLight`를 넣어도 됩니다.
2. Project Settings > Player의 **Color Space를 Gamma로** 둡니다.
3. 맵 그림은 Point, 압축 없음, Mip 없음, sRGB 그대로로 가져옵니다.

카메라는 직교(Orthographic)이고 회전하지 않아야 합니다. 반지름과 크기는 모두 게임 픽셀이고, 위치는 유니티 좌표입니다.

## 예제 열어 보기

Package Manager에서 Pixel Light를 고르고 **Samples** 탭에서 **Room**을 가져옵니다. `Room.unity`를 열고 Play를 누르면 위 그림의 장면이 나옵니다.

그림 네 장으로 된 방, 천장 등, 난로, 들고 다니는 등불, 빛을 막는 셔터, 벽을 비추는 베기가 들어 있습니다. 각각을 움직이는 방법은 `RoomShow.cs`에 있습니다. 픽셀이 고르게 보이려면 Game 화면을 640×360이나 그 배수로 맞추세요.

## 쓰기

```csharp
using PixelLight; using UnityEngine;

public class LightExample : MonoBehaviour
{
    public Camera cam; public Texture2D lit, paint, form, haze; public Transform hand; public SpriteRenderer body, slash;

    void Start()
    {
        PixelLights.For(cam);                                                       // 장면에 하나. Pixels Per Unit이 16이 아니면 둘째 칸에

        var map = new GameObject("map").AddComponent<PixelMap>();                   // 왼쪽 위 모서리가 기준점
        map.lit = lit; map.paint = paint; map.form = form; map.haze = haze; map.Build();

        var lamp = hand.gameObject.AddComponent<PixelLamp>(); lamp.radius = 230; lamp.strength = 1.3f;    // 손에 든 등불

        body.gameObject.AddComponent<PixelGlow>().strength = 0;                     // 번지지 않고, 뒤의 번짐을 가림
        slash.gameObject.AddComponent<PixelGlow>().strength = .85f;                 // 번짐
    }

    void Update() { if (slash.enabled) PixelLights.Flash(slash.transform.position, 150, 1.1f, Color.white); }    // 이번 화면에만 있는 빛
}
```

컴포넌트는 인스펙터에서 붙여도 됩니다(Add Component > Pixel Light).

| 컴포넌트 | 하는 일 |
|---|---|
| `PixelLights` | 장면에 하나. 빛의 단계 수, 그림자, 번짐의 세기와 띠 수와 순서. 자기만의 오브젝트에 붙이세요 |
| `PixelLamp` | 서 있거나 들고 다니는 빛 |
| `PixelMap` | 아래의 그림 네 장으로 맵 한 조각을 그림. 막는 모양과 번짐까지 알아서 등록 |
| `PixelBlock` | 빛을 막는 것. 그림이 없으면 상자. **열리는 문**에 붙이고, 열리면 `enabled = false` |
| `PixelGlow` | 번짐에 참여할 것. 세기가 0이면 빛나지 않고 뒤를 가리기만 함 |

- **빛의 순서:** 화면에 걸친 빛이 16개를 넘으면 작은 것부터 빠집니다.
- **`Flash`는 `Update`나 `LateUpdate`에서** 화면마다 부르세요. `FixedUpdate`에서 부르면 깜빡이거나 두 번 켜집니다.
- **번짐의 띠:** `PixelLights.glowSteps`로 정합니다. 기본값은 8이고, 0이면 부드럽게 번집니다.
- **번짐의 순서:** `PixelLights.glowOrder`는 게임보다 위, 글자보다 아래로 둡니다. 기본값은 900입니다.
- **불투명한 앞쪽 물체**에는 `PixelGlow`를 세기 0으로 붙이세요. 붙이지 않으면 뒤의 번짐이 그 위로 올라옵니다.
- **SpriteRenderer의 색을 다른 뜻으로 쓰는 셰이더**라면 `PixelGlow.useColour`를 끄세요.
- **고정된 등은 `lit`에 칠해져 있습니다.** 같은 자리에 `PixelLamp`를 또 놓으면 두 번 밝아집니다.

## 맵 그림 네 장

한 픽셀이 게임 픽셀 하나입니다. 네 장의 크기는 같아야 합니다. `haze`의 r은 없으면 0으로 둡니다.

| 그림 | 내용 |
|---|---|
| `lit` | 고정된 빛까지 칠한 완성색. 알파가 미리 곱해져 있음 |
| `paint` | rgb는 흰 빛 아래의 색, 알파 1은 스스로 빛나는 곳 |
| `form` | r은 오른쪽, g는 위(0.5가 정면), b는 빛을 받는 정도, 알파는 젖은 정도 |
| `haze` | r은 등 아래 뿌연 빛, b는 1이면 빛을 막음 |

예제의 `Room/Pictures`에 네 장이 다 들어 있습니다. 이 저장소의 웹게임 맵에는 이 네 장이 없습니다.

그림이 이 네 장이 아닌 맵이라면 `PixelBlock`에 막는 모양을 넣고, 아래 함수로 셰이더에 빛을 더하세요.

## 인물에 빛 비추기

처음에는 꺼져 있습니다. 켜려면 인물의 재질을 `PixelLight/Sprite`로 바꿉니다. `_LightBody`는 몸 전체가, `_LightRim`은 빛 쪽 가장자리 1px이 밝아지는 정도입니다. 기본값은 0.1과 0.5입니다. 0.3을 넘기면 흰 옷의 명암이 날아갑니다.

빌드에 들어가도록 재질을 에셋으로 만들어 연결하세요.

## 직접 만든 셰이더에서

```hlsl
#include "Packages/com.pixelcharacterlab.light/Runtime/Shaders/PixelLight.hlsl"

float2 p = PixelLightDot(worldPosition.xy);
colour.rgb += paint.rgb * PixelLight(p, PixelLightForm(form.rg), form.b);
```

메시를 직접 그리면서 번짐에도 넣으려면 셰이더에 이름이 `PixelGlow`인 패스를 더합니다. `Runtime/Resources/PixelLight/Map.shader`의 둘째 패스가 예입니다. 그 패스가 없으면 정점 색을 씁니다.

## 되지 않는 것

- 한 번에 카메라 하나만 됩니다.
- 파티클, Tilemap, LineRenderer는 번짐에 넣을 수 없습니다. 스프라이트와 메시만 됩니다.
- Tight로 묶은 Sprite Atlas의 그림은 번짐에서 빠집니다.
- 번짐은 4px 칸으로 계산합니다. 빛나는 물체가 움직이면 띠의 경계가 조금씩 바뀔 수 있습니다. 카메라만 움직일 때는 바뀌지 않습니다.
- 벽에 튕긴 빛(간접광)은 없습니다.
- 빛이 벽 속으로 8px보다 깊이 들어가면 그 빛은 꺼진 것처럼 보입니다.

## 확인한 것

Unity 6000.3.13f1, Windows, Direct3D 11, RTX 5060 Ti에서 확인했습니다.

- **렌더러:** 시험 그림 373장이 Built-in과 URP 2D에서 완전히 같았습니다.
- **그림자:** 등불 자리 여섯 곳에서 픽셀마다 광선을 따로 계산해 비교했습니다. 한 곳에 3만~5만 픽셀씩 봤고, 틀린 것은 많아야 21개였습니다. 모두 그림자 경계 바로 옆입니다. 벽 속 11px보다 깊은 곳에 비친 빛은 없었습니다.
- **번짐의 띠:** 맵을 지나가는 영상 2,500장에서 띠 때문에 눈에 띄게(255단계 중 4 넘게) 튀는 픽셀은 한 장에 평균 0.001% 미만, 가장 많은 장에서 0.24%였습니다.
- **빌드:** 두 렌더러로 작은 Windows 게임을 만들었고, 에디터와 같은 그림이 나왔습니다. `PixelLights`를 껐다 켠 뒤와 `Flash`가 한 화면 뒤에 사라지는 것도 확인했습니다.
- **예제:** 두 렌더러로 Windows 게임을 만들어 이어지는 400장을 비교했고, 완전히 같았습니다.
- **그래픽 API:** 예제에서 뽑은 54장을 Direct3D 11과 비교했습니다. OpenGL은 한 장에 많아야 131픽셀, Vulkan은 빛의 단계 경계에서 1px 안팎으로 다릅니다. 1.2.0까지는 OpenGL에서 맵이 검게 나왔고, 1.2.1에서 고쳤습니다.
- **비용:** 640×360에서 빛 16개, 그림자, 번짐을 모두 켜면 한 화면에 0.1~0.2ms가 더 듭니다.

확인하지 않은 것: 모바일, 웹 빌드, 다른 그래픽 카드, 에디터의 Play 버튼, Pixel Perfect Camera나 Cinemachine과 함께 쓰기.
