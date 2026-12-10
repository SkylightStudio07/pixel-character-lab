"""Author an original indexed sprite with pxl; CPU only, no services or models."""
from __future__ import annotations

import argparse
import json
from pathlib import Path
import subprocess
import textwrap

ROOT = Path(__file__).resolve().parent
PXL = ROOT / 'vendor' / 'pxl' / 'pxl.exe'
PALETTE = {
    'k':'#202337', 'd':'#244854', 'm':'#327b7b', 'l':'#63b6a4',
    'h':'#a1dcc0', 'p':'#b77969', 's':'#e6ad87', 'c':'#ffe1af',
    'b':'#594452', 'n':'#343449', 't':'#575a73', 'u':'#87859b',
    'r':'#a34546', 'o':'#e77948', 'y':'#ffbf70', 'g':'#84604f',
    'a':'#bc8b63', 'w':'#f1efd5', 'v':'#91a9b2', 'f':'#d4e1dd',
}
DURATIONS = [620,180,220,340,180,180,80,500]
BOBS = [0,0,-1,-1,-1,0,0,0]
SCARF_PHASES = [0,1,1,2,2,1,0,0]

# Far-to-near painter order. Each string character names one palette entry;
# periods are transparent. Distinctive contours are authored, not quantized.
PARTS = {
 'far_arm': (26,23, '''
    .kkk..
    kdddk.
    kdmmdk
    .kmmmk
    .kdmmk
    ..kssk
    ..kppk
    ...kk.
 '''),
 'legs': (17,32, '''
    .kkkkkkkkk....
    ktttknntttk...
    ktttknntttk...
    ktuuk.nnttk...
    ktttk..kntk...
    ktttk..knttk..
    kgggk..kgggk..
    kgaak..kgaak..
    kgggkk.kggggk.
    kggggak.kggaak
    .kkkkkk..kkkkk
 '''),
 'cloak': (14,20, '''
    .....kkkkkk......
    ....kddmmdk......
    ...kddmmmdkk.....
    ..kddmmmmmdk.....
    .kddmmmmmmmdk....
    .kddmmmdmmmdk....
    kddmmmdddmmmdk...
    kddmmdd.ddmmdk...
    kddmmd...ddmmdk..
    .kdddk....kdddk..
    ..kkk......kkk...
 '''),
 'coat': (18,22, '''
    ...kkkkkk...
    ..klllmmmk..
    .kllllmmmdk.
    klllllmmmmdk
    kllmlmmmdddk
    klmmlmmmdddk
    kllmmmmmdddk
    .kllmmmdddk.
    .kllmmmdddk.
    .kmmmmddddk.
    .kkkkkkkkkk.
 '''),
 'belt': (19,31, '''
    kgggggggggk
    kggggaagggk
    .kkkkkkkkk.
 '''),
 'hood': (17,5, '''
    ......kkkkk......
    ....kkllllmkk....
    ...kllllllmmmk...
    ..kllhhlllmmmmdk.
    .kllhllllmmmmmdk.
    .kllllmmmmmmmddk.
    kllllmmmmmmmdddk.
    klllmmkkkkkkdddk.
    kllmmkbbssccskdk.
    kllmkbssscccsskk.
    klmmkbsssscssssk.
    kmmmkbssssssssk..
    .kmmkbppsssssck..
    .kmmmkppssssk....
    ..kdddkpppsk.....
    ...kkkkkkkk......
 '''),
 'face_details': (23,14, '''
    .....
    wkw.k
    sss.s
    ...p.
 '''),
 'scarf_collar': (19,20, '''
    .kkkkkkkkk...
    kyyooooorrk..
    kyoooorrork..
    .koorrrork...
    ..kkkkkkk....
 '''),
 'near_arm': (16,24, '''
    ..kkkk...
    .kllmmk..
    kllllmdk.
    klllmmmk.
    .klmmmdk.
    ..kmmmmdk
    ...kssspk
    ...kssppk
    ....kkkk.
 '''),
 'weapon': (29,28, '''
    ..kk.......
    .kaak......
    ..kgk......
    .kvfvk.....
    ..kfvk.....
    ...kfvk....
    ...kvfvk...
    ....kvfvk..
    .....kvfvk.
    ......kvfk.
    .......kvk.
    ........k..
 '''),
}
SCARVES = [
 (10,23, '''
    ........kkkkk
    ....kkkkoyork
    ..kkyyooorrk.
    .kyyoooorrk..
    kyyooorrkk...
    .koorrkk.....
    ..kkkk.......
 '''),
 (10,23, '''
    ........kkkkk
    .....kkkoyork
    ...kkyooorrk.
    ..kyyooorrk..
    .kyyooorrk...
    kyoorrkkk....
    .kkkkk.......
 '''),
 (10,23, '''
    ........kkkkk
    .....kkkoyork
    ....kyooorrk.
    ...kyooorrk..
    ..kyyooorrk..
    .kyyoorrkk...
    ..kkkkkk.....
 '''),
]


def grid(x, y, rows):
    rows=textwrap.dedent(rows).strip().splitlines()
    assert all(set(row) <= set(PALETTE)|{'.','_'} for row in rows)
    width=max(map(len,rows))
    return f'grid {x} {y}\n'+'\n'.join(row.ljust(width,'.') for row in rows)+'\nend\n'


def build_script(revision):
    parts=dict(PARTS)
    if revision!='v1':
        # Two eye sizes convey the three-quarter view. Pupils stay deliberately
        # inside the face, separated from the hood's dark rim by skin pixels.
        parts['face_details']=(23,14, '''
            ppp.pp
            wwk.wk
            swk.sk
            ssspss
            ..p...
        ''')
        # Front fingers sit on the grip; they travel with the arm and weapon.
        parts['grip_hand']=(29,28, '''
            psk.
            spk.
            .pk.
        ''')
    lines=['// Original character: Moss Courier / 이끼길 전령. No image generator.',
           '// 48x48 indexed; top-left light; baseline y=42; pivot (24,43).',
           'sprite 48 48 indexed']
    lines += [f'color {key} {value}' for key,value in PALETTE.items()]
    for name, (x,y,rows) in parts.items():
        lines += [f'layer {name}', grid(x,y,rows)]
    lines += ['layer scarf_tail',grid(*SCARVES[0]),f'frame 0 dur={DURATIONS[0]}']
    for frame in range(1,len(DURATIONS)):
        lines += [f'frame {frame} from 0 dur={DURATIONS[frame]}']
        bob=BOBS[frame]
        for name in parts:
            if name!='legs' and bob:lines += [f'layer {name}',f'move 0 {bob}']
        lines += ['layer scarf_tail','erase all()',grid(*SCARVES[SCARF_PHASES[frame]])]
        if bob:lines += [f'move 0 {bob}']
        if frame==6:
            closed='''
                .....
                ppk.p
                sss.s
                ...p.
            ''' if revision=='v1' else '''
                ppp.pp
                pkk.kk
                sss.ss
                ssspss
                ..p...
            '''
            if revision=='v2':closed=closed.replace('pkk.kk','ppk.pk')
            lines += ['layer face_details','erase all()',grid(23,14,closed)]
    lines += ['tag idle 0 7 forward']
    return '\n'.join(lines)+'\n'


def run(*args):
    result=subprocess.run([str(PXL),*map(str,args)],cwd=ROOT,capture_output=True,text=True,encoding='utf-8')
    if result.returncode:raise RuntimeError(result.stdout+'\n'+result.stderr)
    return result.stdout


def main():
    parser=argparse.ArgumentParser();parser.add_argument('--revision',choices=['v1','v2','v3'],default='v3');args=parser.parse_args()
    folder=ROOT/'artifacts'/args.revision;folder.mkdir(parents=True,exist_ok=True)
    source=ROOT/'source';source.mkdir(exist_ok=True)
    script=source/f'moss-courier-{args.revision}.pxl';script.write_text(build_script(args.revision),encoding='utf-8')
    sprite=folder/'moss-courier.aseprite'
    (folder/'build.log').write_text(run('eval',sprite,script,'--new','--quiet'),encoding='utf-8')
    run('png',sprite,folder/'standing.png','--frame','0')
    run('png',sprite,folder/'standing-8x.png','--frame','0','--scale','8','--bg','202b38')
    run('export',sprite,folder/'idle.png')
    run('export',sprite,folder/'idle.gif','--scale','6')
    run('png',sprite,folder/'idle-strip-4x.png','--strip','--scale','4','--bg','202b38')
    run('png',sprite,folder/'idle-onion-8x.png','--frame','2','--onion','--scale','8','--bg','202b38')
    (folder/'info.txt').write_text(run('info',sprite,'--bounds'),encoding='utf-8')
    (folder/'lint.txt').write_text(run('lint',sprite),encoding='utf-8')
    frames=folder/'frames';frames.mkdir(exist_ok=True)
    for i in range(len(DURATIONS)):run('png',sprite,frames/f'{i:02}.png','--frame',str(i))
    (folder/'recipe.json').write_text(json.dumps(dict(name='Moss Courier',original=True,canvas=[48,48],
        palette=PALETTE,pivot=[24,43],durations=DURATIONS,bob=BOBS,scarfPhases=SCARF_PHASES,
        unchangedLayer='legs',revision=args.revision,engine='pxl',imageModelUsed=False),indent=2),encoding='utf-8')
    print(folder)
    print((folder/'lint.txt').read_text(encoding='utf-8'))


if __name__=='__main__':main()
