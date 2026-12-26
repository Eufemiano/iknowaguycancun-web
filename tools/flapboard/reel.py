# Split-flap airport board over real footage. python3 tools/flapboard/reel.py <out.mp4> <tmpdir> [t1,t2 = stills only]
import sys,wave,subprocess,numpy as np
from PIL import Image,ImageDraw,ImageFont
OUT,TMP=sys.argv[1:3]
A='/usr/share/fonts/truetype/google-fonts/ofl/anton/Anton-Regular.ttf';I='/usr/share/fonts/opentype/inter/Inter-Bold.otf'
CR=(243,235,221);RD=(215,38,30);YL=(245,196,0);BK=(17,17,17)
F=lambda p,s:ImageFont.truetype(p,s)
FPS=30;H=2.6;D=17.0;C0=13.9
R=[('TOURIST TAX','YES, REAL',CR,2.6),('REAL PRICE','ABOUT $15',YL,4.6),('SOME PAID','UP TO $28',(255,92,80),6.8),('KIDS','SAME PRICE',CR,9.0),('PAY AT','VISITAX.GOB.MX',YL,11.0)]
CH="ABCDEFGHIJKLMNOPQRSTUVWXYZ$0123456789.?";N=14;cw,ch=47,92;X0,Y0=36,930;RH=110
FL=F(A,58);cache={}
def cell(c,col,sq):
    k=(c,col,sq)
    if k not in cache:
        im=Image.new('RGB',(cw-4,ch),(38,38,38));d=ImageDraw.Draw(im)
        if c!=' ': d.text(((cw-4)/2,ch/2),c,font=FL,fill=col,anchor='mm')
        d.rectangle([0,ch//2-1,cw,ch//2+1],fill=(12,12,12))
        if sq<1: 
            h=max(4,int(ch*sq));s=im.resize((cw-4,h));im=Image.new('RGB',(cw-4,ch),(24,24,24));im.paste(s,(0,(ch-h)//2))
        cache[k]=im
    return cache[k]
def plate(d,y,t,s,bg,fg,pad=28,p=20,f=A):
    f=F(f,s);b=d.textbbox((540,y),t,font=f,anchor='mt');d.rectangle([b[0]-pad,b[1]-p,b[2]+pad,b[3]+p],fill=bg);d.text((540,y),t,font=f,fill=fg,anchor='mt')
def frame(t):
    im=Image.new('RGBA',(1080,1920),(0,0,0,0));d=ImageDraw.Draw(im)
    if t>=C0:
        d.rectangle([0,0,1080,1920],fill=(17,17,17,110))
        plate(d,330,'LAND SMART.',165,BK,CR);plate(d,590,'COMMENT “TAX”',148,YL,BK)
        plate(d,850,"I'll send you the official link.",50,CR,BK,f=I)
        plate(d,985,'Need the ride too? Airport from $49 per car',42,RD,CR,f=I)
        plate(d,1110,'I KNOW A GUY · iknowaguycancun.com',40,BK,CR,f=I);return im
    if t<H: plate(d,235,'LANDING IN CANCÚN',134,BK,CR);plate(d,452,'THIS WEEKEND?',150,RD,CR);plate(d,680,"Don't overpay the tourist tax.",56,CR,BK,f=I)
    else: plate(d,250,'CANCÚN TOURIST TAX',118,BK,CR);plate(d,432,'Foreign visitors. Per person, per trip.',42,CR,BK,p=16,f=I)
    d.rounded_rectangle([14,Y0-86,1066,Y0+5*RH+8],16,fill=(17,17,17,255),outline=CR,width=3)
    d.text((X0+4,Y0-44),'ARRIVALS · CUN',font=F(A,46),fill=YL,anchor='lm')
    d.text((1044,Y0-42),'THIS WEEK',font=F(A,40),fill=CR,anchor='rm')
    for i,(l,v,col,s) in enumerate(R):
        y=Y0+i*RH;on=t>=s
        d.text((X0+4,y+ch/2),l,font=F(A,50),fill=CR if on else (150,145,136),anchor='lm')
        for j in range(N):
            x=1044-N*cw+j*cw+4;c=v[j] if j<len(v) else ' ';settle=s+.12+.05*j
            if not on:
                n=int(t*(5 if t<H else 2.5)+j*.37+i*1.3);show='?' if t>=H else CH[(n*7+j*11+i*5)%len(CH)];g=(95,92,86);sq=1
                if t<H: u=(t*5+j*.37+i*1.3)%1;sq=abs(u-.5)*2 if u<.9 else 1
            elif t<settle:
                n=int((t-s)*22)+j;show=CH[(n*5+j*3)%len(CH)];g=CR;sq=[.35,1][int(t*FPS)%2]
            else: show,g,sq=c,col,1
            im.paste(cell(show,g,round(max(.1,sq),1)),(x,y))
    return im
if len(sys.argv)>3:
    for t in map(float,sys.argv[3].split(',')): frame(t).save(f'{TMP}/f{t}.png')
    sys.exit()
# audio: original soft house loop 118 BPM, airport chime, flap clicks
sr=48000;m=int(sr*D);T=np.arange(m)/sr;x=np.zeros(m);r=np.random.default_rng(5)
def add(at,s,g):
    k=int(at*sr);s=s[:max(0,m-k)];x[k:k+len(s)]+=g*s
def bell(f,du=1.4):
    q=np.arange(int(du*sr))/sr;return (np.sin(2*np.pi*f*q)+.35*np.sin(4*np.pi*f*q)*np.exp(-q*6))*np.exp(-q*3.2)
def ep(fs,du):
    q=np.arange(int(du*sr))/sr;return sum(np.sin(2*np.pi*f*q+1.2*np.sin(2*np.pi*f*q)*np.exp(-q*7)) for f in fs)*np.exp(-q*4)*np.minimum(1,q/.004)
for a,f in ((0,783.99),(.22,659.26),(.44,523.25)): add(a,bell(f),.55)
for a,f in ((C0,523.25),(C0+.2,659.26),(C0+.4,783.99)): add(a,bell(f),.5)
bt=60/118;q=np.arange(int(.22*sr))/sr;kick=np.sin(2*np.pi*(48*q+3.5*(1-np.exp(-q*40))))*np.exp(-q*15)
hh=np.exp(-np.arange(int(.05*sr))/sr*80)
cs=[(87.31,[349.2,440,523.3,659.3]),(82.41,[329.6,392,493.9,587.3]),(73.42,[349.2,440,523.3,587.3]),(98,[349.2,392,493.9,587.3])]
for b in range(2,int(D/bt)):
    lo,c=cs[(b//4)%4];add(b*bt,kick,.75);add((b+.5)*bt,np.diff(r.standard_normal(len(hh)),prepend=0)*hh,.13)
    if b%4 in(0,2): add((b+(.5 if b%4==2 else 0))*bt,ep(c,.7),.13)
    qq=np.arange(int(.2*sr))/sr;add((b+.5)*bt,np.sin(2*np.pi*lo*qq)*np.exp(-qq*9)*np.minimum(1,qq/.005),.55)
def click(at,g):
    z=r.standard_normal(int(.018*sr))*np.exp(-np.arange(int(.018*sr))/sr*260);add(at,z,g)
for k in range(28): click(k*.09,.13)
for *_,s in R:
    for k in range(20): click(s+k*.042,.34*(1-k/30))
x*=np.minimum(1,(D-T)/.5);x/=abs(x).max()*1.1
def lin(pts):  # piecewise-linear ffmpeg expression
    e=str(pts[-1][1])
    for (a,u),(b,v) in reversed(list(zip(pts,pts[1:]))): e=f'if(lt(t,{b}),{u}+({v}-{u})*(t-{a})/{b-a},{e})'
    return e
K=[(0,90,1190),(1.25,180,1290),(2.5,314,1396),(3.75,550,1480),(5,820,1556),(5.6,960,1560),(7,1400,1570)]  # yacht-ad billboard track (blurred)
bx="clip("+lin([(a,x-165) for a,x,_ in K])+",0,750)";by=lin([(a,y-115) for a,_,y in K])
w=wave.open(TMP+'/a.wav','wb');w.setparams((1,2,sr,m,'NONE',''));w.writeframes((x*32767).astype('<i2').tobytes());w.close()
p=subprocess.Popen(['ffmpeg','-v','error','-y','-t','8.7','-i','media/raw/IMG_6285.mp4','-ss','13.3','-t','4.2','-i','media/raw/IMG_6253.mp4','-f','rawvideo','-pix_fmt','rgba','-s','1080x1920','-r','30','-i','-','-i',TMP+'/a.wav','-filter_complex',
 f"[0:v]split[g][h];[h]crop=330:230:x='{bx}':y='{by}',boxblur=26:3[hb];[g][hb]overlay=x='{bx}':y='{by}':enable='lt(t,6.3)',"+'crop=940:1670:70:250,scale=1080:1920,setpts=(PTS-STARTPTS)*1.333,minterpolate=fps=30:mi_mode=mci:mc_mode=aobmc:vsbmc=1,eq=contrast=1.12:saturation=1.15:brightness=0.02,setsar=1,format=yuv420p,trim=0:11.5,setpts=PTS-STARTPTS[p];[1:v]setpts=(PTS-STARTPTS)*1.36,fps=30,eq=saturation=1.1:brightness=0.03,setsar=1,format=yuv420p,setpts=PTS-STARTPTS[q];[p][q]concat=n=2:v=1,fps=30,tpad=stop_mode=clone:stop_duration=1.5[b];[2:v]scale=out_color_matrix=bt709:out_range=tv,format=yuva420p[o];[b][o]overlay=shortest=1,format=yuv420p,setparams=range=tv:colorspace=bt709:color_primaries=bt709:color_trc=bt709[v];[3:a]acompressor=threshold=-18dB:ratio=4:attack=4:release=90:makeup=3,loudnorm=I=-12.8:TP=-1.8,aresample=48000[a]',
 '-map','[v]','-map','[a]','-t',str(D),'-c:v','libx264','-crf','20','-maxrate','8M','-bufsize','12M','-preset','medium','-c:a','aac','-b:a','160k','-map_metadata','-1','-movflags','+faststart',OUT],stdin=subprocess.PIPE)
for n in range(int(D*FPS)): p.stdin.write(frame(n/FPS).tobytes())
p.stdin.close();sys.exit(p.wait())
