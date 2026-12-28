"""Cancún Report: tomas reales + sonido real + sello fijo. Uso: python3 reel.py <carpeta con 6198.mp4 y 6289.mp4> <salida.mp4>
El sello (seal()) es SIEMPRE el mismo en todos los reels."""
import sys, subprocess, os
from PIL import Image, ImageDraw, ImageFont, ImageFilter
SRC, OUT = sys.argv[1], sys.argv[2]
RAW = os.path.join(os.path.dirname(__file__), '../../media/raw/')
W, H = 720, 1280
CREAM, BLACK, RED, YEL = (243,235,221), (17,17,17), (215,38,30), (245,196,0)
AN = '/usr/share/fonts/truetype/google-fonts/ofl/anton/Anton-Regular.ttf'
IN = '/usr/share/fonts/opentype/inter/Inter-Bold.otf'
F = lambda p, s: ImageFont.truetype(p, s)

def text(lines, y, small=None, grad=True):
    """lines: [(texto, tamaño, resaltar)]"""
    im = Image.new('RGBA', (W, H)); g = Image.new('RGBA', (W, H))
    if grad:
        gd = ImageDraw.Draw(g)
        for i in range(H):
            a = int(95 * max(0, 1 - max(0, i - 560) / 260)); gd.line((0, i, W, i), fill=(10,10,10,a))
    d = ImageDraw.Draw(im); yy = y
    for t, s, hl in lines:
        f = F(AN, s); b = d.textbbox((0, 0), t, font=f); w, h = b[2]-b[0], b[3]-b[1]
        assert w < W - 60, (t, w)
        x = (W - w) // 2
        if hl:
            d.rectangle((x-18, yy-12, x+w+18, yy+h+14), fill=YEL)
        d.text((x-b[0], yy-b[1]), t, font=f, fill=BLACK if hl else CREAM); yy += h + 30
    if small:
        for t in small:
            f = F(IN, 31); w = d.textlength(t, font=f); assert w < W - 50, (t, w)
            d.text(((W-w)//2, yy+4), t, font=f, fill=CREAM); yy += 44
    sh = Image.new('RGBA', (W, H)); sh.putalpha(im.getchannel('A').filter(ImageFilter.GaussianBlur(9)).point(lambda v: int(v*.8)))
    return Image.alpha_composite(Image.alpha_composite(g, sh), im)

def seal():
    im = Image.new('RGBA', (W, H), BLACK + (255,)); d = ImageDraw.Draw(im)
    d.ellipse((W//2-34, 400, W//2+34, 468), fill=RED)
    f = F(AN, 96); t = 'You know a guy.'; w = d.textlength(t, font=f); d.text(((W-w)/2, 505), t, font=f, fill=CREAM)
    f = F(IN, 34); t = 'Tap WhatsApp on my profile.'; w = d.textlength(t, font=f); d.text(((W-w)/2, 665), t, font=f, fill=CREAM)
    return im

SHOTS = [  # archivo, inicio, duración, desenfoques (x,y,w,h), texto
 (RAW+'IMG_6082.mp4', 13.0, 3.0, [], text([('RAIN ALL WEEK', 104, 0), ('IN CANCÚN?', 104, 1)], 190, ['Cancún Report · Dec 28 to Jan 2'])),
 (RAW+'IMG_6075.mp4', 3.0, 3.0, [], text([('A 70% CHANCE OF RAIN', 70, 0), ("ISN'T 70% OF THE DAY.", 70, 1)], 200)),
 (SRC+'/6289.mp4', 4.0, 3.2, [(0,915,185,115),(405,1170,120,110)], text([('HOW MUCH RAIN?', 84, 0), ('0.04 INCHES A DAY.', 78, 1)], 210, ['At most, Mon to Thu. Quick showers.'])),
 (SRC+'/6198.mp4', 7.7, 3.2, [(255,1020,150,95),(275,735,95,105)], text([('WATCH THE', 100, 0), ('WIND INSTEAD.', 100, 1)], 170, ['North wind, up to 25 mph Monday.', 'Check the beach flag before you swim.'])),
 (RAW+'IMG_5822.mp4', 5.0, 3.0, [], text([('BEST BET FOR SUN?', 84, 0), ('SATURDAY, JAN 2.', 84, 1)], 160, ['Sun and a few clouds. About 80°F.'])),
 (RAW+'IMG_6171-vertical.mp4', 6.5, 2.6, [], text([('SEND THIS TO', 92, 0), ("WHOEVER'S COMING", 80, 0), ('WITH YOU.', 92, 0)], 210)),
]
TMP = SRC + '/build'; os.makedirs(TMP, exist_ok=True)
run = lambda a: subprocess.run(['ffmpeg','-v','error','-y']+a, check=True)
parts = []
for i, (f, ss, dur, bl, im) in enumerate(SHOTS):
    im.save(f'{TMP}/t{i}.png'); fc = f'[0:v]fps=30,scale={W}:{H}:flags=lanczos,setsar=1[v0];'
    for j, (x,y,w,h) in enumerate(bl):
        w, h = min(w, W-x)//2*2, min(h, H-y)//2*2
        fc += f'[v{j}]split[a{j}][b{j}];[b{j}]crop={w}:{h}:{x}:{y},gblur=sigma=14[c{j}];[a{j}][c{j}]overlay={x}:{y}[v{j+1}];'
    fade = '' if i == 0 else ',fade=in:st=0.1:d=0.2:alpha=1'
    fc += f'[1:v]format=rgba{fade}[t];[v{len(bl)}][t]overlay=0:0,format=yuv420p[o]'
    run(['-ss',str(ss),'-t',str(dur),'-i',f,'-loop','1','-framerate','30','-t',str(dur),'-i',f'{TMP}/t{i}.png','-filter_complex',fc,'-map','[o]','-an','-t',str(dur),'-c:v','libx264','-crf','14','-r','30',f'{TMP}/p{i}.mp4'])
    parts.append(f'{TMP}/p{i}.mp4')
seal().save(f'{TMP}/seal.png')
run(['-loop','1','-framerate','30','-t','2.2','-i',f'{TMP}/seal.png','-vf','format=yuv420p','-c:v','libx264','-crf','14','-r','30',f'{TMP}/p9.mp4']); parts.append(f'{TMP}/p9.mp4')
open(TMP+'/l.txt','w').write(''.join(f"file '{p}'\n" for p in parts))
run(['-f','concat','-safe','0','-i',TMP+'/l.txt','-c','copy',TMP+'/v.mp4'])
tot = sum(s[2] for s in SHOTS) + 2.2
# Sonido: mar (IMG_6171, seg. 6 a 12.3, en bucle con fundido) y la calle real de IMG_6198 durante su toma
sea = RAW + 'IMG_6171.mp4'; t0 = sum(s[2] for s in SHOTS[:3])
fc = ''.join(f'[{k}:a]atrim=6:12.3,asetpts=PTS-STARTPTS[s{k}];' for k in range(4))
fc += '[s0][s1]acrossfade=d=1[x1];[x1][s2]acrossfade=d=1[x2];[x2][s3]acrossfade=d=1[x3];'
fc += f"[x3]highpass=f=90,lowpass=f=9000,volume=8dB,volume='if(between(t,{t0},{t0+3.2}),0.35,1)':eval=frame,atrim=0:{tot}[sea];"
fc += f'[4:a]atrim=7.7:10.9,asetpts=PTS-STARTPTS,highpass=f=90,afade=in:d=0.25,afade=out:st=2.95:d=0.25,adelay={int(t0*1000)}:all=1[st];'
fc += f'[sea][st]amix=inputs=2:duration=first:normalize=0,afade=in:d=0.15,afade=out:st={tot-.7}:d=0.7,aformat=channel_layouts=stereo:sample_rates=48000[o]'
run(sum((['-i',sea] for _ in range(4)), []) + ['-i',SRC+'/6198.mp4','-filter_complex',fc,'-map','[o]',TMP+'/a.wav'])
import json, re
m = subprocess.run(['ffmpeg','-hide_banner','-i',TMP+'/a.wav','-af','loudnorm=I=-14:TP=-1.5:LRA=7:print_format=json','-f','null','-'],capture_output=True,text=True).stderr
j = json.loads(re.search(r'\{[^{}]*\}\s*$', m).group())
gain = -14 - float(j['input_i'])
run(['-i',TMP+'/v.mp4','-i',TMP+'/a.wav','-af',f'volume={gain}dB,aresample=192000,alimiter=limit=0.82:level=false,aresample=48000','-c:v','libx264','-preset','slow','-crf','18','-pix_fmt','yuv420p','-profile:v','high','-c:a','aac','-b:a','192k','-movflags','+faststart','-t',str(tot),OUT])
