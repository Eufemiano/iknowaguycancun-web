"""Historia (imagen 1080x1920). Uso: from build import story"""
from PIL import Image, ImageDraw, ImageFont, ImageFilter
CREAM, BLACK, RED, YEL = (243,235,221), (17,17,17), (215,38,30), (245,196,0)
AN = '/usr/share/fonts/truetype/google-fonts/ofl/anton/Anton-Regular.ttf'; IN = '/usr/share/fonts/opentype/inter/Inter-Bold.otf'
def story(photo, out, head, body, small, ask, cx=.5, cy=.5, zoom=1.0, top=290):
    """head: [(texto, resaltar)] · body: líneas · small: fuente o None · ask: línea sobre el enlace"""
    im = Image.open(photo).convert('RGB'); s = max(1080/im.width, 1920/im.height)*zoom; w, h = 1080/s, 1920/s
    x = min(max(cx*im.width-w/2, 0), im.width-w); y = min(max(cy*im.height-h/2, 0), im.height-h)
    im = im.resize((1080,1920), Image.LANCZOS, (x,y,x+w,y+h)); sh = Image.new('L', (1,1920))
    for i in range(1920): sh.putpixel((0,i), int(150*min(1, max(0, (1560-i)/360))))
    im.paste(BLACK, (0,0,1080,1920), sh.resize((1080,1920))); d = ImageDraw.Draw(im); y = top
    for t, hl in head:
        z = 190
        while ImageFont.truetype(AN, z).getlength(t) > 890: z -= 2
        f = ImageFont.truetype(AN, z); b = d.textbbox((0,0), t, font=f); tw, th = b[2]-b[0], b[3]-b[1]; tx = (1080-tw)//2
        if hl: d.rectangle((tx-32, y-4, tx+tw+32, y+th+44), fill=YEL); y += 20
        d.text((tx-b[0], y-b[1]), t, font=f, fill=BLACK if hl else CREAM); y += th+(60 if hl else 36)
    y += 20
    for t, z in [(t,46) for t in body]+([(small,32)] if small else [])+[(ask,42)]:
        f = ImageFont.truetype(IN, z); tw = d.textlength(t, font=f); assert tw < 980, t
        d.text(((1080-tw)/2, y), t, font=f, fill=CREAM); y += 68
    y += 14; f = ImageFont.truetype(IN, 46); t = 'wa.me/529934369007'; tw = d.textlength(t, font=f); x = (1080-tw-58)/2
    d.rounded_rectangle((x-36, y, x+tw+94, y+94), 47, fill=BLACK); d.ellipse((x, y+32, x+30, y+62), fill=RED); d.text((x+58, y+19), t, font=f, fill=CREAM)
    assert y+94 < 1536; im.save(out, quality=92)
