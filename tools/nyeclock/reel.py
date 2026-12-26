# NYE night told by a clock over one real take of the Tajamar piñata. python3 tools/nyeclock/reel.py <out.mp4> <tmpdir> [t1,t2 = stills only]
import sys,math,wave,subprocess,numpy as np
from PIL import Image,ImageDraw,ImageFont
OUT,TMP=sys.argv[1:3]
A='/usr/share/fonts/truetype/google-fonts/ofl/anton/Anton-Regular.ttf';I='/usr/share/fonts/opentype/inter/Inter-Bold.otf'
CR=(243,235,221);RD=(215,38,30);YL=(245,196,0);BK=(17,17,17)
F=lambda p,s:ImageFont.truetype(p,s)
FPS=30
# start, clock minutes after noon, label, headline, sub, accent
B=[(2.7,540,'9:00 PM','5 LIVE BANDS',"Malecón Tajamar, downtown. Till about 4 AM.",0),
   (5.4,630,'10:30 PM','LOCALS BRING DINNER',"Leave the glass at home. Not allowed last year.",0),
   (8.1,720,'12:00 AM','COUNTDOWN + DRONES',"Look up at midnight.",1),
   (10.8,770,'12:50 AM','20,000 PEOPLE',"That's the crowd expected. Got a ride back?",0)]
C0=13.6;D=18.2
def plate(d,y,t,s,bg,fg,pad=28,p=20,f=A,cx=540):
    f=F(f,s);b=d.textbbox((cx,y),t,font=f,anchor='mt');d.rectangle([b[0]-pad,b[1]-p,b[2]+pad,b[3]+p],fill=bg);d.text((cx,y),t,font=f,fill=fg,anchor='mt')
def clock(im,cx,cy,R,m,sec,lab,hot):
    s=2;L=Image.new('RGBA',(int(R*2.2)*s,)*2,(0,0,0,0));d=ImageDraw.Draw(L);c=L.width/2;r=R*s
    d.ellipse([c-r,c-r,c+r,c+r],fill=(17,17,17,235),outline=YL if hot else CR,width=9*s)
    for k in range(60):
        a=k*math.pi/30;big=k%5==0;q=r*(.80 if big else .87);d.line([c+q*math.sin(a),c-q*math.cos(a),c+r*.92*math.sin(a),c-r*.92*math.cos(a)],fill=CR,width=(8 if big else 3)*s)
    for ang,ln,w,col in ((m/720*2*math.pi,.5,15,CR),(m/60*2*math.pi,.76,10,CR),(sec/60*2*math.pi,.82,4,RD)):
        d.line([c-.12*r*math.sin(ang),c+.12*r*math.cos(ang),c+ln*r*math.sin(ang),c-ln*r*math.cos(ang)],fill=col,width=w*s)
    d.ellipse([c-13*s,c-13*s,c+13*s,c+13*s],fill=RD)
    L=L.resize((L.width//s,)*2,Image.LANCZOS);im.alpha_composite(L,(int(cx-L.width/2),int(cy-L.height/2)))
    if lab: plate(ImageDraw.Draw(im),cy+R+26,lab,82,YL if hot else CR,BK,pad=22,p=14,cx=cx)
def ease(u): u=min(1,max(0,u));return u*u*(3-2*u)
def frame(t):
    im=Image.new('RGBA',(1080,1920),(0,0,0,0));d=ImageDraw.Draw(im)
    if t>=C0:
        d.rectangle([0,0,1080,1920],fill=(17,17,17,150))
        plate(d,330,'COMING TO CANCÚN?',122,BK,CR)
        plate(d,585,'TAP THE WHATSAPP',134,YL,BK);plate(d,800,'BUTTON ON MY PROFILE',108,YL,BK)
        plate(d,1030,'Ask me about the ride back on the 31st.',48,CR,BK,f=I)
        plate(d,1170,'I KNOW A GUY',70,RD,CR);return im
    if t<B[0][0]:
        clock(im,285,470,215,719,t*6+42,None,0)
        plate(d,985,'NO NYE PLANS',170,BK,CR);plate(d,1212,'IN CANCÚN?',170,RD,CR);plate(d,1456,'The city throws its own party. Right here.',45,CR,BK,p=16,f=I);return im
    i=max(k for k in range(len(B)) if t>=B[k][0]);s,m,lab,h,sub,hot=B[i];p=B[i-1][1] if i else 480
    mm=p+(m-p)*ease((t-s)/.55);done=t-s>.5
    clock(im,285,470,215,mm,(t*6)%60,lab if done else None,hot)
    z=190
    while d.textlength(h,font=F(A,z))>930: z-=2
    plate(d,1130,h,z,YL if hot else (RD if i==3 else BK),BK if hot else CR)
    plate(d,1130+int(z*.98)+62,sub,42,CR,BK,p=16,f=I)
    d.text((540,1492),'City program, per local news Dec 26. It can change.',font=F(I,29),fill=CR,anchor='mm',stroke_width=3,stroke_fill=BK)
    return im
if len(sys.argv)>3:
    for t in map(float,sys.argv[3].split(',')): frame(t).save(f'{TMP}/f{t}.png')
    sys.exit()
# audio: original salsa montuno, 184 BPM feel, with clock ticks and a midnight bell
sr=48000;m=int(sr*D);T=np.arange(m)/sr;x=np.zeros(m);r=np.random.default_rng(31)
def add(at,s,g):
    k=int(at*sr);s=s[:max(0,m-k)];x[k:k+len(s)]+=g*s
Q=lambda du:np.arange(int(du*sr))/sr
hz=lambda n:440*2**((n-69)/12)
def pno(n,du=.42):
    q=Q(du);f=hz(n);return sum(np.sin(2*np.pi*f*k*q)*np.exp(-q*(5+2.2*k))/k**1.1 for k in range(1,7))*np.minimum(1,q/.002)
def bass(n):
    q=Q(.45);f=hz(n);return (np.sin(2*np.pi*f*q)+.35*np.sin(4*np.pi*f*q))*np.exp(-q*5)*np.minimum(1,q/.006)
def conga(f,k=16):
    q=Q(.22);return np.sin(2*np.pi*(f*q+1.2*(1-np.exp(-q*60))))*np.exp(-q*k)
def clave():
    q=Q(.07);return np.sin(2*np.pi*2350*q)*np.exp(-q*70)
def bellc():
    q=Q(.13);return (np.sign(np.sin(2*np.pi*562*q))+np.sign(np.sin(2*np.pi*845*q)))*np.exp(-q*28)*.5
def shk(k=70):
    q=Q(.06);return np.diff(r.standard_normal(len(q)),prepend=0)*np.exp(-q*k)
e=60/184/2;ST=.6   # eighth note
ch=[(45,[69,72,76]),(50,[69,74,77]),(52,[68,71,76]),(52,[68,74,76])]  # Am Dm E E7
pat=[0,2,3,5,7,8,10,11,13,15];idx=[0,1,2,1,0,2,1,2,0,1]
bar=16*e;n=0
while ST+n*8*e<D-.2:
    b0=ST+n*8*e;lo,c=ch[n%4];h=n%2
    for j,k in zip(range(10),pat):
        if k//8==h: 
            z=c[idx[j]];add(b0+(k%8)*e,pno(z)+pno(z+12),.27)
    for k,g in ((3,0),(6,7)): add(b0+k*e,bass(lo-12+g+(12 if lo<48 else 0)),.62)
    for k in ((0,3,6) if h==0 else (2,4)): add(b0+k*e,clave(),.32)
    for k,f,g in ((2,310,.3),(3,310,.16),(6,205,.45),(7,205,.45)): add(b0+k*e,conga(f),g)
    for k in range(8): add(b0+k*e,shk(),.10 if k%2 else .05)
    if n>=6:
        for k in (0,2,4,6): add(b0+k*e,bellc(),.10 if k%4 else .15)
    n+=1
def tick(at,g): 
    q=Q(.02);add(at,np.sin(2*np.pi*3100*q)*np.exp(-q*260)+.5*r.standard_normal(len(q))*np.exp(-q*400),g)
for k in range(3): tick(.05+k*.2,.5)
for s,*_ in B:
    for k in range(9): tick(s+k*.06,.22)
def gong(f):
    q=Q(2.2);return sum(a*np.sin(2*np.pi*f*k*q)*np.exp(-q*d) for k,a,d in ((1,1,1.6),(2.01,.6,2.2),(2.76,.4,3),(5.4,.2,5)))
add(8.6,gong(523.25),.55);add(9.3,gong(523.25),.4);add(C0,gong(659.3),.35)
x*=np.minimum(1,(D-T)/.6);x=np.tanh(x/abs(x).max()*1.6);x/=abs(x).max()*1.1
w=wave.open(TMP+'/a.wav','wb');w.setparams((1,2,sr,m,'NONE',''));w.writeframes((x*32767).astype('<i2').tobytes());w.close()
p=subprocess.Popen(['ffmpeg','-v','error','-y','-i','media/raw/IMG_6072.mp4','-t','6.2','-i',TMP+'/rev.mp4','-f','rawvideo','-pix_fmt','rgba','-s','1080x1920','-r','30','-i','-','-i',TMP+'/a.wav','-filter_complex',
 '[0:v]fps=30,setsar=1,format=yuv420p[p];[1:v]fps=30,setsar=1,format=yuv420p[q];[p][q]concat=n=2:v=1,eq=saturation=1.08:brightness=0.02,tpad=stop_mode=clone:stop_duration=1.5[b];[2:v]scale=out_color_matrix=bt709:out_range=tv,format=yuva420p[o];[b][o]overlay=shortest=1,format=yuv420p,setparams=range=tv:colorspace=bt709:color_primaries=bt709:color_trc=bt709[v];[3:a]acompressor=threshold=-18dB:ratio=4:attack=4:release=90:makeup=3,loudnorm=I=-14:TP=-2.5,alimiter=limit=0.7:level=0,aresample=48000[a]',
 '-map','[v]','-map','[a]','-t',str(D),'-c:v','libx264','-crf','20','-maxrate','8M','-bufsize','12M','-preset','medium','-c:a','aac','-b:a','160k','-map_metadata','-1','-movflags','+faststart',OUT],stdin=subprocess.PIPE)
for n in range(int(D*FPS)): p.stdin.write(frame(n/FPS).tobytes())
p.stdin.close();sys.exit(p.wait())
