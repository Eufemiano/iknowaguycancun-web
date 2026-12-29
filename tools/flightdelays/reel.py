"""Cancún Report · retrasos de vuelos. SIN AUDIO (Franco pone la música). Uso: python3 reel.py <carpeta temporal> <salida.mp4>
Reusa text() y seal() de tools/cancunreport/reel.py (sello fijo)."""
import sys, os, subprocess
HERE = os.path.dirname(os.path.abspath(__file__)); TMP, OUT = sys.argv[1], sys.argv[2]
sys.argv = ['x', TMP, OUT]
code = open(HERE + '/../cancunreport/reel.py').read().split('SHOTS = [')[0]
ns = {'__file__': HERE + '/../cancunreport/reel.py'}; exec(code, ns)
text, seal, W, H = ns['text'], ns['seal'], 720, 1280
RAW = HERE + '/../../media/raw/'; os.makedirs(TMP, exist_ok=True)
FULL = f'scale={W}:{H}:flags=lanczos'
SHOTS = [  # archivo, inicio, duración, encuadre, desenfoques (x,y,w,h), texto
 ('IMG_6113.mp4', 0.0, 2.8, 'crop=720:1280:60:0', [], text([('FLYING TO CANCÚN', 92, 0), ('THIS WEEK?', 104, 1)], 150, ['Flights ran hours late on Monday.'])),
 ('IMG_6114.mp4', 0.2, 3.2, FULL, [(0,620,720,70)], text([('25 OF 82', 124, 1), ('RUNNING 1+ HOUR LATE.', 72, 0)], 150, ['U.S. arrivals due in Cancún,', 'Mon Dec 28, as of 3:50 PM.'])),
 ('PLANE', 0, 3.0, 'null', [(0,1150,720,130)], text([('CANCELED?', 112, 0), ('MOSTLY NO.', 112, 1)], 170, ['11 of 200 flights tracked, Mon 6 PM.'])),
 ('IMG_6113.mp4', 3.6, 3.2, 'crop=720:1280:330:90', [], text([('WHY? BUSY WEEK', 86, 0), ('+ DETOURS.', 96, 1)], 140, ["Flights are avoiding Cuba's airspace."])),
 ('IMG_6175.mp4', 25.0, 2.8, FULL, [], text([('BEFORE THE AIRPORT,', 80, 0), ('OPEN THE APP.', 104, 1)], 170, ["Your airline's. Both ways."])),
 ('IMG_6109.mp4', 0.2, 2.9, FULL, [(345,630,112,100)], text([('SEND YOUR RIDE', 92, 0), ('THE FLIGHT NUMBER.', 82, 1)], 170, ['Not just the landing time.'])),
 ('IMG_6150.mp4', 3.0, 2.5, FULL, [], text([('SEND THIS TO', 92, 0), ("WHOEVER'S FLYING", 80, 0), ('WITH YOU.', 92, 0)], 190)),
]
def plane():
    """IMG_6285 con el nombre de la aerolínea difuminado: sigue al avión cuadro por cuadro"""
    import numpy as np, cv2
    c = cv2.VideoCapture(RAW+'IMG_6285.mp4'); fps = c.get(5); c.set(1, int(2.5*fps)); o = TMP+'/plane.mp4'
    w = subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','bgr24','-s','720x1280','-r',str(fps),'-i','-','-c:v','libx264','-crf','12','-pix_fmt','yuv420p',o], stdin=subprocess.PIPE)
    for _ in range(int(3.3*fps)):
        ok, im = c.read()
        if not ok: break
        im = im[0:1280, 360:1080].copy(); g = cv2.cvtColor(im, 6).astype(int); r = g[700:1050]
        m = (r < cv2.blur(r.astype('float32'), (201,201)) - 45).astype('uint8')
        n, _l, st, _c = cv2.connectedComponentsWithStats(cv2.dilate(m, np.ones((9,9)))); k = 1 + st[1:, 4].argmax() if n > 1 else 0
        if k:
            x, y, bw, bh, _a = st[k]; y += 700; x1 = x + int(bw*.62)
            sub = im[y:y+bh, x:x1]; b = cv2.GaussianBlur(sub, (0,0), 5); mk = np.zeros(sub.shape[:2], 'float32'); mk[6:-6, 6:-6] = 1; mk = cv2.GaussianBlur(mk, (0,0), 3)[..., None]
            im[y:y+bh, x:x1] = (b*mk + sub*(1-mk)).astype('uint8')
        w.stdin.write(im.tobytes())
    w.stdin.close(); w.wait(); return o
run = lambda a: subprocess.run(['ffmpeg','-v','error','-y']+a, check=True)
ENC = ['-an','-c:v','libx264','-crf','14','-pix_fmt','yuv420p','-r','30']; parts = []
for i, (f, ss, dur, frame, bl, im) in enumerate(SHOTS):
    im.save(f'{TMP}/t{i}.png'); o = f'{TMP}/p{i}.mp4'; n = round(dur*30)
    fc = f'[0:v]fps=30,{frame},setsar=1[v0];'
    for j, (x,y,w,h) in enumerate(bl):
        fc += f'[v{j}]split[a{j}][b{j}];[b{j}]crop={w}:{h}:{x}:{y},gblur=sigma=7[c{j}];[a{j}][c{j}]overlay={x}:{y}[v{j+1}];'
    fade = '' if i == 0 else ',fade=in:st=0.1:d=0.2:alpha=1'
    fc += f'[1:v]format=rgba{fade}[t];[v{len(bl)}][t]overlay=0:0,format=yuv420p[o]'
    run(['-ss',str(ss),'-t',str(dur+.2),'-i',plane() if f == 'PLANE' else RAW+f,'-loop','1','-framerate','30','-t',str(dur),'-i',f'{TMP}/t{i}.png','-filter_complex',fc,'-map','[o]','-frames:v',str(n)]+ENC+[o]); parts.append(o)
seal().save(f'{TMP}/seal.png')
run(['-loop','1','-framerate','30','-t','2.2','-i',f'{TMP}/seal.png']+ENC+[f'{TMP}/p9.mp4']); parts.append(f'{TMP}/p9.mp4')
open(TMP+'/l.txt','w').write(''.join(f"file '{p}'\n" for p in parts))
run(['-f','concat','-safe','0','-i',TMP+'/l.txt','-an','-c:v','libx264','-preset','slow','-crf','17','-pix_fmt','yuv420p','-profile:v','high','-r','30','-movflags','+faststart',OUT])
