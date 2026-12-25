# "Open or closed?" quiz: a door sign flips over a real driving take. python3 reel.py <clip> <out.mp4> <tmpdir>
import sys,math,wave,subprocess,numpy as np
from PIL import Image,ImageDraw,ImageFont
SRC,OUT,TMP=sys.argv[1:4]
A='/usr/share/fonts/truetype/google-fonts/ofl/anton/Anton-Regular.ttf';I='/usr/share/fonts/opentype/inter/Inter-Bold.otf'
CR=(243,235,221);RD=(215,38,30);YL=(245,196,0);BK=(17,17,17)
F=lambda p,s:ImageFont.truetype(p,s)
FPS=30;H=2.7;R=3.2;C0=H+4*R;D=C0+3.0
Q=[('COSTCO?','CLOSED',RD,CR,'All day on the 25th.'),
   ('WALMART?','OPEN',CR,BK,'About 10 AM to 8 PM. Check your store.'),
   ('BANKS?','CLOSED',RD,CR,'Back Monday the 28th. ATMs still work.'),
   ('LOCAL TACOS?','ASK FIRST',YL,BK,'Many small spots close. Message them.')]
def card(t,bg,fg):
    W,Hh=760,330;s=2;im=Image.new('RGBA',(W*s,Hh*s),(0,0,0,0));d=ImageDraw.Draw(im)
    d.rounded_rectangle([0,0,W*s-1,Hh*s-1],36*s,fill=bg);d.rounded_rectangle([16*s,16*s,(W-16)*s,(Hh-16)*s],24*s,outline=fg,width=6*s)
    z=230
    while d.textlength(t,font=F(A,z*s))>(W-110)*s: z-=4
    d.text((W*s/2,Hh*s/2),t,font=F(A,z*s),fill=fg,anchor='mm')
    return im.resize((W,Hh),Image.LANCZOS)
front=card('?',BK,CR);backs=[card(q[1],q[2],q[3]) for q in Q]
def plate(d,y,t,s,bg,fg,pad=30,cx=540):
    f=F(A,s) if s>60 else F(I,s);b=d.textbbox((cx,y),t,font=f,anchor='mt');p=22 if s>60 else 16
    d.rectangle([b[0]-pad,b[1]-p,b[2]+pad,b[3]+p],fill=bg);d.text((cx,y),t,font=f,fill=fg,anchor='mt');return b[3]+p
def sign(im,d,face,sx,ang,top):
    # hangs from (540,top); swings as a pendulum
    px,py=540,top;L=150;Wc=max(6,int(760*abs(sx)));c=face.resize((Wc,330)) if Wc!=760 else face
    layer=Image.new('RGBA',(1080,900),(0,0,0,0));dd=ImageDraw.Draw(layer)
    dd.line([(540,0),(540-Wc*.33,L+20)],fill=CR,width=7);dd.line([(540,0),(540+Wc*.33,L+20)],fill=CR,width=7)
    sh=Image.new('RGBA',c.size,(0,0,0,0));sh.paste((0,0,0,90),(0,0),c.split()[3]);layer.alpha_composite(sh,(540-Wc//2+10,L+14));layer.alpha_composite(c,(540-Wc//2,L))
    dd.ellipse([524,-16,556,16],fill=RD)
    layer=layer.rotate(ang,center=(540,0),resample=Image.BICUBIC);im.alpha_composite(layer,(0,top))
def frame(t):
    im=Image.new('RGBA',(1080,1920),(0,0,0,0));d=ImageDraw.Draw(im)
    if t<H:
        d.rectangle([0,0,1080,1920],fill=(17,17,17,70))
        plate(d,300,"WHAT'S OPEN",180,BK,CR);plate(d,526,'IN CANCÚN ON',150,BK,CR);y=plate(d,742,'CHRISTMAS DAY?',150,RD,CR)
        sign(im,d,front,.62+.0*t,5*math.sin(t*4.2)*math.exp(-t*.25),y)
        plate(d,1395,'Guess before the sign flips.',46,YL,BK)
    elif t<C0:
        i=int((t-H)/R);u=(t-H)-i*R;q=Q[i];FL=1.35
        plate(d,250,f'CHRISTMAS DAY  ·  {i+1}/4',38,CR,BK)
        y=plate(d,350,q[0],190 if len(q[0])<10 else 165,BK,CR)
        a=min(1,max(0,(u-FL)/.38));e=a*a*(3-2*a);co=math.cos(math.pi*e);ang=7*math.exp(-u*2.2)*math.cos(u*7)
        if u>FL+.3: v=u-FL-.3;ang=5*math.exp(-v*2.5)*math.sin(v*9)
        sign(im,d,front if co>0 else backs[i],co if abs(co)>.01 else .01,ang,y)
        if u<FL:
            k=1-u/FL;d.rectangle([160,1150,920,1172],fill=(17,17,17,170));d.rectangle([160,1150,160+760*k,1172],fill=YL)
        elif a>=1: plate(d,1170,q[4],44,BK,CR,24)
        d.text((540,1440),'Hours can vary by store. Filmed before the storm.',font=F(I,30),fill=CR,anchor='mt',stroke_width=3,stroke_fill=BK)
    else:
        d.rectangle([0,0,1080,1920],fill=(17,17,17,130));plate(d,420,'NOT SURE IF',170,BK,CR);plate(d,630,"IT'S OPEN?",170,BK,CR)
        plate(d,880,'COMMENT “OPEN”',140,YL,BK);plate(d,1110,"I'll send you the list.",50,CR,BK)
        plate(d,1250,'Need the ride too? I know a guy.',46,RD,CR);d.text((540,1380),'iknowaguycancun.com',font=F(I,44),fill=CR,anchor='mt',stroke_width=3,stroke_fill=BK)
    return im
# audio: original cumbia-style loop, 98 BPM
sr=48000;m=int(sr*D);T=np.arange(m)/sr;x=np.zeros(m);r=np.random.default_rng(3)
def add(at,s,g):
    k=int(at*sr);s=s[:max(0,m-k)];x[k:k+len(s)]+=g*s
bt=60/98
def n(f,dur,dec,h=(1,.35,.2)):
    q=np.arange(int(dur*sr))/sr;return sum(a*np.sin(2*np.pi*f*(j+1)*q) for j,a in enumerate(h))*np.exp(-q*dec)*np.minimum(1,q/.004)
def ns(dur,dec):
    q=np.arange(int(dur*sr))/sr;z=r.standard_normal(len(q));return np.diff(z,prepend=0)*np.exp(-q*dec)
ch=[(55,[220,261.6,329.6]),(73.4,[220,293.7,349.2]),(82.4,[207.7,246.9,329.6]),(55,[220,261.6,329.6])]
mel=[659,0,587,523,0,440,494,523, 587,0,523,494,440,0,415,440]
for b in range(int(D/bt)+1):
    rt,cd=ch[(b//4)%4];add(b*bt,n(48,.3,13,(1,.2)),.8 if b%2==0 else .35)
    add(b*bt,n(rt*(1 if b%2==0 else 1.5),.5,4),.5)
    add(b*bt,ns(.2,14),.10);add(b*bt+bt*.5,ns(.05,60),.12);add(b*bt+bt*.75,ns(.05,60),.12)
    for f in cd: add(b*bt+bt*.5,n(f,.22,9,(1,.6,.5,.3)),.10)
    for h in (0,1):
        f=mel[(b*2+h)%16]
        if f: add(b*bt+h*bt/2,n(f,.45,6,(1,.1,.4,.05,.2)),.17)
for i,q in enumerate(Q):
    s=H+i*R
    for k in range(3): add(s+.15+k*.4,n(1400,.06,70,(1,)),.35)
    add(s+1.35,ns(.35,9),.18);add(s+1.72,n(150,.2,22),.8)
    for k,f in enumerate((784,1047) if q[1]=='OPEN' else (330,247) if q[1]=='CLOSED' else (587,587)): add(s+1.74+k*.12,n(f,.5,6),.45)
x*=np.minimum(1,(D-T)/.5);x/=abs(x).max()*1.1
w=wave.open(TMP+'/a.wav','wb');w.setparams((1,2,sr,m,'NONE',''));w.writeframes((x*32767).astype('<i2').tobytes());w.close()
p=subprocess.Popen(['ffmpeg','-v','error','-y','-ss','2','-t',str(D),'-i',SRC,'-f','rawvideo','-pix_fmt','rgba','-s','1080x1920','-r','30','-i','-','-i',TMP+'/a.wav','-filter_complex',
 '[0:v]scale=1080:1920:flags=lanczos,unsharp=5:5:0.5,fps=30[b];[b][1:v]overlay=format=auto,format=yuv420p[v];[2:a]acompressor=threshold=-18dB:ratio=4:attack=4:release=90:makeup=3,loudnorm=I=-14:TP=-1.5,aresample=48000[a]',
 '-map','[v]','-map','[a]','-t',str(D),'-c:v','libx264','-crf','21','-maxrate','8M','-bufsize','12M','-preset','medium','-c:a','aac','-b:a','160k','-map_metadata','-1','-movflags','+faststart',OUT],stdin=subprocess.PIPE)
for k in range(int(D*FPS)): p.stdin.write(frame(k/FPS).tobytes())
p.stdin.close();sys.exit(p.wait())
