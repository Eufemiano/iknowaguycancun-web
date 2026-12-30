"""How much is Tulum, really? · tarifas nuevas el 1 ene. SIN AUDIO (Franco pone la música). Uso: python3 reel.py <carpeta con 63xx.mp4/.jpg de Drive> <salida.mp4>
Reusa text() y seal() de tools/cancunreport/reel.py (sello fijo)."""
import sys, os, subprocess
import cv2, numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); SRC, OUT = sys.argv[1], sys.argv[2]; TMP = SRC + '/w'; os.makedirs(TMP, exist_ok=True)
sys.argv = ['x', TMP, OUT]
ns = {'__file__': HERE + '/../cancunreport/reel.py'}; exec(open(ns['__file__']).read().split('SHOTS = [')[0], ns)
_t, seal, W, H = ns['text'], ns['seal'], 720, 1280
def text(lines, *a, **k):  # achica cada línea hasta que quepa
    fit = lambda t, s: s if ns['F'](ns['AN'], s).getlength(t) < W-66 else fit(t, s-2)
    return _t([(t, fit(t, s), h) for t, s, h in lines], *a, **k)
S = [ # archivo, inicio, duración, desenfoques, texto
 ('6335.mp4', 0.6, 3.0, [], text([('TULUM RUINS SOON?', 98, 0), ('NEW TICKET PRICES', 88, 1), ('START JAN 1.', 98, 1)], 150, ['How much is Tulum, really? · Dec 30'])),
 ('6363.jpg', 0, 3.0, [], text([('RIGHT NOW: 265 PESOS', 80, 0), ('ABOUT $13 USD.', 100, 1)], 110)),
 ('6340.mp4', 0.8, 3.0, [], text([("TULUM'S NEW PRICE?", 88, 0), ('NOT POSTED YET.', 98, 1)], 170, ["No public price found as of Dec 30."])),
 ('6349.jpg', 0, 3.1, [], text([('THE ONE EXAMPLE', 92, 0), ('SO FAR: +25 CENTS.', 84, 1)], 160, ['Puebla goes from 210 to 215 pesos.', 'Tulum could be different.'])),
 ('6333.mp4', 15.6, 3.0, [], text([("DON'T RUSH.", 104, 0), ('BRING EXTRA PESOS.', 86, 1)], 170, ['Cash, a bit more than 265 each.'])),
 ('6330.mp4', 2.4, 3.0, [], text([('SKIP THE CART.', 100, 0), ("IT'S AN 8-MIN WALK.", 84, 1)], 160, ['20 pesos, optional.', 'Worth it with small kids or a bad knee.'])),
 ('6340.mp4', 25.2, 3.0, [], text([('GO AT 8 AM.', 112, 0), ('LAST ENTRY: 3:30.', 90, 1)], 160, ['Jan 1? Check that it opens before you drive.'])),
 ('6352.jpg', 0, 2.6, [], text([('SEND THIS TO', 92, 0), ("WHOEVER'S", 92, 0), ('PLANNING TULUM.', 92, 1)], 150)),
]
VIEW = {'6363': (.625, .5, 1.0), '6349': (.46, .5, 1.0), '6352': (.44, .5, 1.0)}  # centro x, centro y, zoom
def photo(f, dur):
    k = os.path.basename(f)[:4]; im = cv2.imread(f); cx, cy, z0 = VIEW[k]
    hh, ww = im.shape[:2]; o = f'{TMP}/{k}.mp4'; n = round((dur+.3)*30)
    if k == '6363': cv2.ellipse(im, (1602, 1722), (215, 76), -3, 0, 360, (30,38,215), 13, cv2.LINE_AA)  # rojo de marca sobre $265
    big = cv2.resize(im, None, fx=H/hh*1.25, fy=H/hh*1.25, interpolation=cv2.INTER_AREA); bh, bw = big.shape[:2]
    p = subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','bgr24','-s',f'{W}x{H}','-r','30','-i','-','-c:v','libx264','-crf','12','-pix_fmt','yuv420p',o], stdin=subprocess.PIPE)
    for i in range(n):
        s = H/bh*z0*(1+.05*i/n); vw, vh = W/s, H/s; x = min(max(cx*bw-vw/2, 0), bw-vw); y = min(max(cy*bh-vh/2, 0), bh-vh)
        p.stdin.write(cv2.warpAffine(big, np.float32([[s,0,-x*s],[0,s,-y*s]]), (W, H), flags=cv2.INTER_LINEAR).tobytes())
    p.stdin.close(); p.wait(); return o
# Caras: cajas (t, x1, y1, x2, y2) seguidas a mano, en segundos del clip original
FACES = {
 '6335': [
  [(.6,-5,775,50,825),(1.1,0,782,52,835),(1.6,35,778,92,825),(2.1,58,772,115,820),(2.6,62,766,118,815),(3.1,60,760,112,810),(3.8,45,768,100,812)],
  [(.6,108,760,142,790),(1.1,118,750,155,785),(1.6,115,746,152,780),(2.1,112,746,150,780),(2.6,124,744,160,780),(3.1,134,741,170,778),(3.8,140,744,174,780)],
  [(.6,242,722,276,754),(1.6,250,724,282,758),(2.6,253,724,286,758),(3.8,256,724,290,758)],
  [(1.7,140,808,185,862),(2.1,145,808,186,862),(2.6,165,804,212,858),(3.1,232,806,268,856)],
  [(.6,205,722,234,756),(1.6,198,716,230,750),(2.6,200,712,234,745),(3.8,205,716,234,748)],
  [(1.4,355,745,392,780),(3.8,358,745,394,780)],
  [(1.7,-5,860,40,905),(2.1,8,860,50,905),(2.6,48,858,98,905),(3.0,90,850,140,900)],
  [(1.7,10,955,60,1020),(2.0,40,950,95,1020),(2.6,125,945,170,1005)],
  [(2.4,376,704,416,744),(3.8,378,704,420,744)],
  [(3.2,-10,885,40,935),(3.8,0,885,50,935)]],
 '6330': [[(2.4,335,672,575,772),(2.9,345,682,600,782),(3.4,340,677,620,787),(3.9,315,647,570,757),(4.4,298,621,542,721),(4.9,276,596,502,692),(5.4,243,592,452,683)]],
}
def blur_faces(f, k, ss, dur):
    cap = cv2.VideoCapture(f); fps = cap.get(5); o = f'{TMP}/{k}b.mp4'; t = 0; n = 0
    p = subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','bgr24','-s',f'{W}x{H}','-r',str(fps),'-i','-','-c:v','libx264','-crf','12','-pix_fmt','yuv420p',o], stdin=subprocess.PIPE)
    while True:
        ok, im = cap.read(); t = n/fps; n += 1
        if not ok or t > ss+dur+.3: break
        if t < ss: continue
        m = np.zeros((H, W), np.float32)
        for tr in FACES[k]:
            if not tr[0][0]-.02 <= t <= tr[-1][0]+.4: continue
            b = [np.interp(t, [q[0] for q in tr], [q[j] for q in tr]) for j in (1,2,3,4)]
            if k == '6330': cv2.rectangle(m, (int(b[0]),int(b[1])), (int(b[2]),int(b[3])), 1, -1)
            else: cv2.ellipse(m, (int((b[0]+b[2])/2),int((b[1]+b[3])/2)), (int((b[2]-b[0])/2),int((b[3]-b[1])/2)), 0, 0, 360, 1, -1)
        m = cv2.GaussianBlur(m, (0,0), 3)[...,None]
        p.stdin.write((im*(1-m) + cv2.GaussianBlur(im, (0,0), 7)*m).astype(np.uint8).tobytes())
    p.stdin.close(); p.wait(); return o
run = lambda a: subprocess.run(['ffmpeg','-v','error','-y']+a, check=True)
ENC = ['-an','-c:v','libx264','-crf','14','-pix_fmt','yuv420p','-r','30']; parts = []
for i, (f, ss, dur, bl, im) in enumerate(S):
    im.save(f'{TMP}/t{i}.png'); o = f'{TMP}/p{i}.mp4'
    f = photo(SRC+'/'+f, dur) if f.endswith('.jpg') else SRC+'/'+f
    if S[i][0][:4] in FACES: f = blur_faces(f, S[i][0][:4], ss, dur); ss = 0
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
