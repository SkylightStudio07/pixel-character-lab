"""Verify real exported pixels and create a self-contained offline review page."""
from __future__ import annotations
import base64
import hashlib
import json
from pathlib import Path
import subprocess
import zipfile
from PIL import Image, ImageDraw, ImageChops
from build_character import ROOT, PXL, PALETTE, DURATIONS, BOBS, PARTS, run


def data_uri(path):
    return 'data:image/png;base64,'+base64.b64encode(path.read_bytes()).decode('ascii')


def verify(folder):
    frames=[Image.open(folder/'frames'/f'{i:02}.png').convert('RGBA') for i in range(8)]
    allowed={tuple(bytes.fromhex(c[1:])) for c in PALETTE.values()}
    sheet=Image.open(folder/'idle.png').convert('RGBA')
    atlas=json.loads((folder/'idle.json').read_text(encoding='utf-8'))
    assert sheet.size==(384,48)
    assert [f['duration'] for f in atlas['frames']]==DURATIONS
    used=set()
    for i,image in enumerate(frames):
        assert image.size==(48,48)
        assert set(image.getchannel('A').getdata()) <= {0,255}
        colors={p[:3] for p in image.getdata() if p[3]}
        assert colors <= allowed;used.update(colors)
        assert image.getbbox()[3]==43
        assert image.crop((0,35,32,48)).tobytes()==frames[0].crop((0,35,32,48)).tobytes()
        assert sheet.crop((48*i,0,48*(i+1),48)).tobytes()==image.tobytes()
        # The first and final drawing are exactly equal, including RGB and alpha.
    assert frames[0].tobytes()==frames[-1].tobytes()
    layers=folder/'layers';layers.mkdir(exist_ok=True)
    names=[*PARTS,'grip_hand']
    checked=0
    for name in names:
        original=None
        for i in range(8):
            out=layers/f'{name}-{i:02}.png'
            run('png',folder/'moss-courier.aseprite',out,'--frame',i,'--layer',name)
            im=Image.open(out).convert('RGBA')
            if i==0:original=im
            if name=='face_details' and i==6:continue
            restored=Image.new('RGBA',im.size)
            restored.paste(im,(0,0 if name=='legs' else -BOBS[i]))
            assert restored.tobytes()==original.tobytes(),(name,i,'unexpected pixel redraw')
            checked+=1
    gif=Image.open(folder/'idle.gif');gif_times=[]
    for i in range(gif.n_frames):gif.seek(i);gif_times.append(gif.info['duration'])
    assert sum(gif_times)==sum(DURATIONS)
    report=dict(canvas=[48,48],sourceFrames=8,paletteBudget=20,actualOpaqueColors=len(used),
        binaryAlpha=True,footRegionUnchanged=True,exactClosedLoop=True,
        unchangedLayerChecks=checked,onlyExceptions=['scarf_tail shapes','face_details blink'],
        gifFrames=gif.n_frames,gifTotalDurationMs=sum(gif_times),spriteTotalDurationMs=sum(DURATIONS),
        sourceSha256=hashlib.sha256((ROOT/'source'/'moss-courier-v3.pxl').read_bytes()).hexdigest(),
        generatedBy='LLM-authored pxl script; deterministic CPU rasterization',imageModelUsed=False,
        browserUIVerified=False,
        browserNote='In-app browser disallows file URLs; no local server or workaround was started.',
        artisticQualityAutomaticallyCertified=False)
    mcp_check=ROOT/'mcp-read-check.json'
    if mcp_check.is_file():
        reply=json.loads(mcp_check.read_text(encoding='utf-8'))
        report['mcpReadExistingSpriteVerified']='error' not in reply and not reply.get('result',{}).get('isError',False)
    (folder/'validation.json').write_text(json.dumps(report,indent=2),encoding='utf-8')
    return frames,report


HTML='''<!doctype html>
<html lang="ko"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>도트 작업실 · 이끼길 전령</title>
<style>
:root{color-scheme:dark;--paper:#161d25;--card:#202a35;--line:#354451;--ink:#eaf2ed;--muted:#abbdbd;--mint:#9be2bd;--zoom:7;--cell:7px}
*{box-sizing:border-box}body{margin:0;background:var(--paper);color:var(--ink);font:15px/1.6 system-ui,sans-serif}main{max-width:1160px;margin:auto;padding:38px 24px 64px}.eyebrow{color:var(--mint);font-size:12px;letter-spacing:.16em}h1{font-size:30px;margin:5px 0}p{margin:8px 0;color:var(--muted)}.badge{display:inline-block;color:#c6e2d5;background:#263e3b;border:1px solid #3f6053;border-radius:30px;font-size:12px;padding:3px 10px;margin:9px 5px 0 0}.tools{display:flex;gap:12px;align-items:center;flex-wrap:wrap;margin:26px 0 14px}button,select{font:inherit;color:var(--ink);background:#2a3743;border:1px solid #52616c;padding:8px 13px;border-radius:7px;cursor:pointer}button:hover,select:hover{border-color:var(--mint)}button.primary{background:var(--mint);color:#182a24;border-color:var(--mint);min-width:100px}.controls label{white-space:nowrap}.grid{display:grid;grid-template-columns:1fr 1fr;gap:16px}article{border:1px solid var(--line);border-radius:12px;overflow:hidden;background:var(--card)}header{padding:14px 18px;display:flex;align-items:center;justify-content:space-between}header span{color:var(--muted);font-size:12px}.stage{position:relative;min-height:370px;overflow:auto;display:grid;place-items:center;background:#202b38;padding:20px}.stage[data-bg=light]{background:#eee6d6}.stage[data-bg=checker]{background:repeating-conic-gradient(#35434c 0 25%,#243039 0 50%) 0/20px 20px}.canvaswrap{position:relative;line-height:0}.canvaswrap.gridlines:after{content:'';position:absolute;inset:0;background-image:linear-gradient(to right,#ffffff25 1px,transparent 1px),linear-gradient(to bottom,#ffffff25 1px,transparent 1px);background-size:var(--cell) var(--cell);pointer-events:none}canvas.zoom{width:calc(48px * var(--zoom));height:calc(48px * var(--zoom));image-rendering:pixelated;image-rendering:crisp-edges}.under{padding:14px 18px;display:flex;align-items:center;gap:14px}.under canvas{width:48px;height:48px;image-rendering:pixelated}.under p{font-size:12px}.timeline{padding:18px;background:var(--card);border:1px solid var(--line);border-radius:10px;margin-top:16px}.transport{display:flex;align-items:center;gap:10px;flex-wrap:wrap}input[type=range]{accent-color:var(--mint);flex:1;min-width:160px}#readout{font-variant-numeric:tabular-nums;color:var(--muted)}.strip{overflow:auto;margin-top:18px;border-top:1px solid var(--line);padding-top:15px}.strip img{width:1536px;height:192px;image-rendering:pixelated;display:block}.notes{display:grid;grid-template-columns:1.2fr 1fr;gap:24px;margin-top:30px}h2{font-size:18px;margin:0 0 10px}.swatches{display:flex;flex-wrap:wrap;gap:6px}.swatch{width:27px;height:27px;border:1px solid #ffffff45;border-radius:4px}.links{display:flex;gap:10px;flex-wrap:wrap;margin-top:24px}a{color:var(--mint)}a.download{padding:9px 13px;border:1px solid #4f7162;border-radius:7px;text-decoration:none}.small{font-size:12px}.key{border:1px solid #52616c;padding:0 4px;border-radius:3px}details{margin-top:25px;color:var(--muted)}@media(max-width:760px){.grid,.notes{grid-template-columns:1fr}.stage{min-height:350px}main{padding:24px 14px}.tools{gap:8px}}
</style>
<main><div class="eyebrow">PIXEL CHARACTER LAB · STUDY 01</div><h1>이끼길 전령</h1>
<p>후드와 스카프를 두른 작은 검사. 직접 작성한 픽셀과 파츠로 만든 첫 캐릭터 실험.</p>
<span class="badge">48 × 48</span><span class="badge">공통 팔레트 20색</span><span class="badge">원본 파츠 유지</span><span class="badge">서버 없이 실행</span>
<div class="tools controls"><label>배율 <select id="zoom"><option>1</option><option>4</option><option>6</option><option selected>7</option><option>8</option><option>10</option></select></label>
<label>배경 <select id="background"><option value="dark">어둡게</option><option value="light">밝게</option><option value="checker">체커보드</option></select></label>
<label><input type="checkbox" id="pixelgrid"> 픽셀 격자</label><label><input type="checkbox" id="silhouette"> 실루엣만</label></div>
<div class="grid"><article><header><strong>기준 스프라이트</strong><span>정지 · 원본 1장</span></header><div class="stage"><div class="canvaswrap"><canvas class="zoom" id="standing" width="48" height="48"></canvas></div></div><div class="under"><canvas id="standingNative" width="48" height="48"></canvas><p>실제 크기 1배<br>밝은 배경에서도 윤곽을 확인해 보세요.</p></div></article>
<article><header><strong>Idle</strong><span>8프레임 · 2.30초</span></header><div class="stage"><div class="canvaswrap"><canvas class="zoom" id="motion" width="48" height="48"></canvas></div></div><div class="under"><canvas id="motionNative" width="48" height="48"></canvas><p>발 고정 · 상체 1픽셀 호흡<br>스카프 후행 · 짧은 눈 깜빡임</p></div></article></div>
<div class="timeline"><div class="transport"><button id="play" class="primary">일시 정지</button><button id="prev" aria-label="이전 프레임">←</button><button id="next" aria-label="다음 프레임">→</button><input id="seek" aria-label="프레임 선택" type="range" min="0" max="7" value="0"><span id="readout" aria-live="off"></span></div><p class="small"><span class="key">Space</span> 재생/정지 · <span class="key">←</span> <span class="key">→</span> 한 장씩 보기</p><div class="strip"><img id="strip" alt="Idle 전체 8프레임을 나란히 배치한 시트"></div></div>
<div class="notes"><section><h2>이번에 지킨 것</h2><p>발·다리는 같은 픽셀을 유지하고, 상체는 원본 파츠를 한 칸 이동합니다. 얼굴은 깜빡일 때만 바꾸고, 스카프는 세 모양을 순서대로 교체합니다.</p><p class="small">첫 비교용 시제품입니다. 걷기·공격과 복잡한 캐릭터의 품질은 아직 검증하지 않았습니다.</p></section><section><h2>캐릭터 팔레트</h2><div id="swatches" class="swatches"></div><p class="small">프레임 전체가 같은 색 목록을 사용합니다. 투명도는 0 또는 255입니다.</p></section></div>
<div class="links"><a class="download" href="moss-courier-test.zip" download>소스·편집본·시트 묶음</a><a class="download" href="artifacts/v3/idle.gif" download>Idle GIF</a><a class="download" href="artifacts/v3/moss-courier.aseprite" download>Aseprite 편집본</a><a href="artifacts/v3/idle.png">원본 PNG 시트</a></div>
<details><summary>수정 기록</summary><p>v1: 실루엣·색·파츠 구성 → v2: 두 눈과 검을 잡은 손 보강 → v3: 깜빡임을 짧은 가로 눈꺼풀로 수정. 이전 버전은 artifacts 폴더에 보존했습니다.</p></details>
<p id="error" role="alert"></p></main>
<script id="lab-data" type="application/json">__DATA__</script>
<script>
'use strict';
const cfg=JSON.parse(document.getElementById('lab-data').textContent), sheet=new Image();
const $=id=>document.getElementById(id);
let frame=0,playing=!matchMedia('(prefers-reduced-motion: reduce)').matches,elapsed=0,last=0,ready=false;
function paint(id,index){const canvas=$(id),c=canvas.getContext('2d');c.imageSmoothingEnabled=false;c.clearRect(0,0,48,48);c.drawImage(sheet,index*48,0,48,48,0,0,48,48);if($('silhouette').checked){c.globalCompositeOperation='source-in';c.fillStyle='#74bca4';c.fillRect(0,0,48,48);c.globalCompositeOperation='source-over';}}
function render(){if(!ready)return;paint('standing',0);paint('standingNative',0);paint('motion',frame);paint('motionNative',frame);$('seek').value=String(frame);$('readout').textContent=`${frame+1} / 8 · ${cfg.durations[frame]} ms`;$('play').textContent=playing?'일시 정지':'재생';}
function step(direction){playing=false;frame=(frame+direction+8)%8;elapsed=0;render();}
$('play').onclick=()=>{playing=!playing;elapsed=0;render();};$('prev').onclick=()=>step(-1);$('next').onclick=()=>step(1);
$('seek').oninput=()=>{playing=false;frame=Number($('seek').value);elapsed=0;render();};
$('zoom').onchange=()=>{const z=Number($('zoom').value);document.documentElement.style.setProperty('--zoom',z);document.documentElement.style.setProperty('--cell',z+'px');};
$('background').onchange=()=>document.querySelectorAll('.stage').forEach(s=>s.dataset.bg=$('background').value);
$('pixelgrid').onchange=()=>document.querySelectorAll('.canvaswrap').forEach(s=>s.classList.toggle('gridlines',$('pixelgrid').checked));$('silhouette').onchange=render;
document.addEventListener('keydown',e=>{if(/INPUT|SELECT|BUTTON/.test(e.target.tagName))return;if(e.code==='Space'){e.preventDefault();$('play').click();}else if(e.key==='ArrowLeft'){e.preventDefault();step(-1);}else if(e.key==='ArrowRight'){e.preventDefault();step(1);}});
for(const hex of Object.values(cfg.palette)){const sw=document.createElement('div');sw.className='swatch';sw.style.background=hex;sw.title=hex;sw.setAttribute('aria-label',hex);$('swatches').append(sw);}
$('strip').src=cfg.sheet;sheet.onload=()=>{ready=true;render();};sheet.onerror=()=>{$('error').textContent='이미지를 열지 못했습니다. preview.html을 기본 브라우저에서 열어 주세요.';};sheet.src=cfg.sheet;
function tick(now){if(last&&playing&&ready){elapsed+=Math.min(now-last,200);let changed=false;while(elapsed>=cfg.durations[frame]){elapsed-=cfg.durations[frame];frame=(frame+1)%8;changed=true;}if(changed)render();}last=now;requestAnimationFrame(tick);}requestAnimationFrame(tick);
</script></html>'''


def main():
    folder=ROOT/'artifacts'/'v3';frames,report=verify(folder)
    for bg,name in (('#eee6d6','light'),('#202b38','dark')):
        canvas=Image.new('RGBA',(48,48),bg);canvas.alpha_composite(frames[0])
        canvas.resize((384,384),Image.Resampling.NEAREST).save(folder/f'standing-{name}.png')
    cfg=dict(sheet=data_uri(folder/'idle.png'),durations=DURATIONS,palette=PALETTE)
    (ROOT/'preview.html').write_text(HTML.replace('__DATA__',json.dumps(cfg)),encoding='utf-8')
    # Static strip is also useful in clients that cannot play GIF or local HTML.
    contact=Image.new('RGBA',(8*144,190),'#202b38');draw=ImageDraw.Draw(contact)
    for i,frame in enumerate(frames):
        contact.alpha_composite(frame.resize((144,144),Image.Resampling.NEAREST),(i*144,20))
        draw.text((i*144+9,170),f'{i+1} / {DURATIONS[i]}ms',fill='#dce6df')
    contact.save(folder/'contact-sheet.png')
    with zipfile.ZipFile(ROOT/'moss-courier-test.zip','w',zipfile.ZIP_DEFLATED) as z:
        for path in sorted(folder.rglob('*')):
            if path.is_file():z.write(path,path.relative_to(ROOT))
        for path in sorted((ROOT/'source').glob('*.pxl')):z.write(path,path.relative_to(ROOT))
        for name in ('preview.html','README.md','LESSONS.md','build_character.py','build_preview.py','requirements.txt','rebuild.bat','open-preview.bat'):
            path=ROOT/name
            if path.is_file():z.write(path,name)
    print(json.dumps(report,indent=2))


if __name__=='__main__':main()
