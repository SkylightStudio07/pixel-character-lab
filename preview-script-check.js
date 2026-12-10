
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
