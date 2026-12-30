"""Cancún Report · ¿frío en Año Nuevo? SIN AUDIO (Franco pone la música). Uso: python3 reel.py <carpeta con 6346.jpg y 6273.jpg> <salida.mp4>
Reusa text() y seal() de tools/cancunreport/reel.py (sello fijo)."""
import sys, os, subprocess
import cv2, numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); SRC, OUT = sys.argv[1], sys.argv[2]; TMP = SRC + '/w'; os.makedirs(TMP, exist_ok=True)
sys.argv = ['x', TMP, OUT]
ns = {'__file__': HERE + '/../cancunreport/reel.py'}; exec(open(ns['__file__']).read().split('SHOTS = [')[0], ns)
text, seal, W, H = ns['text'], ns['seal'], 720, 1280
RAW = HERE + '/../../media/raw/'
S = [ # archivo, inicio, duración, desenfoques, texto
 ('IMG_6082.mp4', 9.0, 2.9, [], text([('COLD IN CANCÚN ON', 84, 0), ("NEW YEAR'S EVE?", 98, 1)], 170, ['Cancún Report · updated Dec 29'])),
 ('IMG_6171-vertical.mp4', 0.5, 2.8, [], text([('DAYTIME:', 104, 0), ('75 TO 78°F.', 116, 1)], 170, ['Sun and clouds. Small chance of a shower.'])),
 ('IMG_6176.mp4', 0.2, 2.9, [], text([('MIDNIGHT:', 104, 0), ('ABOUT 70°F.', 116, 1)], 170, ['It could dip to 64°F before sunrise.'], grad=False)),
 ('IMG_6289.mp4', 0.5, 2.9, [(0,915,185,115),(405,1170,120,110)], text([('THE WIND IS WHAT', 88, 0), ("YOU'LL FEEL.", 104, 1)], 170, ['North wind, 10 to 25 mph.', "Forecasts don't agree on how strong."])),
 ('6273.jpg', 0, 2.8, [], text([('PACK ONE LAYER.', 96, 1), ('SKIP THE COAT.', 96, 0)], 170, ['A hoodie or a light jacket is enough.'])),
 ('6346.jpg', 0, 2.8, [], text([('SHOES YOU CAN', 96, 0), ('WALK IN.', 112, 1)], 170, ['Streets close around the city party.'])),
 ('IMG_6075.mp4', 12.0, 3.0, [], text([('CITY PARTY:', 100, 0), ('NOW 9:30 PM.', 112, 1)], 170, ['Malecón Tajamar, by the lagoon.', 'Drone show at midnight.'])),
 ('IMG_6082.mp4', 26.8, 2.5, [], text([('SEND THIS TO', 92, 0), ("WHOEVER'S", 92, 0), ('PACKING.', 104, 1)], 170)),
]
def photo(f, dur):
    im = cv2.imread(f); z = (1.0, 1.05)
    if '6346' in f: im = cv2.rotate(im, cv2.ROTATE_90_COUNTERCLOCKWISE); cx = 0.44   # pies abajo, escalera arriba
    else: cx = 0.375                                                             # sin cascanueces ni letrero
    hh, ww = im.shape[:2]; o = TMP+'/'+os.path.basename(f)+'.mp4'; n = round((dur+.3)*30)
    p = subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','bgr24','-s',f'{W}x{H}','-r','30','-i','-','-c:v','libx264','-crf','12','-pix_fmt','yuv420p',o], stdin=subprocess.PIPE)
    big = cv2.resize(im, None, fx=H/hh*1.25, fy=H/hh*1.25, interpolation=cv2.INTER_AREA); bh, bw = big.shape[:2]
    for i in range(n):
        s = H/bh*(z[0]+(z[1]-z[0])*i/n); vw = W/s; x = min(max(cx*bw-vw/2, 0), bw-vw); y = (bh-H/s)/2
        p.stdin.write(cv2.warpAffine(big, np.float32([[s,0,-x*s],[0,s,-y*s]]), (W, H), flags=cv2.INTER_LINEAR).tobytes())
    p.stdin.close(); p.wait(); return o
run = lambda a: subprocess.run(['ffmpeg','-v','error','-y']+a, check=True)
ENC = ['-an','-c:v','libx264','-crf','14','-pix_fmt','yuv420p','-r','30']; parts = []
for i, (f, ss, dur, bl, im) in enumerate(S):
    im.save(f'{TMP}/t{i}.png'); o = f'{TMP}/p{i}.mp4'
    f = photo(SRC+'/'+f, dur) if f.endswith('.jpg') else RAW+f
    fc = f'[0:v]fps=30,scale={W}:{H}:flags=lanczos,setsar=1[v0];'
    for j, (x,y,w,h) in enumerate(bl):
        w, h = min(w, W-x)//2*2, min(h, H-y)//2*2
        fc += f'[v{j}]split[a{j}][b{j}];[b{j}]crop={w}:{h}:{x}:{y},gblur=sigma=14[c{j}];[a{j}][c{j}]overlay={x}:{y}[v{j+1}];'
    fade = '' if i == 0 else ',fade=in:st=0.1:d=0.2:alpha=1'
    fc += f'[1:v]format=rgba{fade}[t];[v{len(bl)}][t]overlay=0:0,format=yuv420p[o]'
    run(['-ss',str(ss),'-t',str(dur+.2),'-i',f,'-loop','1','-framerate','30','-t',str(dur),'-i',f'{TMP}/t{i}.png','-filter_complex',fc,'-map','[o]','-frames:v',str(round(dur*30))]+ENC+[o]); parts.append(o)
seal().save(f'{TMP}/seal.png')
run(['-loop','1','-framerate','30','-t','2.2','-i',f'{TMP}/seal.png']+ENC+[f'{TMP}/p9.mp4']); parts.append(f'{TMP}/p9.mp4')
open(TMP+'/l.txt','w').write(''.join(f"file '{p}'\n" for p in parts))
run(['-f','concat','-safe','0','-i',TMP+'/l.txt','-an','-c:v','libx264','-preset','slow','-crf','17','-pix_fmt','yuv420p','-profile:v','high','-r','30','-movflags','+faststart',OUT])
