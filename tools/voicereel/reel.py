"""Reel con voz en off (Kokoro, Apache 2.0), cortes al ritmo de la voz y subtítulos palabra por palabra.
Uso: python3 reel.py <carpeta con clips> <carpeta tts con kokoro-v1.0.onnx y voices-v1.0.bin> <voz> <salida.mp4> [musica.mp3]
La voz es de IA: activar la etiqueta de IA de Instagram al subirlo."""
import sys, os, re, subprocess
import cv2, numpy as np, soundfile as sf
from PIL import Image, ImageDraw, ImageFont, ImageFilter
HERE = os.path.dirname(os.path.abspath(__file__)); SRC, TTS, VOICE, OUT = sys.argv[1:5]; MUSIC = sys.argv[5] if len(sys.argv) > 5 else None
TMP = SRC+'/v'; os.makedirs(TMP, exist_ok=True); W, H, FPS, SR = 720, 1280, 30, 24000
t = open(HERE+'/../tulumfee/reel.py').read(); ns = {}; exec(t[t.index('FACES = {'):t.index('def blur_faces')], ns); FACES = ns['FACES']
c = open(HERE+'/../cancunreport/reel.py').read(); ns2 = {'__file__': HERE+'/../cancunreport/reel.py'}
sys.argv = ['x', TMP, OUT]; exec(c.split('SHOTS = [')[0], ns2); AN = ns2['AN']; CREAM, BLACK, YEL = ns2['CREAM'], ns2['BLACK'], ns2['YEL']
# frase hablada, subtítulos (texto en pantalla | cuántas palabras habladas cubre), toma, (cx, cy, zoom inicio, zoom fin), pausa después
R = [
 ("Going to the Tulum ruins?", [('TULUM RUINS?',5)], ('6335',.6), (.5,.62,1.0,1.06), .05),
 ("New ticket prices start January first.", [('NEW TICKET',2),('PRICES START',2),('JANUARY 1.',2)], ('6335',2.2,.6), (.45,.66,1.22,1.32), .18),
 ("Right now, it's two hundred sixty-five pesos.", [('RIGHT NOW,',2),('265 PESOS.',5)], ('6363.jpg',0), (.625,.5,1.0,1.18), .05),
 ("About thirteen dollars.", [('ABOUT $13.',3)], ('6363.jpg',0), (.80,.60,1.75,1.95), .18),
 ("Tulum's new price?", [("TULUM'S",1),('NEW PRICE?',2)], ('6340',.8), (.5,.5,1.0,1.1), .08),
 ("Not posted yet.", [('NOT POSTED',2),('YET.',1)], ('6359',.3), (.5,.5,1.0,1.08), .2),
 ("The one example so far, in Puebla.", [('THE ONE EXAMPLE',3),('SO FAR:',2),('PUEBLA.',2)], ('6349.jpg',0), (.46,.5,1.0,1.12), .05),
 ("Up twenty-five cents.", [('UP 25 CENTS.',3)], ('6342.jpg',0), (.48,.5,1.1,1.22), .2),
 ("So don't rush.", [('SO',1),("DON'T RUSH.",2)], ('6333',7.2), (.5,.5,1.0,1.08), .08),
 ("Just bring a few extra pesos.", [('JUST BRING',2),('A FEW EXTRA',3),('PESOS.',1)], ('6333',15.6), (.5,.55,1.05,1.2), .18),
 ("Skip the cart.", [('SKIP',1),('THE CART.',2)], ('6330',2.4), (.6,.58,1.0,1.12), .08),
 ("It's an eight-minute walk.", [("IT'S AN",2),('8-MINUTE WALK.',2)], ('6359',30.4), (.5,.5,1.0,1.12), .2),
 ("Go at eight in the morning.", [('GO AT',2),('8 AM.',4)], ('6340',12.6), (.5,.5,1.0,1.08), .08),
 ("Last entry is three thirty.", [('LAST ENTRY',2),('IS 3:30 PM.',3)], ('6340',25.4), (.55,.5,1.0,1.12), .22),
 ("Send this to whoever's planning Tulum.", [('SEND THIS TO',3),("WHOEVER'S",1),('PLANNING TULUM.',2)], ('6352.jpg',0), (.44,.5,1.0,1.12), .15),
 ("You know a guy.", [], None, None, .1),
 ("Tap WhatsApp on my profile.", [], None, None, .7)]
FIX = [('tʃəlˈʌm','tuːlˈuːm'), ('pjˈuːblə','pwˈɛblə')]
def voice():
    from kokoro_onnx import Kokoro
    k = Kokoro(TTS+'/kokoro-v1.0.onnx', TTS+'/voices-v1.0.bin'); out = []
    for s, *_ in R:
        p = k.tokenizer.phonemize(s, 'en-us')
        for a, b in FIX: p = p.replace(a, b)
        x, sr = k.create(p, voice=VOICE, speed=1.15, is_phonemes=True); assert sr == SR
        on = np.where(np.abs(x) > .012)[0]; x = x[max(0, on[0]-600):on[-1]+1800]; out.append((x, p))
    return out
v = voice(); full = []; seg = []; pos = 0
for (x, p), r in zip(v, R):
    pad = np.zeros(int(r[4]*SR)); seg.append((pos/SR, (pos+len(x)+len(pad))/SR, len(x)/SR)); full += [x, pad]; pos += len(x)+len(pad)
sf.write(TMP+'/voz.wav', np.concatenate(full), SR); total = pos/SR
def cap(txt, sc):  # subtítulo: una idea, dato clave en amarillo
    key = bool(re.search(r'\d|TULUM RUINS|DON.T|NOT POSTED|SKIP|NEW PRICE', txt)); sz = 150
    while ImageFont.truetype(AN, sz).getlength(txt) > W-120: sz -= 2
    f = ImageFont.truetype(AN, max(20, int(sz*sc))); im = Image.new('RGBA', (W, H)); d = ImageDraw.Draw(im); b = d.textbbox((0,0), txt, font=f); w, h = b[2]-b[0], b[3]-b[1]; x, y = (W-w)//2, 330-h//2
    if key: d.rectangle((x-20, y-18, x+w+20, y+h+20), fill=YEL)
    d.text((x-b[0], y-b[1]), txt, font=f, fill=BLACK if key else CREAM)
    sh = Image.new('RGBA', (W, H)); sh.putalpha(im.getchannel('A').filter(ImageFilter.GaussianBlur(10)))
    a = np.asarray(Image.alpha_composite(sh, im)).astype(np.float32); return a[...,2::-1], a[...,3:]/255
cache = {}
def C(txt, sc):
    if (txt, sc) not in cache: cache[txt, sc] = cap(txt, sc)
    return cache[txt, sc]
seal = cv2.cvtColor(np.asarray(ns2['seal']().convert('RGB')), cv2.COLOR_RGB2BGR)
vid = subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','bgr24','-s',f'{W}x{H}','-r',str(FPS),'-i','-','-an','-c:v','libx264','-crf','18','-pix_fmt','yuv420p',TMP+'/v.mp4'], stdin=subprocess.PIPE)
caps, cur, frames = {}, None, round(total*FPS)
def frame(k, tt):
    cp, last, im = caps.setdefault(k, [cv2.VideoCapture(f'{SRC}/{k}.mp4'), -1, None]); n = round(tt*cp.get(5))
    if n < last: cp.set(1, 0); last = -1
    while last < n:
        ok, i2 = cp.read(); last += 1
        if ok: im = i2
    caps[k] = [cp, last, im]; im = cv2.resize(im, (W, H)) if im.shape[:2] != (H, W) else im
    if k in FACES:
        m = np.zeros((H, W), np.float32)
        for tr in FACES[k]:
            if not tr[0][0]-.02 <= tt <= tr[-1][0]+.4: continue
            b = [int(np.interp(tt, [q[0] for q in tr], [q[j] for q in tr])) for j in (1,2,3,4)]
            cv2.rectangle(m, (b[0],b[1]), (b[2],b[3]), 1, -1) if k == '6330' else cv2.ellipse(m, ((b[0]+b[2])//2,(b[1]+b[3])//2), ((b[2]-b[0])//2,(b[3]-b[1])//2), 0, 0, 360, 1, -1)
        m = cv2.GaussianBlur(m, (0,0), 3)[...,None]; im = (im*(1-m)+cv2.GaussianBlur(im, (0,0), 7)*m).astype(np.uint8)
    return im
photos = {}
def photo(f):
    if f not in photos:
        im = cv2.imread(f'{SRC}/{f}')
        if '6363' in f: cv2.ellipse(im, (1602,1722), (215,76), -3, 0, 360, (30,38,215), 13, cv2.LINE_AA)
        photos[f] = im
    return photos[f]
for n in range(frames):
    T = n/FPS; i = next((j for j, s in enumerate(seg) if T < s[1]), len(seg)-1); s0, s1, talk = seg[i]; txt, subs, shot, cam, _ = R[i]; u = (T-s0)/(s1-s0)
    if not shot: vid.stdin.write(seal.tobytes()); continue
    im = photo(shot[0]) if shot[0].endswith('.jpg') else frame(shot[0], shot[1]+(T-s0)*(shot[2] if len(shot) > 2 else 1))
    hh, ww = im.shape[:2]; cx, cy, z0, z1 = cam; z = z0+(z1-z0)*u + .07*max(0, 1-(T-s0)/.17)**2  # golpe de zoom en cada corte
    s = max(H/hh, W/ww)*z; vw, vh = W/s, H/s; x = min(max(cx*ww-vw/2, 0), ww-vw); y = min(max(cy*hh-vh/2, 0), hh-vh)
    if s < .8: im = cv2.GaussianBlur(im, (0,0), .35/s)
    o = cv2.warpAffine(im, np.float32([[s,0,-x*s],[0,s,-y*s]]), (W, H), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE).astype(np.float32)
    o[:620] *= np.interp(np.arange(620), [0,380,620], [.62,.68,1])[:,None,None]
    tot = sum(q for _, q in subs); acc = 0
    for st, q in subs:
        a = acc/tot*talk; acc += q
        if T-s0 >= a: active = (st, T-s0-a)
    rgb, al = C(active[0], [1.14,1.07,1.02][int(active[1]*FPS)] if active[1]*FPS < 3 else 1.0)
    vid.stdin.write((o*(1-al)+rgb*al).clip(0,255).astype(np.uint8).tobytes())
vid.stdin.close(); vid.wait()
sea = HERE+'/../../media/raw/IMG_6171.mp4'  # ambiente real, muy bajo
inp = ['-i',TMP+'/voz.wav','-stream_loop','-1','-i',sea]; fc = '[0:a]highpass=f=75,acompressor=threshold=-20dB:ratio=3:attack=8:release=120,equalizer=f=3500:t=q:w=1:g=2,aresample=48000,aformat=channel_layouts=stereo,loudnorm=I=-14:TP=-1.5:LRA=7,aresample=48000[v];[1:a]highpass=f=120,volume=-6dB,aresample=48000,aformat=channel_layouts=stereo[a];'
if MUSIC: inp += ['-stream_loop','-1','-i',MUSIC]; fc += '[v]asplit[v][k];[2:a]aresample=48000,aformat=channel_layouts=stereo,loudnorm=I=-22,aresample=48000[m0];[m0][k]sidechaincompress=threshold=.03:ratio=6:attack=15:release=250[m];[v][a][m]amix=inputs=3:duration=first:normalize=0'
else: fc += '[v][a]amix=inputs=2:duration=first:normalize=0'
fc += f',alimiter=limit=0.84:level=false,afade=out:st={total-.5}:d=0.5[o]'
subprocess.run(['ffmpeg','-v','error','-y','-i',TMP+'/v.mp4']+inp+['-filter_complex',re.sub(r'\[(\d):a\]', lambda m: f'[{int(m[1])+1}:a]', fc),'-map','0:v','-map','[o]','-c:v','copy','-c:a','aac','-b:a','192k','-t',str(total),'-movflags','+faststart',OUT], check=True)
print('duración', round(total,2), 'cortes', len(R), [round(s[0],2) for s in seg])
