# Pixel Weather

[English](README.md)

![배달부가 비 오는 부둣가를 걷고, 젖은 바닥에 배달부와 등불과 가게가 비침. 이어서 거리에 눈이 덮이고 발자국이 남음](Documentation~/street.webp)

도트 장면에 날씨를 입히는 유니티 패키지입니다. 모든 효과가 게임 픽셀 격자에 맞춰 나옵니다.

- **비와 젖은 바닥:** 비스듬히 내리는 비, 튀는 물, 물결, 반사. 등불 빛은 바닥에 길게 번집니다.
- **눈:** 내리고, 바닥과 물건 윗면에 쌓이고, 등불 아래에서는 단계별로 밝아집니다. 밟으면 발자국이 남습니다. 직접 그린 눈이 자라나게 할 수도 있습니다.
- **바람:** 돌풍이 화면을 가로질러 지나갑니다. 깃발이 나부끼고, 간판이 흔들리고, 낙엽이 날리고, 비가 기울어집니다.
- **천, 처마, 안개:** 비를 맞은 옷은 짙어졌다가 천천히 마릅니다. 처마에서는 물방울이 떨어지고, 먼 곳에는 안개가 낍니다.
- **간접광:** 붉은 차양이 옆 벽을 붉게 물들입니다. 처음에는 꺼져 있습니다.

Built-in과 URP 2D에서 같은 그림이 나옵니다. 렌더러 설정이나 Renderer Feature는 필요 없습니다. 게임 장면에도, 뒷배경 한 층에도, 멈춰 있는 그림에도 쓸 수 있습니다.

날씨 계산은 Dead Internet Studios의 [Wet Pixels](https://github.com/DeadInternetStudios/wet-pixels)(Godot, MIT)를 옮긴 것입니다. 원본의 등불 빛과 시간대 변화는 넣지 않았습니다. 등불 빛은 [Pixel Light](../PixelLight/README.ko.md)가 맡고, 한 장면에서 같이 쓸 수 있습니다.

## 넣기

1. 이 폴더를 프로젝트의 `Packages/com.pixelcharacterlab.weather`로 복사합니다. **폴더 이름을 바꾸거나 `Assets`에 넣지 마세요.** 셰이더가 이 경로를 읽습니다. 복사하는 대신 Package Manager의 Install package from git URL에 `https://github.com/SkylightStudio07/pixel-character-lab.git?path=/unity/PixelWeather`를 넣어도 됩니다.
2. Project Settings > Player의 **Color Space를 Gamma로** 둡니다.
3. 그림은 Point, 압축 없음, Mip 없음, Mesh Type은 Full Rect로 가져오고, 기준점(Pivot)은 픽셀 경계에 맞춥니다.

카메라는 직교(Orthographic)이고 회전하지 않아야 합니다. 크기와 높이는 모두 게임 픽셀이고, 위치는 유니티 좌표입니다.

## 예제 열어 보기

Package Manager에서 Pixel Weather를 고르고 **Samples** 탭에서 **Street**를 가져옵니다. `Street.unity`를 열고 Play를 누르면 위 그림의 장면이 나옵니다.

값이 모두 인스펙터에 들어 있어서, 어떤 물건에 어떤 값을 줬는지 바로 볼 수 있습니다. 날씨 바꾸기, 돌풍, 발걸음, 칼질을 부르는 방법은 `StreetShow.cs`에 있습니다. 픽셀이 고르게 보이려면 Game 화면을 640×360이나 그 배수로 맞추세요.

## 쓰기

1. 빈 오브젝트에 **Pixel Sky**를 붙입니다.
2. 장면의 그림마다 **Weather Face**를 붙이고 종류를 고릅니다.
3. Pixel Sky의 `Now` 아래 값을 움직입니다. Play를 누르지 않아도 결과가 보입니다.

| 종류 | 쓰는 곳 | 정할 값 |
|---|---|---|
| `Backdrop` | 하늘, 먼 도시 | 없음 |
| `Ground` | 위에서 내려다본 바닥 | `Puddles`: 0이면 전체가 젖고, 1이면 웅덩이만 젖음 |
| `Standing` | 벽, 상자, 인물 | `Foot`: 기준점에서 바닥에 닿는 줄까지 올라간 px. 기준점이 발이면 0 |
| `Roof` | 차양, 평평한 지붕 | `Height`: 앞쪽 끝이 바닥에서 떠 있는 px. 그 아래는 젖지 않음 |

**바닥에 서 있는 것에는 모두 Weather Face가 있어야 합니다. 인물도 마찬가지입니다.** 없으면 그 위로 반사가 덮입니다. 오브젝트를 고르면 바닥에 닿는 줄이 하늘색으로 보입니다.

게임에서는 이렇게 부릅니다.

```csharp
using PixelWeather; using UnityEngine;

public class WeatherExample : MonoBehaviour
{
    void Start()
    {
        var sky = PixelSky.For(Camera.main);                                                      // 장면에 하나. Pixels Per Unit이 16이 아니면 둘째 칸에
        sky.Change(new Weather { rain = .85f, wet = 1, wind = .1f, mist = .1f }, 9);              // 9초에 걸쳐
        sky.Gust(fromX: -10, speed: 260, gain: .9f);                                              // x -10에서 오른쪽으로
    }

    public void FootDown(Vector2 sole) => PixelSky.Step(sole, facing: 1);                         // 발이 땅에 닿을 때
    public void Cut(Vector2 from, Vector2 to) => PixelSky.Sweep(from, 1, to, 1);                  // 지난 화면부터 칼날이 지나온 길. 바닥 위의 자리이고, 높이는 1px
}
```

`rain`과 `snow`는 내리는 양, `wet`과 `cover`는 바닥에 고이고 쌓인 양입니다. 비나 눈이 내리는 동안 천천히 올리세요. `PixelSky.Rain(위치)`는 그 자리에 비가 오는지(지붕 아래면 0), `PixelSky.Wind(x)`는 바람이 얼마나 센지 알려 줍니다.

## 나머지 컴포넌트

| 컴포넌트 | 하는 일 |
|---|---|
| `WeatherLamp` | 날씨가 아는 등불. 젖은 바닥의 빛줄기, 눈과 빗방울에 닿는 빛을 만듦. **그림 자체를 밝히지는 않음** |
| `WeatherGround` | `Ground`나 `Roof`에 같이 붙임. 발자국이 남고, 밀려난 물이 다시 흘러 들어옴 |
| `WeatherSway` | 스프라이트를 바람에 움직임. `Shift`는 나뭇잎 뭉치, `Cloth`는 깃발, `Tilt`는 간판 |
| `WeatherLeaf` | 낙엽 한 장. 떨어지고, 물에 뜨고, 발과 칼날과 돌풍에 날림 |
| `WeatherDrip` | 처마에서 떨어지는 물방울 |
| `WeatherCoat` | 가장 두껍게 쌓인 모습으로 직접 그린 눈이나 고드름. 별도 스프라이트로 두면 `cover`에 따라 자라남 |

- **재질:** `Cloth`, `Tilt`, `WeatherCoat`에는 셰이더가 `PixelWeather/Sprite`인 재질이 필요합니다. 움직일 자리가 있도록 그림 둘레에 빈 픽셀도 두세요.
- **젖는 옷:** 천의 색을 `Weather Face > Cloth`에 4개까지 넣습니다.
- **그림의 일부만 다르게:** `Weather Face > Mask`에 원본과 같은 배치의 그림을 넣습니다. 빨강은 젖는 곳, 초록은 천, 파랑은 눈이 쌓이는 곳입니다. 천이 아닌 곳은 초록을 0으로 두세요.
- **그림 속의 강이나 바다**에는 눈이 쌓이지 않게 `Snow`를 0으로 두세요.
- **간접광:** `Pixel Sky > Bounce`로 켭니다. 1이 자연스러운 세기입니다.
- **배경 층:** 따로 움직이는 층이면 `Pixel Sky > Origin`에 그 층을 넣으세요. 날씨가 층을 따라갑니다.
- **순서:** `Pixel Sky > Order`는 게임보다 위, 글자보다 아래로 둡니다. 기본값은 890이고, Pixel Light의 번짐보다 아래입니다.

### 옆에서 본 장면

벽, 바닥, 인물의 `Stops Rain`을 켭니다. 비와 눈이 윤곽에서 끊기면서 튀고, 윗면마다 눈이 쌓입니다. 위에서 내려다본 바닥이 없는 장면이라 반사와 발자국은 나오지 않습니다.

## 직접 만든 셰이더에서

직접 만든 셰이더를 쓰는 스프라이트를 바람에 움직이려면 이렇게 합니다.

```hlsl
#include "Packages/com.pixelcharacterlab.weather/Runtime/Shaders/PixelWeather.hlsl"

float2 uv = PixelWeatherMoved(i.uv, _MainTex_TexelSize); if (uv.x < 0) discard;      // 이 uv로 _MainTex를 읽음
```

## 되지 않는 것

- 한 번에 카메라 하나만 됩니다.
- 화면 근처에서 Weather Face는 32개, 등불은 8개까지 셉니다. 넘으면 작은 것부터 빠집니다. Tilemap은 통째로 하나입니다.
- 스프라이트, 메시, Tilemap에 붙일 수 있습니다. 파티클과 LineRenderer에는 안 됩니다.
- 반투명은 구분하지 않습니다. 알파가 절반보다 낮은 픽셀은 없는 것으로 봅니다.
- URP의 2D 라이트는 반사에 비치지 않습니다.
- 발자국과 물결은 화면에서 가장 넓은 `WeatherGround` 하나에서만 보입니다. 한 개에 131,072px까지이고, 800×160 정도입니다.
- 바닥은 흔히 쓰는 2:1 기울기로 내려다본 것으로 계산합니다. 더 가파르게 내려다본 그림에서는 높이와 반사가 맞지 않습니다.

## Wet Pixels와 다른 점

- 반사에는 장면의 완성된 그림이 그대로 비칩니다. 원본은 비친 것에 빛을 다시 계산합니다.
- 하늘색은 직접 정합니다. 원본에서는 시간대를 따라갑니다.
- 반사는 한 점씩이 아니라 4px 가로줄로 흐트러지고, 빗방울 물결은 더 밝습니다. 눈은 가장자리를 3단계, 등불 아래를 8단계로 끊습니다. 단계 수는 `Pixel Sky > Steps`로 바꿉니다.
- 웅덩이, `Origin`, Tilemap 지원은 새로 넣었습니다.
- 원본의 편집기와 그리기 도구, 저장과 재생, 해 그림자는 뺐습니다.

## 확인한 것

Unity 6000.3.13f1, Windows, RTX 5060 Ti에서 빌드한 게임을 640×360으로 돌려 확인했습니다.

- **원본과 비교:** 비, 눈, 물결, 반사, 접지 그늘, 열린 하늘, 간접광을 점 4,096개에서 계산해, 브라우저에서 돌린 Wet Pixels 셰이더와 비교했습니다. 위에 적은 값은 원본과 똑같이 맞췄습니다. 가장 큰 차이가 0.000001이었습니다. 자라나는 눈은 여덟 단계에서 모든 픽셀이 같았습니다.
- **렌더러:** 예제 960장이 Built-in과 URP 2D에서 완전히 같았습니다. 카메라의 HDR을 켠 장면에서는 색이 255단계 중 1까지 달랐습니다. `Sprite-Lit-Default` 재질도 됩니다.
- **그래픽 API:** Direct3D 11과 12, OpenGL, Vulkan에서 여덟 장씩 비교했습니다. OpenGL과 Direct3D 12는 다른 픽셀이 많아야 3개였습니다. Vulkan에서는 빗방울과 눈송이가 떨어지는 자리와 반사의 잔무늬가 조금 달랐습니다. 브라우저, Android, iOS용 셰이더는 오류 없이 컴파일되지만 실제로 돌려 보지는 않았습니다.
- **그림의 종류:** 같은 바닥을 스프라이트, 메시, Tilemap으로 놓아도 같은 그림이 나왔습니다. `Origin`을 넣고 장면 전체를 옮겨도 같았습니다.
- **물:** 웅덩이 바닥을 33번 밟고 11번 휩쓸어도, 전체 100,395에서 0.0001도 변하지 않았습니다.
- **비용:** 한 화면에 아무것도 내리지 않을 때 0.3ms, 비나 눈이 올 때 0.4ms, 간접광까지 켜면 1.3ms가 더 듭니다. 그중 0.2ms가 CPU입니다.

확인하지 않은 것: 모바일 기기, 웹 빌드, 다른 그래픽 카드, Pixel Perfect Camera나 Cinemachine과 함께 쓰기.

## 라이선스

MIT입니다. Wet Pixels에서 옮긴 부분의 저작권은 Dead Internet Studios(2026)에 있고, 역시 MIT입니다. 이 패키지를 다시 배포할 때는 [LICENSE.md](LICENSE.md)의 두 고지를 모두 남기세요.
