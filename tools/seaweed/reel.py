"""Cancún Report · sargazo. SIN AUDIO (Franco pone la música). Uso: python3 reel.py <carpeta con 6351.mp4 6358.mp4 6357.jpg> <salida.mp4>
Reusa text() y seal() de tools/cancunreport/reel.py (sello fijo)."""
import sys, os, subprocess
from PIL import Image
HERE = os.path.dirname(os.path.abspath(__file__)); SRC, OUT = sys.argv[1], sys.argv[2]
code = open(HERE + '/../cancunreport/reel.py').read().split('SHOTS = [')[0]
ns = {'__file__': HERE + '/../cancunreport/reel.py'}; exec(code, ns)
text, seal, W, H = ns['text'], ns['seal'], 720, 1280
RAW = HERE + '/../../media/raw/'; TMP = SRC + '/build'; os.makedirs(TMP, exist_ok=True)
# foto: (x0,y0,ancho) inicial y final del recorte 9:16
SHOTS = [
 ('v', SRC+'/6358.mp4', 21.6, 2.8, text([('TULUM OR CANCÚN:', 92, 0), ("WHERE'S THE SEAWEED?", 72, 1)], 180, ['Cancún Report · Dec 28'])),
 ('p', SRC+'/6357.jpg', ((60,300,960),(110,410,900)), 3.0, text([('TULUM: SOME.', 118, 1)], 180, ['On the sand by the ruins, Dec 27.'])),
 ('v', SRC+'/6351.mp4', 11.6, 2.6, text([('SAME RUINS.', 100, 0), ('CLEANER CORNER.', 92, 1)], 180)),
 ('p', RAW+'IMG_6234.jpg', ((640,0,648),(860,0,648)), 3.0, text([('CANCÚN HOTEL ZONE:', 80, 0), ('LOW.', 130, 1)], 160, ['State beach map, Dec 18.', 'Satellite estimate, Dec 26.'])),
 ('v', SRC+'/6358.mp4', 25.5, 2.8, text([('FORECAST FOR THE COAST:', 64, 0), ('DOWN 93%.', 120, 1)], 170, ['Dec 22–28 vs. Dec 9–15 (CONABIO).'])),
 ('v', RAW+'IMG_5793.mp4', 2.0, 2.8, text([('IT MOVES EVERY DAY.', 82, 0), ('SO CAN YOU.', 110, 1)], 180)),
 ('p', RAW+'IMG_6170.jpg', ((300,0,1449),(420,200,1240)), 2.4, text([('SEND THIS TO', 92, 0), ("WHOEVER'S COMING", 80, 0), ('WITH YOU.', 92, 0)], 190)),
]
run = lambda a, **k: subprocess.run(['ffmpeg','-v','error','-y']+a, check=True, **k)
ENC = ['-an','-c:v','libx264','-crf','14','-pix_fmt','yuv420p','-r','30']; parts = []
for i, (k, f, a, dur, im) in enumerate(SHOTS):
    im.save(f'{TMP}/t{i}.png'); n = round(dur*30); o = f'{TMP}/p{i}.mp4'
    if k == 'v':
        run(['-ss',str(a),'-t',str(dur),'-i',f,'-vf',f'fps=30,scale={W}:{H}:flags=lanczos,setsar=1','-frames:v',str(n)]+ENC+[f'{TMP}/b{i}.mp4'])
    else:
        ph = Image.open(f).convert('RGB'); (x0,y0,w0),(x1,y1,w1) = a
        p = subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r','30','-i','-']+ENC+[f'{TMP}/b{i}.mp4'], stdin=subprocess.PIPE)
        for j in range(n):
            t = j/(n-1); x, y, w = x0+(x1-x0)*t, y0+(y1-y0)*t, w0+(w1-w0)*t; h = w*16/9
            h = min(h, ph.height-y)
            p.stdin.write(ph.resize((W,H), Image.LANCZOS, box=(x,y,x+w,y+h)).tobytes())
        p.stdin.close(); assert p.wait() == 0
    fade = '' if i == 0 else ',fade=in:st=0.1:d=0.2:alpha=1'
    run(['-i',f'{TMP}/b{i}.mp4','-loop','1','-framerate','30','-t',str(dur),'-i',f'{TMP}/t{i}.png','-filter_complex',f'[1:v]format=rgba{fade}[t];[0:v][t]overlay=0:0,format=yuv420p[o]','-map','[o]','-frames:v',str(n)]+ENC+[o]); parts.append(o)
seal().save(f'{TMP}/seal.png')
run(['-loop','1','-framerate','30','-t','2.2','-i',f'{TMP}/seal.png']+ENC+[f'{TMP}/p9.mp4']); parts.append(f'{TMP}/p9.mp4')
open(TMP+'/l.txt','w').write(''.join(f"file '{p}'\n" for p in parts))
run(['-f','concat','-safe','0','-i',TMP+'/l.txt','-an','-c:v','libx264','-preset','slow','-crf','17','-pix_fmt','yuv420p','-profile:v','high','-r','30','-movflags','+faststart',OUT])
