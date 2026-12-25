# Tear-off calendar forecast over one continuous real take. python3 reel.py <clip> <out.mp4> <tmpdir>
import sys,math,wave,subprocess,numpy as np
from PIL import Image,ImageDraw,ImageFont
SRC,OUT,TMP=sys.argv[1:4]
A='/usr/share/fonts/truetype/google-fonts/ofl/anton/Anton-Regular.ttf';I='/usr/share/fonts/opentype/inter/Inter-Bold.otf'
CR=(243,235,221);RD=(215,38,30);YL=(245,196,0);BK=(17,17,17)
F=lambda p,s:ImageFont.truetype(p,s)
FPS=30;H=2.5;TR=.42
# month, day, weekday, verdict, detail, seconds, accent
P=[('DEC','26','SATURDAY','CLOUDS + SHOWERS','80°F. Windy. Check the beach flag.',1.8,0),
   ('DEC','27','SUNDAY','WETTEST DAY','81°F. Go eat downtown.',1.8,0),
   ('DEC','28','MONDAY','ON AND OFF SHOWERS','80°F. Keep your plans flexible.',1.7,0),
   ('DEC','29','TUESDAY','ONE MORE GRAY DAY','77°F. Some rain, mostly early.',1.7,0),
   ('DEC','30','WEDNESDAY','CLEARING UP','79°F. Looking better.',1.7,0),
   ('DEC','31',"NEW YEAR'S EVE",'SUN + CLOUDS','78°F. A shower is possible. Go anyway.',2.9,1),
   ('JAN','1','FRIDAY','BEACH DAY','80°F. Sunny. Check the flag first.',1.7,1)]
S=[H];[S.append(S[-1]+p[5]) for p in P];C0=S[-1];D=C0+3.0
W,Hh,X,Y=800,790,140,690
def page(m,n,w,v,det,_,acc,q=False):
    s=2;im=Image.new('RGBA',(W*s,Hh*s),(0,0,0,0));d=ImageDraw.Draw(im)
    d.rounded_rectangle([0,0,W*s-1,Hh*s-1],18*s,fill=CR);d.rounded_rectangle([0,0,W*s-1,120*s],18*s,fill=RD);d.rectangle([0,60*s,W*s,120*s],fill=RD)
    d.text((40*s,62*s),m,font=F(A,72*s),fill=CR,anchor='lm');d.text(((W-40)*s,62*s),w,font=F(A,58*s),fill=CR,anchor='rm')
    if q:
        d.text((W*s/2,330*s),n,font=F(A,330*s),fill=BK,anchor='mm');d.text((W*s/2,650*s),'?',font=F(A,230*s),fill=RD,anchor='mm')
    else:
        d.text((W*s/2,325*s),n,font=F(A,330*s),fill=BK,anchor='mm')
        z=104
        while d.textlength(v,font=F(A,z*s))>(W-110)*s: z-=2
        if acc: d.rectangle([0,535*s,W*s,675*s],fill=YL)
        d.text((W*s/2,604*s),v,font=F(A,z*s),fill=BK if acc else RD,anchor='mm')
        d.text((W*s/2,727*s),det,font=F(I,37*s),fill=BK,anchor='mm')
    return im.resize((W,Hh),Image.LANCZOS)
qp=page('DEC','31',"NEW YEAR'S EVE",'','',0,0,True);pg=[page(*p) for p in P]
stack=[qp]+pg
def plate(d,y,t,s,bg,fg,pad=28,cx=540,p=20):
    f=F(A,s) if s>60 else F(I,s);b=d.textbbox((cx,y),t,font=f,anchor='mt');d.rectangle([b[0]-pad,b[1]-p,b[2]+pad,b[3]+p],fill=bg);d.text((cx,y),t,font=f,fill=fg,anchor='mt');return b[3]+p
def frame(t):
    im=Image.new('RGBA',(1080,1920),(0,0,0,0));d=ImageDraw.Draw(im)
    if t>=C0:
        d.rectangle([0,0,1080,1920],fill=(17,17,17,120));plate(d,400,'IN CANCÚN',150,BK,CR);plate(d,622,'THAT WEEK?',150,BK,CR)
        plate(d,850,'COMMENT “NYE”',148,YL,BK);plate(d,1105,"I'll send you a plan for your dates.",46,CR,BK)
        plate(d,1235,'THE PASS · your own driver · from $170',42,RD,CR);d.text((540,1345),'I know a guy. · iknowaguycancun.com',font=F(I,42),fill=CR,anchor='mt',stroke_width=3,stroke_fill=BK);return im
    if t<H: plate(d,250,'RAIN IN CANCÚN',165,BK,CR);plate(d,488,"ON NEW YEAR'S EVE?",126,RD,CR,p=22)
    else:
        plate(d,262,"RAIN ON NEW YEAR'S EVE?",92,BK,CR);plate(d,425,'Cancún forecast as of Dec 25. It can change.',32,CR,BK,20,p=13)
    i=0 if t<H else 1+max(k for k in range(len(P)) if t>=S[k]);y0=Y if t<H else Y-110
    # binder + shadow + stack edges
    d.rounded_rectangle([X+14,y0+22,X+W+14,y0+Hh+22],18,fill=(0,0,0,90))
    for k in (2,1): d.rounded_rectangle([X+3*k,y0+7*k,X+W-3*k,y0+Hh+7*k],18,fill=(205-12*k,196-12*k,180-12*k))
    im.alpha_composite(stack[i],(X,y0))
    if i>0 and t-S[i-1]<TR:   # previous page tears off
        u=(t-S[i-1])/TR;e=u*u;old=stack[i-1];L=Image.new('RGBA',(1500,1500),(0,0,0,0));L.alpha_composite(old,(350,355));sg=1 if i%2 else -1
        L=L.rotate(-26*e*sg,center=(350 if sg<0 else 350+W,355),resample=Image.BICUBIC)
        if u>.6: L.putalpha(L.split()[3].point(lambda v,k=(1-u)/.4:int(v*k)))
        big=Image.new('RGBA',(1080,1920),(0,0,0,0));big.paste(L,(int(X-350+sg*420*e),int(y0-355+900*e)));im.alpha_composite(big)
        d=ImageDraw.Draw(im)
    for x in (X+200,X+W-200): d.rounded_rectangle([x-13,y0-34,x+13,y0+26],13,fill=BK,outline=CR,width=3)
    return im
if len(sys.argv)>4:
    for t in map(float,sys.argv[4].split(',')): frame(t).save(f'{TMP}/f{t}.png')
    sys.exit()
# audio: original plucked ukulele-style loop, 112 BPM, C major
sr=48000;m=int(sr*D);T=np.arange(m)/sr;x=np.zeros(m);r=np.random.default_rng(11)
def add(at,s,g):
    k=int(at*sr);s=s[:max(0,m-k)];x[k:k+len(s)]+=g*s
def ks(f,dur,dk=.994):
    N=int(sr/f);b=r.uniform(-1,1,N);b=(b+np.roll(b,1)+np.roll(b,2))/3;o=np.empty(int(dur*sr))
    for k in range(0,len(o),N):
        o[k:k+N]=b[:len(o[k:k+N])];b=dk*.5*(b+np.roll(b,1))
    return o
cs=[(130.8,[392,523.3,659.3,784]),(98,[392,493.9,587.3,784]),(110,[440,523.3,659.3,880]),(87.3,[440,523.3,698.5,880])]
bt=60/112
cc=[[ks(f,.5) for f in c[1]] for c in cs];bs=[ks(c[0],.9,.998) for c in cs]
q=np.arange(int(.25*sr))/sr;kick=np.sin(2*np.pi*(50*q+3*(1-np.exp(-q*35))))*np.exp(-q*14)
sn=np.arange(int(.09*sr))/sr;shk=lambda:np.diff(r.standard_normal(len(sn)),prepend=0)*np.exp(-sn*45)
mel=[784,0,880,784,659,0,587,659,784,0,1046.5,880,784,0,659,587]
for b in range(int(D/bt)+1):
    c=(b//4)%4
    for h,g in ((0,.5),(.5,.75),(.75,.45)):
        for j,n in enumerate(cc[c]): add((b+h)*bt+j*.009,n,.3*g)
    if b%2==0: add(b*bt,bs[c],.8);add(b*bt,kick,.8)
    else: add(b*bt,shk(),.2)
    add((b+.5)*bt,shk(),.12)
    if mel[b%16] and b>=4: add(b*bt,ks(mel[b%16],.7,.997),.45)
tn=np.arange(int(.4*sr))/sr
for i in range(len(P)): # paper tear: crackly noise sweep
    z=r.standard_normal(len(tn))*(r.random(len(tn))>.6);z=np.diff(z,prepend=0);add(S[i],z*np.sin(np.pi*np.minimum(1,tn/.4))**.6*(.4+tn*1.5),.4)
add(S[5]+.42,ks(1046.5,1.2,.998)+ks(1318.5,1.2,.998),.7)
x*=np.minimum(1,(D-T)/.5);x/=abs(x).max()*1.1
w=wave.open(TMP+'/a.wav','wb');w.setparams((1,2,sr,m,'NONE',''));w.writeframes((x*32767).astype('<i2').tobytes());w.close()
k=D/14.6  # stretch the take (minus its last 1.6 s) over the whole reel
p=subprocess.Popen(['ffmpeg','-v','error','-y','-t','14.6','-i',SRC,'-f','rawvideo','-pix_fmt','rgba','-s','1080x1920','-r','30','-i','-','-i',TMP+'/a.wav','-filter_complex',
 f'[0:v]setpts={k}*PTS,fps=30,tpad=stop_mode=clone:stop_duration=1,eq=saturation=1.12[b];[1:v]scale=out_color_matrix=bt709:out_range=tv,format=yuva420p[o];[b][o]overlay=shortest=1,format=yuv420p,setparams=range=tv:colorspace=bt709:color_primaries=bt709:color_trc=bt709[v];[2:a]acompressor=threshold=-18dB:ratio=4:attack=4:release=90:makeup=3,loudnorm=I=-13.2:TP=-1.2,aresample=48000[a]',
 '-map','[v]','-map','[a]','-t',str(D),'-c:v','libx264','-crf','20','-maxrate','8M','-bufsize','12M','-preset','medium','-c:a','aac','-b:a','160k','-map_metadata','-1','-movflags','+faststart',OUT],stdin=subprocess.PIPE)
for n in range(int(D*FPS)): p.stdin.write(frame(n/FPS).tobytes())
p.stdin.close();sys.exit(p.wait())
