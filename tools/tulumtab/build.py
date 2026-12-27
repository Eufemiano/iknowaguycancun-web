# Uso: python3 build.py <carpeta_fotos> <carpeta_salida> <prefijo>
import sys,os,pathlib
from PIL import Image,ImageFilter
from playwright.sync_api import sync_playwright
P,O,PRE=sys.argv[1:4]
T=pathlib.Path(P)
def crop(n,box,size,blur=()):
    im=Image.open(T/f"{n}.jpg").convert("RGB")
    for b in blur:                       # caras: difuminadas
        r=im.crop(b); r=r.resize((max(1,r.width//14),max(1,r.height//14))).resize(r.size,Image.BICUBIC).filter(ImageFilter.GaussianBlur(5)); im.paste(r,b)
    im=im.crop(box).resize(size,Image.LANCZOS).filter(ImageFilter.UnsharpMask(1.2,50,2))
    f=T/f"c{n}.png"; im.save(f); return f.as_uri()
W=(1080,1350)
a=crop("6355",(0,126,1512,2016),W)
b=crop("6339",(0,80,1932,2495),W,[(985,1170,1110,1265),(1065,1160,1110,1235),(860,1305,905,1355)])
c=crop("6347",(150,60,1512,1762),W,[(0,840,220,960)])
d=crop("6336",(0,0,1932,1130),(1080,632))
e=crop("6345",(0,110,1512,2000),W)
f=crop("6348",(0,60,1512,1950),W)
g=crop("6341",(0,80,1932,2495),W)
s=crop("6356",(378,0,1512,2016),(1080,1920))
CSS="""*{margin:0;box-sizing:border-box}body{width:1080px;overflow:hidden;font-family:Inter;color:#F3EBDD}
.s{position:relative;width:1080px;height:1350px;background-size:cover;overflow:hidden}
.h{font-family:Anton;text-transform:uppercase;line-height:1.04;letter-spacing:-.5px}
.a{position:absolute}.ink{color:#111}.red{color:#D7261E}
.tab{position:absolute;right:64px;top:64px;background:#F3EBDD;color:#111;padding:16px 26px 18px;text-align:right}
.tab i{display:block;font:600 24px Inter;letter-spacing:.5px}.tab b{font:400 76px/1 Anton}
.p{font-weight:600;font-size:38px;line-height:1.35}
"""
def bg(u,grad=""): return f"background-image:{grad+',' if grad else ''}url('{u}')"
def tab(v): return f'<div class="tab"><i>Your tab</i><b>{v}</b></div>'
S=[]
S.append(f'''<div class="s ink" style="{bg(a)}"><div class="a h" style="left:64px;top:70px;font-size:182px">How much<br>is Tulum,<br><span class="red">really?</span></div>
<div class="a p" style="left:68px;top:670px;font-weight:700">The ruins, per person. December 2026.</div></div>''')
S.append(f'''<div class="s" style="{bg(b,'linear-gradient(0deg,rgba(17,17,17,.94) 0,rgba(17,17,17,.86) 26%,rgba(17,17,17,0) 46%)')}">{tab('$8')}
<div class="a" style="left:64px;bottom:76px;width:950px"><div class="h" style="font-size:150px">165 pesos.</div>
<div class="p" style="margin-top:18px">About $8 USD: the ticket for foreign visitors. Older guides say 500 or 600+. The fees changed in July.</div></div></div>''')
S.append(f'''<div class="s" style="{bg(c,'linear-gradient(0deg,rgba(17,17,17,.95) 0,rgba(17,17,17,.88) 30%,rgba(17,17,17,0) 52%)')}">{tab('$8')}
<div class="a" style="left:64px;bottom:76px;width:950px"><div class="h" style="font-size:150px">The walk: free.</div>
<div class="p" style="margin-top:18px">About 8 minutes from the ticket booth. Little kids, pregnant, bad knee? There’s a cart for 20 pesos, about $1. It’s optional.</div></div></div>''')
S.append(f'''<div class="s ink" style="background:#F3EBDD"><img src="{d}" style="display:block;width:1080px;height:632px">{tab('$9').replace('class="tab"','class="tab" style="background:#111;color:#F3EBDD;top:572px"')}
<div class="a" style="left:64px;top:770px;width:950px"><div class="h" style="font-size:190px">Restroom:<br><span class="red">$1.</span></div>
<div class="p" style="margin-top:26px">It’s at the entrance. Go before you walk in.</div></div></div>''')
S.append(f'''<div class="s" style="{bg(e)}">{tab('$9')}
<div class="a h" style="left:64px;top:300px;font-size:190px">This view:<br>included.</div></div>''')
S.append(f'''<div class="s ink" style="{bg(f)}"><div class="a h" style="left:64px;top:60px;font-size:104px">Before you go</div>
<div class="a" style="left:0;bottom:0;width:1080px;background:#111;color:#F3EBDD;padding:44px 64px 60px">
{''.join(f'<div style="display:flex;align-items:baseline;gap:34px;padding:12px 0"><span class="h" style="font-size:62px;width:330px;flex:none">{x}</span><span class="p" style="font-size:35px">{y}</span></div>' for x,y in [('8 AM–5 PM','Last entry is 3:30 PM.'),('Pesos','Bring cash, plus a little extra.'),('80 miles','From Cancún. About 2 hours.')])}</div></div>''')
row=lambda x,y,z='':f'<div style="display:flex;justify-content:space-between;font-weight:600;font-size:37px;padding:9px 0;{z}"><span>{x}</span><span>{y}</span></div>'
S.append(f'''<div class="s ink" style="{bg(g,'linear-gradient(rgba(17,17,17,.35),rgba(17,17,17,.35))')}">
<div class="a" style="left:110px;top:64px;width:860px;background:#F3EBDD;padding:44px 54px 40px"><div class="h" style="font-size:70px;margin-bottom:14px">Tulum ruins, 1 person</div>
{row('Ticket, 165 pesos','$8')}{row('Walk in','$0')}{row('Restroom','$1')}{row('The view','$0')}
<div style="display:flex;justify-content:space-between;align-items:center;border-top:4px solid #111;margin-top:14px;padding-top:12px" class="h"><span style="font-size:96px">Total</span><span style="font-size:124px;background:#F5C400;padding:0 22px">$9</span></div>
<div style="font-weight:500;font-size:29px;line-height:1.4;margin-top:20px">Local press also lists a 100-peso Jaguar Park fee, about $5. It wasn’t charged at this entrance, but carry extra pesos.</div></div>
<div class="a" style="left:0;bottom:0;width:1080px;background:#111;color:#F3EBDD;padding:38px 64px 54px"><div class="h" style="font-size:112px">You know a guy.</div>
<div class="p" style="margin-top:10px">Coming to Cancún? Tap the WhatsApp button on my profile.</div></div></div>''')
ST=f'''<div class="s ink" style="height:1920px;{bg(s)}"><div class="a h" style="left:72px;top:240px;font-size:128px;line-height:1.24">Rainy Sunday<br>in Cancún?</div>
<div class="a p" style="left:76px;top:572px;font-size:36px;font-weight:700;white-space:nowrap">Monday looks better: 79°F, windy, 30% rain.</div>
<div class="a" style="left:76px;top:1440px;background:#111;color:#F3EBDD;font-weight:600;font-size:36px;padding:16px 24px">He already has a rock. You know a guy.</div>
<div class="a" style="left:76px;top:1520px;background:#F3EBDD;font-weight:500;font-size:28px;padding:10px 20px">Forecast: Meteored, Dec 27. Photo: Tulum.</div></div>'''
with sync_playwright() as pw:
    br=pw.chromium.launch(); 
    def shot(html,h,name):
        pg=br.new_page(viewport={"width":1080,"height":h}); fp=T/"t.html"; fp.write_text(f"<meta charset=utf8><style>{CSS}</style>{html}")
        pg.goto(fp.as_uri()); pg.evaluate("document.fonts.ready"); pg.wait_for_timeout(300); pg.screenshot(path=str(T/"t.png")); pg.close()
        Image.open(T/"t.png").convert("RGB").save(os.path.join(O,name),quality=93,subsampling=0)
    for i,h in enumerate(S,1): shot(h,1350,f"{PRE}-tulum-tab-0{i}.jpg")
    shot(ST,1920,f"{PRE}-story-rainy-sunday.jpg")
