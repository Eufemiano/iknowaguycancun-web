# usage: python3 hook_audio.py "LINE1|LINE2|LINE3" "subtitle" hook.png beat.wav DUR HOOKLEN MAPEND CUTS(comma) BPM
import sys, wave, numpy as np
from PIL import Image, ImageDraw, ImageFont
lines, subt, png, wav = sys.argv[1].split('|'), sys.argv[2], sys.argv[3], sys.argv[4]
DUR, HOOK, MAPEND = float(sys.argv[5]), float(sys.argv[6]), float(sys.argv[7])
CUTS = [float(x) for x in sys.argv[8].split(',')]; bpm = float(sys.argv[9])
W, H = 1080, 1920
CREAM = (243, 235, 221, 255); INK = (17, 17, 17, 255); YEL = (245, 196, 0, 255)
ov = Image.new("RGBA", (W, H), (0, 0, 0, 0))
g = Image.new("L", (1, H))
for y in range(H):
    t = y / H; g.putpixel((0, y), int(255 * (0.66 if t < 0.36 else max(0, 0.66 - (t - 0.36) / 0.16 * 0.66))))
ov.paste(Image.new("RGBA", (W, H), (8, 8, 8, 255)), (0, 0), g.resize((W, H)))
d = ImageDraw.Draw(ov); size = 190; f = ImageFont.truetype("/usr/share/fonts/truetype/google-fonts/ofl/anton/Anton-Regular.ttf", size)
while max(d.textlength(l, font=f) for l in lines) > W - 180: size -= 6; f = ImageFont.truetype(f.path, size)
y = 150
for l in lines: d.text((90, y), l, font=f, fill=CREAM); y += int(size * 1.08)
fs = ImageFont.truetype("/usr/share/fonts/opentype/inter/Inter-Bold.otf", 46); tw = d.textlength(subt, font=fs)
d.rectangle([90, y + 30, 90 + tw + 40, y + 106], fill=YEL); d.text((110, y + 42), subt, font=fs, fill=INK)
ov.save(png)

SR = 48000; N = int(SR * DUR); out = np.zeros(N); beat = 60 / bpm; np.random.seed(11)
tt = lambda s: np.arange(int(s * SR)) / SR
def add(sig, t0, gain=1.0):
    i = int(t0 * SR); j = min(N, i + len(sig))
    if 0 <= i < N: out[i:j] += sig[: j - i] * gain
def kick(): t = tt(0.4); f = 95 * np.exp(-t * 16) + 40; return np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 7)
def shaker(): t = tt(0.08); n = np.diff(np.random.randn(len(t)), prepend=0); return n * np.exp(-t * 45) * 0.18
def wood(f=800): t = tt(0.12); return np.sin(2 * np.pi * f * t) * np.exp(-t * 60) * 0.5
def pluck(f, l=0.5):  # marimba-ish
    t = tt(l); return (np.sin(2 * np.pi * f * t) + 0.25 * np.sin(2 * np.pi * 4 * f * t) * np.exp(-t * 30)) * np.exp(-t * 7) * 0.22
def tick(): t = tt(0.025); return np.sin(2 * np.pi * 2900 * t) * np.exp(-t * 180) * 0.3
def whoosh(l=0.55):
    t = tt(l); n = np.convolve(np.random.randn(len(t)), np.ones(24) / 24, mode="same"); return n * np.sin(np.pi * t / l) ** 2 * 0.9
def sub(l=1.5): t = tt(l); return np.sin(2 * np.pi * 46 * t) * np.exp(-t * 2)
# intro: airy pad + road noise
t = tt(HOOK + 0.05)
pad = sum(a * np.sin(2 * np.pi * f * t) for f, a in [(196, .09), (246.9, .06), (293.7, .05)]) * np.minimum(1, t / 0.12)
road = np.convolve(np.random.randn(len(t)), np.ones(260) / 260, mode="same") * 0.7
add(pad + road, 0)
scale = [293.7, 329.6, 392.0, 440.0, 523.3]; melody = [0, 2, 3, 2, 4, 3, 2, 1]
b = 0
while b * beat < DUR:
    t0 = b * beat
    if t0 >= HOOK:
        add(kick(), t0, 0.85); add(shaker(), t0 + beat / 2, 1)
        if b % 4 == 3: add(wood(), t0 + beat * 0.75, 0.6)
        if b % 2 == 0: add(pluck(scale[melody[(b // 2) % 8]]), t0, 1)
        tb = tt(beat * 0.85); fq = [73.4, 73.4, 98.0, 65.4][(b // 4) % 4]
        add(np.tanh(np.sin(2 * np.pi * fq * tb) * 3) * 0.10 * np.exp(-tb * 2.5), t0)
    b += 1
for x in np.arange(HOOK + 0.1, MAPEND - 1.6, beat / 4): add(tick(), x, 0.55)
for c in CUTS: add(whoosh(), c - 0.28, 0.55)
add(sub(), MAPEND - 1.25, 0.9); add(sub(1.8), CUTS[-1] + 0.05, 0.8)
fo = int(1.0 * SR); out[-fo:] *= np.linspace(1, 0, fo)
out /= np.max(np.abs(out)) * 1.05
with wave.open(wav, "wb") as w:
    w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((np.stack([out, out], 1) * 32767).astype(np.int16).tobytes())
print("ok", size)
