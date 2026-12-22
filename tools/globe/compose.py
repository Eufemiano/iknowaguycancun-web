# python3 compose.py out.mp4 [still frame numbers...]
import sys, subprocess, numpy as np, os, glob
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageEnhance
W, H, FPS = 1080, 1920, 30
D = os.path.dirname(os.path.abspath(__file__)); RAW = '/home/claude/iknowaguycancun-web/media/raw/'
CREAM, INK, RED, YEL = (243, 235, 221), (17, 17, 17), (215, 38, 30), (245, 196, 0)
AN = '/usr/share/fonts/truetype/google-fonts/ofl/anton/Anton-Regular.ttf'; IB = '/usr/share/fonts/opentype/inter/Inter-Bold.otf'
A, B, CC, E = 168, 114, 90, 76; TOT = A + B + CC + E
rng = np.random.default_rng(1)
def clip(path, ss, n):
    p = subprocess.run(['ffmpeg', '-v', 'error', '-ss', str(ss), '-i', path, '-frames:v', str(n), '-vf', f'fps=30,scale={W}:{H}:force_original_aspect_ratio=increase:flags=lanczos,crop={W}:{H},unsharp=5:5:0.5', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'], capture_output=True).stdout
    return np.frombuffer(p, np.uint8).reshape(-1, H, W, 3)
stills = [int(x) for x in sys.argv[2:]]
palms = clip(RAW + 'IMG_6171.mp4', 1.0, B); drive = clip(RAW + 'IMG_6175.mp4', 27.0, CC)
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
def frame(n):
    if n < A:
        t = n / FPS; im = d3(n)
        if n >= A - 6: # match dissolve into the real palms
            k = (n - (A - 6)) / 7; im = Image.blend(zoom(im, 1 + .10 * k), zoom(Image.fromarray(palms[0]), 1.62, .42, .02), k)
        g = np.exp(-((n - 113.3) / (3.2 if n < 113.3 else 5.5)) ** 2)  # light bloom while crossing the glass
        if g > .01:
            a = np.asarray(im, np.float32); bl = np.asarray(im.resize((108, 192)).filter(ImageFilter.GaussianBlur(9)).resize((W, H), Image.BICUBIC), np.float32)
            im = Image.fromarray(np.clip(a * (1 - .9 * g) + (bl * .5 + np.array([255, 246, 226]) * .62) * .98 * g + a * .1 * g, 0, 255).astype(np.uint8))
        if t < 2.75: im = topdark(im, .35 * (1 - ez((t - 2.5) / .25)) if t > 2.5 else .35)
        if t < 2.75: im = layer(im, lines(['STILL SNOWING', 'AT HOME?'], 150, 176), 1 - ez((t - 2.5) / .22) if t > 2.5 else 1, 1 + .012 * t, (540, 330))
        im = pop(im, lines(['COME IN.'], 170, 200), t, 2.85, 3.5, (540, 270))
    elif n < A + B:
        i = n - A; t = i / FPS; k = ez(t / 2.3) ; im = zoom(Image.fromarray(palms[min(i, len(palms) - 1)]), 1.62 - .62 * k, .42 + .08 * k, .02)
        im = topdark(im, .30, 900); im = pop(im, lines(["THIS PART'S", 'REAL.'], 170, 196), t, .35, 3.6, (540, 390)); im = pop(im, tag('Cancún. Shot on my phone.', 650), t, .95, 3.6, (540, 690))
    elif n < A + B + CC:
        i = n - A - B; t = i / FPS; im = zoom(Image.fromarray(drive[min(i, len(drive) - 1)]), 1.10 - .06 * t / 3, .5, .3); im = topdark(im, .30, 900)
        im = pop(im, lines(['YOU LAND.'], 170, 200), t, .10, 2.75, (540, 270)); im = pop(im, lines(["I'M THERE."], 400, 200), t, .75, 2.75, (540, 500)); im = pop(im, tag('Airport rides from $49', 665), t, 1.25, 2.75, (540, 705))
    else:
        i = n - A - B - CC; t = i / FPS; im = topdark(d3(max(0, E - 1 - i)), .55)
        im = pop(im, lines(['WANT IN?'], 130, 170), t, .08, 9, (540, 230)); im = pop(im, tag('COMMENT RIDE', 368, 96, RED, CREAM, AN, 44, 26), t, .35, 9, (540, 440)); im = pop(im, tag('or WhatsApp +52 993 436 9007', 540, 36), t, .65, 9, (540, 575))
    a = np.asarray(im, np.float32) + rng.normal(0, 2.0, (H, W, 1)); return np.clip(a, 0, 255).astype(np.uint8)
if stills:
    o = Image.new('RGB', (360 * len(stills), 640))
    for k, n in enumerate(stills): o.paste(Image.fromarray(frame(n)).resize((360, 640)), (360 * k, 0))
    o.save(sys.argv[1]); sys.exit()
p = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', '30', '-i', '-', '-i', f'{D}/a.wav', '-af', 'loudnorm=I=-14:TP=-1.5:LRA=11', '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '17', '-pix_fmt', 'yuv420p', '-c:a', 'aac', '-b:a', '192k', '-ar', '48000', '-movflags', '+faststart', '-shortest', sys.argv[1]], stdin=subprocess.PIPE)
for n in range(TOT): p.stdin.write(frame(n).tobytes())
p.stdin.close(); print('rc', p.wait(), TOT / FPS)
