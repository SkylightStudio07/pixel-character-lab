// The weather itself. Ported to HLSL from Wet Pixels (stage.gdshaderinc, stage_weather.gdshaderinc, stage.gdshader, stage_transfer.gdshader):
// Copyright (c) 2026 Dead Internet Studios, MIT License, see LICENSE.md. Lamp light, sun and time of day are left out; the finished picture is
// taken as it is, and everything here only changes it.
//
// Rows count down, as in the original. A thing stands on a row of the ground and has a height above it. In space that is (x, height up, depth to the front):
// the ground is seen from above at a slant, so a row of the picture is depth * S - height * C.
#ifndef PIXEL_WEATHER_CORE
#define PIXEL_WEATHER_CORE

static const float C = .894427191, S = .4472135955, PI_ = 3.14159265;
static const float3 VIEW = float3(0, S, C), UP = float3(0, 1, 0), FRONT = float3(0, 0, 1);
static const float3 SNOW = float3(.69, .8, .93), LOSS = float3(.74, .69, .60);
#define FACES 32
#define LAMPS 8
#define BACKDROP 0
#define GROUND 1
#define STANDING 2
#define ROOF 3

float4 _Face0[FACES];              // left, row where it touches the ground (flat things: row of the front edge), height of the lower edge, kind
float4 _Face1[FACES];              // width, height, place in the atlas (left, bottom)
float4 _Face2[FACES];              // takes water, only in puddles, relief of the painting, keeps snow
float4 _Face3[FACES];              // where its own noise starts (x, row); 1: stops light, 2: stops rain, 3: both; mist
float4 _Face4[FACES];              // cloth: water outside, water in the folds, drops; 1: has cloth
float4 _Lamp0[LAMPS], _Lamp1[LAMPS];                    // place in space, radius; colour
float4 _Rings[8], _Drops[16];                           // x, row, age in ms, size; x, row, row of the ground
float4 _Out, _Around;                                   // left, upper row, width, height: the picture made here; what is known round it
float4 _Now, _Air, _Sky, _How, _Many, _More;            // rain, snow, wet, cover; wind, mist, horizon, front row; light of the sky, clock; bounce, contact, shade of the sky, its radius; faces, lamps, patches, rings; drops, silhouettes stop rain, face with tracks, steps of light
float4 _Tracks;                                         // left, upper row, width, height of the ground with tracks
Texture2D<float4> _Lit, _Paint, _Mask, _Patches, _Strip, _TrackMap; Texture2D<float> _Ceiling;

// ---------------------------------------------------------------- faces
bool level(int j) { return _Face0[j].w == GROUND || _Face0[j].w == ROOF; }
int3 spot(int j, float2 p) { return int3((int)(_Face1[j].z + floor(p.x)), (int)(_Face1[j].w + _Face1[j].y - 1 - floor(p.y)), 0); }       // p: from the left upper corner
bool covered(int j, float2 p) { return _Lit.Load(spot(j, p)).a >= .5; }
bool within(int j, float2 p) { return p.x >= 0 && p.y >= 0 && p.x < _Face1[j].x && p.y < _Face1[j].y; }
float3 inSpace(int j, float2 p)
{
    float d = _Face1[j].y - p.y; return float3(_Face0[j].x + p.x, _Face0[j].z / C, _Face0[j].y / S) + (level(j) ? float3(0, 0, -d / S) : float3(0, d / C, 0));
}
float2 onScreen(float3 p) { return float2(p.x, p.z * S - p.y * C); }

/// Way along the ray to the picture of a face, -1 if it goes past or through a hole.
float hit(int j, float3 a, float3 ray, float nearest, out float2 at)
{
    bool flat_ = level(j); at = 0; float num = flat_ ? _Face0[j].z / C - a.y : _Face0[j].y / S - a.z, den = flat_ ? ray.y : ray.z; if (abs(den) < .00001) return -1;
    float t = num / den; if (t <= .0001 || t >= nearest) return -1;
    float3 q = a + t * ray; at = float2(q.x - _Face0[j].x, _Face1[j].y - (flat_ ? _Face0[j].y - q.z * S : q.y * C - _Face0[j].z));
    return within(j, at) && covered(j, at) ? t : -1;
}

float visible(int owner, int target, float3 a, float3 b)
{
    [loop] for (int j = 0; j < (int)_Many.x; j++)
    {
        if (j == owner || j == target || _Face0[j].w < STANDING || ((int)_Face3[j].z & 1) == 0) continue;
        float2 at; if (hit(j, a, b - a, .9999, at) > 0) return 0;
    }
    return 1;
}

float sq(float v) { return v * v; }
float3 sq3(float3 v) { return v * v; }
float reach(float d, float radius) { float q = d / radius; return sq(max(0, 1 - q * q)) / (1 + 4 * q * q); }

// ---------------------------------------------------------------- noise that stays in the world
float hash2(float2 v) { float3 q = frac(float3(v.xyx) * float3(.1031, .1030, .0973)); q += dot(q, q.yzx + 33.33); return frac((q.x + q.y) * q.z); }
float mound(float2 p)
{
    float2 k = floor(p), f = smoothstep(0, 1, frac(p));
    return lerp(lerp(hash2(k), hash2(k + float2(1, 0)), f.x), lerp(hash2(k + float2(0, 1)), hash2(k + 1), f.x), f.y);
}

// ---------------------------------------------------------------- roofs, silhouettes
/// 1 under the open sky. Roofs above the point stop what falls; the wind makes it come from the side.
float exposed(int self, float3 p, float wind)
{
    [loop] for (int j = 0; j < (int)_Many.x; j++)
    {
        if (j == self || !level(j) || _Face0[j].z <= p.y * C + .01) continue;
        float2 at; if (hit(j, p, float3(-wind * 4096, 4096 / C, 0), 1, at) > 0) return 0;
    }
    return 1;
}

/// Row where a line of rain ends, for scenes seen from the side. shear: x of the line at the row z.
float ceiling(float shear, float z, float wind)
{
    float pad = floor(.48 * _Around.w) + 2; int k = (int)floor(shear + wind * (_Around.y - z) - _Around.x + pad);
    return k < 0 || k >= (int)(_Around.z + 2 * pad) ? 1e6 : _Around.y + _Ceiling.Load(int3(k, 0, 0));
}

// ---------------------------------------------------------------- light on snow, drops and water: the sky, and the lamps given to the weather
static const float3 RAYS[12] = {
    float3(.408248, .912871, 0), float3(-.408248, .912871, 0), float3(0, .912871, .408248), float3(0, .912871, -.408248), float3(.5, .707107, .5), float3(-.5, .707107, .5),
    float3(.5, .707107, -.5), float3(-.5, .707107, -.5), float3(.863951, .408248, .294723), float3(-.863951, .408248, -.294723), float3(-.294723, .408248, .863951), float3(.294723, .408248, -.863951) };

/// Part of the sky that is not hidden by things nearby, from 12 rays.
float openSky(int owner, float3 p)
{
    if (_How.z <= 0) return 1;
    float radius = _How.w, hidden = 0; uint near_ = 0; int count = (int)_Many.x;
    [loop] for (int j = 0; j < count; j++)
    {
        if (j == owner || _Face0[j].w < STANDING || ((int)_Face3[j].z & 1) == 0) continue;
        bool flat_ = level(j); if (_Face0[j].z + (flat_ ? 0 : _Face1[j].y) <= p.y * C) continue;
        if (abs(flat_ ? _Face0[j].z / C - p.y : _Face0[j].y / S - p.z) > radius || abs(p.x - _Face0[j].x - _Face1[j].x * .5) > radius + _Face1[j].x * .5 + .01) continue;
        near_ |= 1u << (uint)j;
    }
    if (near_ == 0) return 1;
    [loop] for (int k = 0; k < 12; k++)
    {
        float nearest = radius;
        [loop] for (int i = 0; i < count; i++) { if ((near_ & (1u << (uint)i)) == 0) continue; float2 at; float d = hit(i, p, RAYS[k], nearest, at); if (d > 0) nearest = d; }
        hidden += 1 - smoothstep(.06, 1, nearest / radius);
    }
    return 1 - _How.z * hidden / 12;
}

float3 lampLight(int owner, float3 p, float3 n)
{
    float3 sum = 0;
    [loop] for (int i = 0; i < (int)_Many.y; i++)
    {
        float3 to = _Lamp0[i].xyz - p; float d = max(length(to), .001); if (d >= _Lamp0[i].w) continue;
        float k = reach(d, _Lamp0[i].w) * max(0, dot(n, to / d)); if (_More.w > 0) { k = floor(sqrt(k) * _More.w + .5) / _More.w; k *= k; } if (k > .0005) sum += _Lamp1[i].rgb * k * lerp(.02, 1, visible(owner, -1, p, _Lamp0[i].xyz));
    }
    return sum;
}

// ---------------------------------------------------------------- snow that lies
float deposit(int j, float2 at, float2 noise, float seam, float amount)
{
    if (amount <= .001 || _Face0[j].w == BACKDROP && _More.y < .5) return 0;
    float grain = hash2(floor(noise));
    if (level(j))
    {
        float bank = mound(noise * float2(.037, .135) + float2(2.3, 1.8)), clump = mound(noise * float2(.182, .4) - 2), edge = .53 * bank + .26 * clump + .035 * grain + .067 + .3 * seam;
        float full = smoothstep(-.095, .075, amount - edge); if (_More.w > 0) full = floor(full * 3 + .5) / 3; return full * (.79 + .1 * bank + .055 * clump + .015 * grain);
    }
    [loop] for (int k = 1; k <= 3; k++)        // the upper 1 to 3 dots of an upright thing
    {
        float2 test = at - float2(0, k); if (test.y < 0 && _Face0[j].y - _Face0[j].z - _Face1[j].y <= _Around.y + .5) return 0;
        if (test.y < 0 || !covered(j, test)) return step(k - .95 + grain * .57, amount * 2.35);
    }
    return 0;
}

/// Where water stays. noise: place in the world.
float puddle(float2 noise, float wet, float only)
{
    if (only <= 0) return 1; float m = .66 * mound(noise * float2(.019, .071) + 7.7) + .34 * mound(noise * float2(.083, .23) + 3.1), t = lerp(.78, .34, wet);
    return lerp(1, smoothstep(t - .07, t + .07, m), only);
}

// ---------------------------------------------------------------- what falls. A column of rain belongs to one place on the ground, so fall, splash and ring agree.
#define LANES 6
#define FOREGROUND 3
static const float WIDTH = 11, FALL = 47;

float laneDepth(float lane, float part)
{
    float spacing = (_Air.w - _Air.z) / LANES; return lane >= LANES ? _Air.w + (lane - LANES + part) * max(spacing, (_Air.w - _Air.z) * .2) : _Air.z + (lane + part) * spacing;
}
float4 column(float index, float lane)
{
    float2 k = float2(index, lane); return float4((index + .15 + .70 * hash2(k + 91.43)) * WIDTH, laneDepth(lane, .09 + .82 * hash2(k + 33.15)), hash2(k + 71.93), hash2(k + 5.33));
}
float travel(float4 stream) { return stream.z * FALL + _Sky.w * (86 + 49 * stream.w); }
float gate(float flight, float4 stream, float amount) { return step(hash2(float2(flight + stream.z, stream.w) * 177.3), amount); }
float turn(float a, float b) { return a - b * floor(a / b); }

float3 storm(float2 p, float depthRow)
{
    if (_Now.x + _Now.y < .001) return 0;
    float wind = _Air.x * .48; float3 sum = 0; bool side = _More.y > .5;
    [loop] for (int lane = 0; lane < LANES + FOREGROUND; lane++)
    {
        float z = laneDepth(lane, .5), depth = (lane + 1.) / (LANES + FOREGROUND), shear = p.x - wind * (p.y - z), index = floor(shear / WIDTH);
        float4 stream = column(index, lane); if (stream.y <= depthRow || p.y >= stream.y) continue;
        float h = stream.y - p.y, strength = 0; bool flake = false;
        if (_Now.x > .001 && abs(shear - stream.x) < .54)
        {
            float phase = travel(stream) + h, age = turn(phase, FALL), tail = 2 + 4 * depth;
            if (age < tail) strength = gate(floor(phase / FALL), stream, _Now.x) * (.39 + .52 * depth) * (1 - age / tail * .78);
        }
        if (_Now.y > .001)
        {
            float phase = h + stream.z * 39 + _Sky.w * (10 + 10 * stream.w), y = turn(phase + 1, 39) - 1, drift = 2 * sin(phase * .041 + 2 * _Sky.w + stream.z * 15), radius = .6 + step(.86, stream.z) * .42;
            if (abs(y) < radius && abs(shear - stream.x - drift) < radius && gate(floor((phase + 1) / 39), stream, _Now.y) > 0) { flake = true; strength = .42 + .52 * depth; }
        }
        if (strength < .001 || side && p.y > ceiling(shear, z, wind)) continue;
        float3 q = float3(p.x, h / C, stream.y / S); if (exposed(-1, q, wind) < .5) continue;
        float3 light = _Sky.rgb * 1.07;
        [loop] for (int i = 0; i < (int)_Many.y; i++) { float k = reach(distance(q, _Lamp0[i].xyz), _Lamp0[i].w); if (k > .001) light += _Lamp1[i].rgb * k * visible(-1, -1, q, _Lamp0[i].xyz); }
        sum += strength * light * (flake ? float3(.5, .62, .75) : float3(.16, .23, .31));
    }
    return sum;
}

/// Where rain hits a silhouette seen from the side, a few dots jump up.
float splash(float2 p)
{
    if (_More.y < .5 || _Now.x < .001) return 0; float wind = _Air.x * .48, sum = 0;
    [loop] for (int lane = 0; lane < LANES + FOREGROUND; lane++)
    {
        float z = laneDepth(lane, .5), shear = p.x - wind * (p.y - z), index = floor(shear / WIDTH);
        [loop] for (int across = -1; across <= 1; across++)
        {
            float4 stream = column(index + across, lane); float row = ceiling(stream.x, z, wind); if (row > 1e5 || p.y > row || p.y < row - 4) continue;
            float phase = travel(stream) + stream.y - row, age = turn(phase, FALL); if (age > 16 || gate(floor(phase / FALL), stream, _Now.x) < .5) continue;
            float u = age / 16, away = abs(p.x - stream.x - wind * (row - z)); sum += abs(away - (.8 + 3.2 * u)) < .55 && abs(row - p.y - .5 - 10 * u * (1 - u)) < .55 ? (.75 - .5 * u) : 0;
        }
    }
    return sum;
}

/// Rings of the rain and of drops from eaves: xy bends the reflection, z shines.
float3 ripples(float3 p, float film)
{
    float3 sum = 0; if (film <= .001) return 0;
    [loop] for (int i = 0; i < (int)_Many.w && p.y < .01; i++)
    {
        float2 to = float2(p.x, p.z * S) - _Rings[i].xy - .5; to.y *= 2.25; float radius = length(to); if (radius > 9) continue;
        float age = _Rings[i].z / 800, delta = radius - 7.5 * sqrt(age), crest = max(0, 1 - abs(delta) * 1.12) * (1 - age) * film * min(1.5, _Rings[i].w / 1.5);
        sum.xy += crest * sign(delta) * to / max(.8, radius) * .065; sum.z += crest * (.3 + .3 * step(age, .15));
    }
    if (_Now.x < .001) return sum;
    float wind = _Air.x * .48, stepZ = (_Air.w - _Air.z) / LANES, z = p.z * S, middle = clamp(floor((z - _Air.z) / stepZ), 0, LANES - 1);
    [loop] for (int lane = -1; lane <= 1; lane++)
    {
        float band = middle + lane; if (band < 0 || band >= LANES) continue;
        float centre = _Air.z + (band + .5) * stepZ, index = floor((p.x - wind * (z - centre - p.y * C)) / WIDTH);
        [loop] for (int across = -1; across <= 1; across++)
        {
            float4 stream = column(index + across, band); float2 to = float2(p.x - stream.x - wind * (stream.y - centre - p.y * C), (z - stream.y) * 2.25); if (abs(to.x) > 5 || abs(to.y) > 5) continue;
            float phase = (travel(stream) + p.y * C) / FALL, age = frac(phase); if (age > .82 || gate(floor(phase), stream, _Now.x) < .5) continue;
            float radius = length(to), delta = radius - 5.3 * age, ring = max(0, 1 - abs(delta) * 1.12) * (1 - age);
            sum += float3(ring * sign(delta) * to / max(.8, radius) * .048, ring * (.18 + .3 * step(age, .15)));
        }
    }
    return sum;
}

// ---------------------------------------------------------------- reflections on wet ground
float3 wetMirror(int owner, float3 p, float3 n, float film, float2 ripple)
{
    float2 grid = floor(float2(p.x, p.z * S)); float wave = sin(grid.y * 2.7 + grid.x * .17 + _Sky.w * 1.9), jitter = hash2(float2(floor(grid.x / 4 + hash2(grid.yy + 5)), grid.y)) - .5;      // dashes of 4 px, single dots would look like noise
    float2 spread = float2(wave * .015 + jitter * .014, jitter * .022) + n.xz * .18 + ripple; float3 ray = normalize(float3(spread.x, S + spread.y, -C)), sum = 0;
    float path = 1e5; int first = -1; float2 at = 0;
    [loop] for (int j = 0; j < (int)_Many.x; j++) { if (j == owner || _Face0[j].w == GROUND) continue; float2 q; float t = hit(j, p, ray, path, q); if (t > 0) { first = j; at = q; path = t; } }
    if (first >= 0)
    {
        int3 uv = spot(first, at); sum = sq3(_Lit.Load(uv).rgb); if (_Face4[first].w > .5 && _Mask.Load(uv).g > .5) sum *= 1 - lerp(_Face4[first].y, _Face4[first].x, .5) * LOSS;
        sum *= .18 + .48 * (1 - smoothstep(8, 145, path));
    }
    [loop] for (int i = 0; i < (int)_Many.y; i++)      // uneven stone draws the light of a lamp out to a band
    {
        float3 to = _Lamp0[i].xyz - p; if (to.y < .01) continue; float d = max(.01, length(to)); float3 l = to / d;
        float dx = (l.x - ray.x) * max(d, 6), dy = dot(l, float3(0, C, S)) - spread.y, streak = exp(-sq(dx / (1.1 + .014 * d)) - sq(dy * 2.65)), sheen = exp(-sq(dx / (3 + .04 * d)) - sq(dy * 1.95));
        float k = (.68 * streak + .26 * sheen) * reach(d, _Lamp0[i].w * 1.75); if (k > .0002) sum += (_Lamp1[i].rgb + .09 * length(_Lamp1[i].rgb) * streak) * k * visible(owner, -1, p, _Lamp0[i].xyz);
    }
    return film * sum * (.82 + .25 * jitter + .11 * wave);
}

/// Darker where something touches the ground. Something in the air leaves it clear.
float contact(int owner, float3 p)
{
    float shade = 0;
    [loop] for (int j = 0; j < (int)_Many.x; j++)
    {
        if (j == owner || _Face0[j].w != STANDING || ((int)_Face3[j].z & 1) == 0) continue;
        float dz = p.z * S - _Face0[j].y, x = p.x - _Face0[j].x, y = _Face1[j].y + _Face0[j].z - p.y * C, weight = 0; if (abs(dz) > 3 || x < -2 || x > _Face1[j].x + 2 || y < 0 || y > _Face1[j].y + 4) continue;
        [loop] for (int k = -1; k <= 1; k++)
        {
            float u = floor(x) + .5 + k; if (u < 0 || u >= _Face1[j].x) continue;
            [loop] for (int h = 0; h < 5; h++) { float2 at = float2(u, y - .5 - h); if (at.y < 0 || at.y >= _Face1[j].y) continue; if (covered(j, at)) { weight += (k == 0 ? .5 : .25) * (1 - h * .18); break; } }
        }
        shade = max(shade, weight * exp(-dz * dz * .54));
    }
    return 1 - .84 * shade;
}

// ---------------------------------------------------------------- light that comes back from lit things
/// Sum over the patches. _Patches: x, height, row, px above the lower edge | area, face, kind; _Strip: their light, part of the patch that is not empty.
float3 indirect(int receiver, float3 p, float3 n, bool both)
{
    float3 sum = 0;
    [loop] for (int i = 0; i < (int)_Many.z; i++)
    {
        float4 a = _Patches.Load(int3(i, 1, 0)); if ((int)a.y == receiver) continue; float4 g = _Patches.Load(int3(i, 0, 0)), light = _Strip.Load(int3(i, 0, 0)); bool flat_ = a.z == GROUND || a.z == ROOF;
        float3 other = float3(g.x, g.y / C, g.z / S) + (flat_ ? float3(0, 0, -g.w / S) : float3(0, g.w / C, 0)), to = other - p; float d2 = max(dot(to, to), .001); float3 dir = to / sqrt(d2);
        float into = dot(n, dir), from = flat_ ? -dir.y : -dir.z, area = a.x * light.a; if (both) into = abs(into) * .86 + .14; if (a.z == STANDING) from = abs(from);
        float form = max(into, 0) * max(from, 0) * area / (PI_ * d2 + area); if (form < .00028 || max(light.r, max(light.g, light.b)) * form < .000025) continue;
        sum += light.rgb * form * visible(receiver, (int)a.y, p, other);
    }
    return sum;
}

// ---------------------------------------------------------------- tracks: x water pushed aside, y foam, z pressed snow, w snow thrown up
float4 tracks(float3 p, float water, float snow, out float2 slope)
{
    slope = 0; float2 q = floor(float2(p.x, p.z * S)) - _Tracks.xy; if (any(q < 0) || any(q >= _Tracks.zw)) return 0;
    int3 uv = int3((int2)q + 1, 0); float4 dx = _TrackMap.Load(uv - int3(1, 0, 0)) - _TrackMap.Load(uv + int3(1, 0, 0)), dz = _TrackMap.Load(uv - int3(0, 1, 0)) - _TrackMap.Load(uv + int3(0, 1, 0)), h = float4(.47 * water, 0, -.61 * snow, .45 * snow);
    slope = clamp(float2(dot(dx, h), dot(dz, h) * S), -.58, .58); return _TrackMap.Load(uv);
}
#endif
