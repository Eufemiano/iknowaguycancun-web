# python3 compose.py out.mp4 [still frame numbers...]
import sys, subprocess, numpy as np, os, glob
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageEnhance
W, H, FPS = 1080, 1920, 30
D = os.path.dirname(os.path.abspath(__file__)); RAW = '/home/claude/iknowaguycancun-web/media/raw/'
CREAM, INK, RED, YEL = (243, 235, 221), (17, 17, 17), (215, 38, 30), (245, 196, 0)
AN = '/usr/share/fonts/truetype/google-fonts/ofl/anton/Anton-Regular.ttf'; IB = '/usr/share/fonts/opentype/inter/Inter-Bold.otf'
W0, W1, E = 126, 435, 100; TOT = W1 + E; FLK = 6
rng = np.random.default_rng(1)
def clip(path, ss, n):
    p = subprocess.run(['ffmpeg', '-v', 'error', '-ss', str(ss), '-i', path, '-frames:v', str(n), '-vf', f'fps=30,scale={W}:{H}:force_original_aspect_ratio=increase:flags=lanczos,crop={W}:{H},unsharp=5:5:0.5', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'], capture_output=True).stdout
    return np.frombuffer(p, np.uint8).reshape(-1, H, W, 3)
stills = [int(x) for x in sys.argv[2:]]
def d3(i):
    p = f'{D}/fr/{i:04d}.jpg'
    if not os.path.exists(p): c = sorted(glob.glob(f'{D}/fr/????.jpg')); p = min(c, key=lambda q: abs(int(os.path.basename(q)[:4]) - i))
    im = Image.open(p).convert('RGB').resize((W, H), Image.LANCZOS).filter(ImageFilter.UnsharpMask(2.2, 70, 2))
    return ImageEnhance.Color(im).enhance(1.12 + .10 * min(1, max(0, (i - 100) / 20)))
ez = lambda v: 1 - (1 - min(1, max(0, v))) ** 3
def back(v): v = min(1, max(0, v)); return 1 + 2.70158 * (v - 1) ** 3 + 1.70158 * (v - 1) ** 2
def zoom(im, z, cx=.5, cy=.5):
    w, h = W / z, H / z; x = (W - w) * cx; y = (H - h) * cy; return im.resize((W, H), Image.BICUBIC, box=(x, y, x + w, y + h))
def layer(im, draw, alpha=1, scale=1, pivot=(540, 400), dy=0, shadow=True):
    if alpha <= 0: return im
    L = Image.new('RGBA', (W, H), (0, 0, 0, 0)); draw(ImageDraw.Draw(L))
    if scale != 1 or dy: L = L.transform((W, H), Image.AFFINE, (1 / scale, 0, pivot[0] - pivot[0] / scale, 0, 1 / scale, pivot[1] - (pivot[1] + dy) / scale), Image.BICUBIC)
    a = np.asarray(L.getchannel('A'), np.float32) / 255 * alpha; base = np.asarray(im, np.float32)
    if shadow:
        sh = np.asarray(L.getchannel('A').resize((270, 480)).filter(ImageFilter.GaussianBlur(7)).resize((W, H)), np.float32) / 255 * .60 * alpha; base = base * (1 - sh[..., None])
    return Image.fromarray(np.clip(base * (1 - a[..., None]) + np.asarray(L.convert('RGB'), np.float32) * a[..., None], 0, 255).astype(np.uint8))
def lines(txts, y, size, fill=CREAM, lh=1.12):
    f = ImageFont.truetype(AN, size)
    while max(f.getlength(t) for t in txts) > 930: size -= 4; f = ImageFont.truetype(AN, size)
    def fn(d):
        for k, t in enumerate(txts): d.text((540, y + k * size * lh), t, font=f, fill=fill + (255,), anchor='mt')
    return fn
def tag(txt, y, size=46, bg=YEL, fg=INK, font=IB, px=26, py=17):
    f = ImageFont.truetype(font, size)
    def fn(d): w = d.textlength(txt, font=f); d.rectangle([540 - w / 2 - px, y, 540 + w / 2 + px, y + size + 2 * py], fill=bg + (255,)); d.text((540, y + py + size / 2), txt, font=f, fill=fg + (255,), anchor='mm')
    return fn
def pop(im, fn, t, t0, t1, piv):  # spring in, fade out
    if t < t0 or t > t1 + .2: return im
    k = (t - t0) / .32; return layer(im, fn, min(1, (t - t0) / .10) * (1 - ez((t - t1) / .2) if t > t1 else 1), .72 + .28 * back(k), piv)
def topdark(im, a=.45, h=760):
    g = np.clip(1 - np.arange(H) / h, 0, 1)[:, None, None] * a; return Image.fromarray((np.asarray(im, np.float32) * (1 - g)).astype(np.uint8))
def wk(n):
    p = f'{D}/wi/{n:04d}.png'
    if not os.path.exists(p): cand = sorted(glob.glob(f'{D}/wk/????.jpg') + glob.glob(f'{D}/w3/????.jpg')); p = min(cand, key=lambda q: abs(int(os.path.basename(q)[:4]) - n))
    im = Image.open(p).convert('RGB').resize((W, H), Image.LANCZOS).filter(ImageFilter.UnsharpMask(2.4, 80, 2)); return ImageEnhance.Color(im).enhance(1.22)
R0 = np.random.default_rng(3); ND = 520; RX = R0.uniform(-300, W + 300, ND); RY = R0.uniform(0, H + 400, ND); RD = R0.uniform(.35, 1, ND) ** 1.5
def rain(im, tau, amt, wind):
    if amt <= .01: return im
    SS = Image.new('L', (W, H), 0); d = ImageDraw.Draw(SS); sx = .42 * wind
    for i in range(int(ND * amt)):
        v = 3300 * RD[i] + 900; y = (RY[i] + v * tau) % (H + 400) - 200; x = (RX[i] + v * sx * tau) % (W + 600) - 300; ln = 40 + 95 * RD[i]
        d.line([x, y, x - ln * sx, y - ln], fill=int(70 + 120 * RD[i]), width=1 + int(RD[i] * 2.6))
    a = np.asarray(SS.filter(ImageFilter.GaussianBlur(.9)), np.float32)[..., None] / 255 * .62; base = np.asarray(im, np.float32)
    # splashes on the water
    out = base * (1 - a) + np.array([222, 234, 244]) * a; im = Image.fromarray(out.astype(np.uint8)); d = ImageDraw.Draw(im, 'RGBA'); q = np.random.default_rng(int(tau * 15))
    for _ in range(int(60 * amt)): x = q.uniform(0, W); y = q.uniform(1430, H); r = 5 + (y - 1400) / 45; d.ellipse([x - r, y - r * .33, x + r, y + r * .33], outline=(230, 242, 248, 95), width=2)
    return im
def bolt(im, k, seed, x0):
    q = np.random.default_rng(seed); g = Image.new('L', (W, H), 0); d = ImageDraw.Draw(g)
    def br(x, y, ye, w, dep):
        while y < ye:
            x2 = x + q.uniform(-62, 62); y2 = y + q.uniform(28, 74); d.line([x, y, x2, y2], fill=255, width=w); 
            if dep and q.random() < .22: br(x2, y2, y2 + q.uniform(110, 260), max(2, w - 4), 0)
            x, y = x2, y2
    br(x0, 0, 1130, 9, 1); gl = np.asarray(g.resize((270, 480)).filter(ImageFilter.GaussianBlur(9)).resize((W, H)), np.float32)[..., None] / 255; a = np.asarray(g.filter(ImageFilter.GaussianBlur(1)), np.float32)[..., None] / 255
    b = np.asarray(im, np.float32); b = b * (1 + .75 * k) + 34 * k; b = b + gl * np.array([150, 175, 255]) * 2.2 * k; b = b * (1 - a * k) + 255 * a * k; return Image.fromarray(np.clip(b, 0, 255).astype(np.uint8))
def day(im, t, t0, t1, chip, head, sub, col):
    im = pop(im, tag(chip, 118, 84, col, INK if col == YEL else CREAM, AN, 34, 20), t, t0, t1, (540, 180))
    im = pop(im, lines([head], 290, 178), t, t0 + .14, t1, (540, 380)); return pop(im, tag(sub, 515, 50, CREAM, INK), t, t0 + .42, t1, (540, 558))
def frame(n):
    t = n / FPS; tau = (n - W0) / FPS
    if n < W1:
        im = d3(n) if n < W0 else wk(n)
        g = np.exp(-((n - 113.3) / (3.2 if n < 113.3 else 5.5)) ** 2)
        if g > .01:
            a = np.asarray(im, np.float32); bl = np.asarray(im.resize((108, 192)).filter(ImageFilter.GaussianBlur(9)).resize((W, H), Image.BICUBIC), np.float32)
            im = Image.fromarray(np.clip(a * (1 - .9 * g) + (bl * .5 + np.array([255, 246, 226]) * .62) * .98 * g + a * .1 * g, 0, 255).astype(np.uint8))
        sm = lambda a, b, x: (lambda u: u * u * (3 - 2 * u))(min(1, max(0, (x - a) / (b - a))))
        im = rain(im, tau, sm(2.2, 2.6, tau) * (1 - sm(5.0, 5.4, tau)), 1.0); im = rain(im, tau, .22 * sm(5.7, 6.1, tau) * (1 - sm(7.7, 8.1, tau)), .55)
        for f0, sd, x0 in ((2.75, 4, 800), (4.22, 9, 250)):
            k = tau - f0
            if 0 <= k < .34: im = bolt(im, [1, .9, .25, .1, .8, .7, .5, .35, .2, .12, .06][min(10, int(k * 30 + .001))], sd, x0)
        if t < 2.75: im = topdark(im, .40 * (1 - min(1, max(0, (t - 2.5) / .25)))); 
        if t < 2.75:
            al = 1 - ez((t - 2.5) / .22) if t > 2.5 else 1; im = layer(im, lines(['CHRISTMAS', 'IN CANCÚN?'], 118, 176), al, 1 + .012 * t, (540, 300)); im = layer(im, tag('The forecast just changed.', 548, 50, RED, CREAM), al)
        if tau > -.3: im = topdark(im, .34, 820)
        im = day(im, tau, -.18, 1.80, 'WED 23', 'BEACH DAY.', '86°F. Go now.', YEL)
        im = day(im, tau, 2.36, 5.05, 'THU 24', 'STORMS + WIND.', 'No swimming.', RED)
        im = day(im, tau, 5.58, 7.98, 'FRI 25', 'COOL + WINDY.', '75°F. Taco day.', YEL)
        im = day(im, tau, 8.36, 10.12, 'SAT 26', 'CLEARING UP.', 'Check the beach flag.', YEL)
        if -.1 < tau < 10.2: im = layer(im, tag('Forecast as of Dec 22. It can change.', 1462, 30, INK, CREAM, IB, 18, 11), min(1, (tau + .1) / .3, (10.2 - tau) / .2) * .92)
        if n > W1 - 7: k = (n - (W1 - 7)) / 7; im = Image.blend(im, Image.new('RGB', (W, H), (238, 244, 255)), .9 * k * k)
    else:
        i = n - W1; t = i / FPS; im = topdark(d3(max(0, E - 1 - i)), .5)
        if i < 9: im = Image.blend(im, Image.new('RGB', (W, H), (238, 244, 255)), .9 * (1 - i / 9) ** 2)
        im = pop(im, lines(['SEND THIS TO', 'YOUR GROUP.'], 92, 138), t, .12, 9, (540, 240)); im = pop(im, tag('COMMENT PASS', 420, 84, RED, CREAM, AN, 40, 22), t, .8, 9, (540, 484)); im = pop(im, tag('Your driver, all week.', 566, 38), t, 1.25, 9, (540, 602))
    a = np.asarray(im, np.float32) + rng.normal(0, 2.0, (H, W, 1)); return np.clip(a, 0, 255).astype(np.uint8)
if stills:
    o = Image.new('RGB', (360 * len(stills), 640))
    for k, n in enumerate(stills): o.paste(Image.fromarray(frame(n)).resize((360, 640)), (360 * k, 0))
    o.save(sys.argv[1]); sys.exit()
p = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', '30', '-i', '-', '-i', f'{D}/a2.wav', '-af', 'loudnorm=I=-14:TP=-1.5:LRA=11', '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '21', '-maxrate', '14M', '-bufsize', '20M', '-pix_fmt', 'yuv420p', '-c:a', 'aac', '-b:a', '192k', '-ar', '48000', '-movflags', '+faststart', '-shortest', sys.argv[1]], stdin=subprocess.PIPE)
for n in range(TOT): p.stdin.write(frame(n).tobytes())
p.stdin.close(); print('rc', p.wait(), TOT / FPS)
