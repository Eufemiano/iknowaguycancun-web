"""Cancún Report · puerto cerrado por viento. SIN AUDIO (Franco pone la música). Uso: python3 reel.py <carpeta con 6344.jpg> <salida.mp4>
Reusa text() y seal() de tools/cancunreport/reel.py (sello fijo)."""
import sys, os, subprocess
import cv2, numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); SRC, OUT = sys.argv[1], sys.argv[2]; TMP = SRC + '/w'
sys.argv = ['x', TMP, OUT]
ns = {'__file__': HERE + '/../cancunreport/reel.py'}; exec(open(ns['__file__']).read().split('SHOTS = [')[0], ns)
text, seal, W, H = ns['text'], ns['seal'], 720, 1280
RAW = HERE + '/../../media/raw/'
S = [ # archivo, inicio, duración, texto
 ('BOATS', 10.0, 2.9, text([('BOAT TRIP IN CANCÚN', 82, 0), ('THIS WEEK?', 112, 1)], 170, ['Read this before you leave the hotel.'])),
 ('IMG_6286.mp4', 0.3, 2.9, text([('SUNDAY:', 104, 0), ('PORT CLOSED.', 112, 1)], 170, ['About 200 tour boats stayed in', 'at Isla Mujeres.'])),
 ('IMG_6276.mp4', 8.4, 2.9, text([("IT'S NOT THE RAIN.", 86, 0), ("IT'S THE WIND.", 104, 1)], 170, ['Strong north wind, small boats stay in.'])),
 ('6344.jpg', 0, 2.9, text([('MONDAY:', 104, 0), ('OPEN AGAIN.', 112, 1)], 170, ["Tuesday? Local reports don't match."])),
 ('IMG_6235.jpg', 0, 2.9, text([('ISLA MUJERES FERRY?', 78, 0), ('IT KEPT RUNNING.', 92, 1)], 170, ['Sunday, while tour boats were stopped.'])),
 ('IMG_6253.mp4', 42.6, 3.0, text([('ASK THAT MORNING:', 86, 0), ('IS THE PORT OPEN?', 86, 1)], 170, ['Then: new date or refund if it closes?'])),
 ('IMG_6252.mp4', 1.5, 2.7, text([('PORT CLOSED?', 100, 0), ('CENOTE DAY.', 112, 1)], 170, ["You don't need a boat for that."])),
 ('IMG_6276.mp4', 15.0, 2.5, text([('SEND THIS TO', 92, 0), ('WHOEVER BOOKED', 80, 0), ('THE BOAT.', 100, 1)], 170)),
]
def boats(ss, dur):
    """IMG_6286 con el nombre del yate difuminado (sigue el nombre cuadro por cuadro)"""
    c = cv2.VideoCapture(RAW+'IMG_6286.mp4'); c.set(1, int(11*30)); _, r = c.read(); r = cv2.resize(r, (W, H), interpolation=cv2.INTER_AREA)
    x0, y0, w, h = 415, 630, 130, 110; tpl = r[y0:y0+h, x0:x0+w]
    c.set(1, int(ss*30)); o = TMP+'/boats.mp4'
    p = subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','bgr24','-s',f'{W}x{H}','-r','30','-i','-','-c:v','libx264','-crf','12','-pix_fmt','yuv420p',o], stdin=subprocess.PIPE)
    for _ in range(int((dur+.3)*30)):
        im = cv2.resize(c.read()[1], (W, H), interpolation=cv2.INTER_AREA)
        _, v, _, (x, y) = cv2.minMaxLoc(cv2.matchTemplate(im[550:850], tpl, cv2.TM_CCOEFF_NORMED)); y += 550
        a, b, cc, d = x+22, y+76, min(x+100, W), y+106   # placa del nombre en popa
        im[b:d, a:cc] = cv2.GaussianBlur(im[b:d, a:cc], (0, 0), 6); p.stdin.write(im.tobytes())
    p.stdin.close(); p.wait(); return o
def photo(f, dur):
    im = cv2.imread(f); hh, ww = im.shape[:2]; cw = hh*9/16
    if '6235' in f:  # letreros de la plaza
        for a,b,c,d in ((1380,565,1570,630),(1285,455,1400,515),(1560,640,1680,735)): im[b:d,a:c] = cv2.GaussianBlur(im[b:d,a:c],(0,0),7)
    xs = (0.02*ww, 0.10*ww) if '6344' in f else (0.42*ww, 0.52*ww)
    o = TMP+'/'+os.path.basename(f)+'.mp4'; n = round((dur+.3)*30)
    p = subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','bgr24','-s',f'{W}x{H}','-r','30','-i','-','-c:v','libx264','-crf','12','-pix_fmt','yuv420p',o], stdin=subprocess.PIPE)
    for i in range(n):
        x = xs[0]+(xs[1]-xs[0])*i/n; s = H/hh
        p.stdin.write(cv2.warpAffine(im, np.float32([[s,0,-x*s],[0,s,0]]), (W, H), flags=cv2.INTER_AREA if s < 1 else cv2.INTER_CUBIC).tobytes())
    p.stdin.close(); p.wait(); return o
run = lambda a: subprocess.run(['ffmpeg','-v','error','-y']+a, check=True)
ENC = ['-an','-c:v','libx264','-crf','14','-pix_fmt','yuv420p','-r','30']; parts = []
for i, (f, ss, dur, im) in enumerate(S):
    im.save(f'{TMP}/t{i}.png'); o = f'{TMP}/p{i}.mp4'
    if f == 'BOATS': f, ss = boats(ss, dur), 0
    elif f.endswith('.jpg'): f = photo(SRC+'/'+f if f == '6344.jpg' else RAW+f, dur)
    else: f = RAW+f
    fade = '' if i == 0 else ',fade=in:st=0.1:d=0.2:alpha=1'
    run(['-ss',str(ss),'-t',str(dur+.2),'-i',f,'-loop','1','-framerate','30','-t',str(dur),'-i',f'{TMP}/t{i}.png','-filter_complex',f'[0:v]fps=30,scale={W}:{H}:flags=lanczos,setsar=1[v];[1:v]format=rgba{fade}[t];[v][t]overlay=0:0,format=yuv420p[o]','-map','[o]','-frames:v',str(round(dur*30))]+ENC+[o]); parts.append(o)
seal().save(f'{TMP}/seal.png')
run(['-loop','1','-framerate','30','-t','2.2','-i',f'{TMP}/seal.png']+ENC+[f'{TMP}/p9.mp4']); parts.append(f'{TMP}/p9.mp4')
open(TMP+'/l.txt','w').write(''.join(f"file '{p}'\n" for p in parts))
run(['-f','concat','-safe','0','-i',TMP+'/l.txt','-an','-c:v','libx264','-preset','slow','-crf','17','-pix_fmt','yuv420p','-profile:v','high','-r','30','-movflags','+faststart',OUT])
