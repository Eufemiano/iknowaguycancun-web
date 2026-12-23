import numpy as np, wave, os, subprocess
from PIL import Image, ImageDraw, ImageFont
S=os.path.dirname(os.path.abspath(__file__))
A='/usr/share/fonts/truetype/google-fonts/ofl/anton/Anton-Regular.ttf';I='/usr/share/fonts/opentype/inter/Inter-Bold.otf'
CR=(243,235,221);RD=(215,38,30);YL=(245,196,0);BK=(17,17,17)
F=lambda p,s:ImageFont.truetype(p,s)
N=lambda:Image.new('RGBA',(1080,1920),(0,0,0,0))
D=17.6; layers=[]  # (img,t0,t1)
def tag(d,x,y,t,s,bg,fg):
    f=F(I,s);w=d.textlength(t,font=f);h=int(s*1.65);d.rectangle([x,y,x+w+40,y+h],fill=bg);d.text((x+20,y+h/2),t,font=f,fill=fg,anchor='lm')
sh=N();d=ImageDraw.Draw(sh)
for y in range(1920): d.line([(0,y),(1080,y)],fill=(0,0,0,int(95*max(0,min(1,(1700-y)/500)))))
layers.append((sh,0,D))
# hook
h=N();d=ImageDraw.Draw(h);d.text((70,330),'STORM ON',font=F(A,215),fill=CR,anchor='lt');d.text((70,560),'CHRISTMAS EVE',font=F(A,160),fill=CR,anchor='lt');d.text((70,752),'IN CANCÚN?',font=F(A,215),fill=CR,anchor='lt')
tag(d,70,1030,"Here's what still works tonight.",44,YL,BK);layers.append((h,0,2.6))
# header + rows
E0=14.6
hd=N();d=ImageDraw.Draw(hd);tag(d,70,250,'CANCÚN · TONIGHT, DEC 24',38,CR,BK);layers.append((hd,2.6,E0))
rows=[('BEACH?','NO.',RD,CR,'Waves forecast up to 4.5 m (15 ft).'),('BOATS?','ASK FIRST.',RD,CR,"Ports can close. Don't just show up."),('DINNER?','YES. EARLY.',YL,BK,'Message them first. Some close early.'),('RIDE BACK?','BOOK IT NOW.',YL,BK,'Before you leave the hotel.')]
T=[2.7,5.4,8.1,10.8]
for i,(q,v,bg,fg,s) in enumerate(rows):
    y=345+i*265;a=N();d=ImageDraw.Draw(a);d.text((70,y),q,font=F(A,108),fill=CR,anchor='lt');w=d.textlength(q,font=F(A,108));layers.append((a,T[i],E0))
    b=N();d=ImageDraw.Draw(b);x=70+w+34;f=F(A,74);vw=d.textlength(v,font=f);d.rectangle([x,y-6,x+vw+44,y+116],fill=bg);d.text((x+22,y+55),v,font=f,fill=fg,anchor='mm' if 0 else 'lm')
    print(q,x+vw+44);d.text((70,y+142),s,font=F(I,40),fill=CR,anchor='lt');layers.append((b,T[i]+.75,E0))
src=N();d=ImageDraw.Draw(src);d.text((70,1415),'Forecast: SMN, Dec 23. It can change. Filmed before the storm.',font=F(I,29),fill=CR,anchor='lt');layers.append((src,2.6,E0))
c=N();d=ImageDraw.Draw(c);d.rectangle([0,0,1080,1920],fill=(17,17,17,150));d.text((540,560),'NEED A RIDE',font=F(A,190),fill=CR,anchor='mt');d.text((540,770),'TONIGHT?',font=F(A,190),fill=CR,anchor='mt')
f=F(A,120);w=d.textlength('COMMENT “RIDE”',font=f);d.rectangle([540-w/2-40,1010,540+w/2+40,1185],fill=YL);d.text((540,1097),'COMMENT “RIDE”',font=f,fill=BK,anchor='mm');d.text((540,1235),'I know a guy. · iknowaguycancun.com',font=F(I,42),fill=CR,anchor='mt');layers.append((c,E0,D))
inp=[];fl="[0:v]eq=gamma=1.4:saturation=1.3[v0]"
for i,(im,a,b) in enumerate(layers):
    im.save(f'{S}/l{i}.png');inp+=['-i',f'{S}/l{i}.png'];fl+=f";[v{i}][{i+1}:v]overlay=enable='gte(t,{a})*lt(t,{b})'[v{i+1}]"
n=len(layers)
# audio: wind bed + slow lo-fi bass 84bpm + stamp hits
sr=48000;m=int(sr*D);t=np.arange(m)/sr;r=np.random.default_rng(7)
fr=np.fft.rfftfreq(m,1/sr);W=np.fft.rfft(r.standard_normal(m));wind=np.fft.irfft(W*np.exp(-((fr-420)/330)**2),m);wind/=abs(wind).max();x=.38*wind*(.6+.4*np.sin(2*np.pi*.13*t))
def add(at,s,g):
    k=int(at*sr);s=s[:max(0,m-k)];x[k:k+len(s)]+=g*s
bt=60/84;kk=np.arange(int(.35*sr))/sr;kick=np.sin(2*np.pi*(48*kk+4*(1-np.exp(-kk*30))))*np.exp(-kk*11)
pl=np.arange(int(1.3*sr))/sr
notes=[220,261.6,329.6,293.7,220,246.9,329.6,196]
for i in range(int(D/bt)):
    if i%2==0: add(i*bt,kick,.7)
    f0=notes[i%8];add(i*bt+bt/2*(i%2),(np.sin(2*np.pi*f0*pl)+.4*np.sin(4*np.pi*f0*pl))*np.exp(-pl*3.5),.2)
    if i%4==0: add(i*bt,np.sin(2*np.pi*[55,65.4,49,55][(i//4)%4]*pl)*np.exp(-pl*1.2),.35)
st=np.arange(int(.2*sr))/sr
for a in T+[E0-.75]: add(a+.75,(np.sin(2*np.pi*95*st)+.7*r.standard_normal(len(st)))*np.exp(-st*32),.75)
x*=np.minimum(1,(D-t)/.6);x/=abs(x).max()*1.1
w=wave.open(S+'/r.wav','wb');w.setparams((1,2,sr,m,'NONE',''));w.writeframes((x*32767).astype('<i2').tobytes())
fl+=f";[v{n}]format=yuv420p[v];[{n+1}:a]acompressor=threshold=-20dB:ratio=5:attack=3:release=80:makeup=4,alimiter=limit=0.8,loudnorm=I=-14:TP=-1.5,aresample=48000[a]"
subprocess.run(['ffmpeg','-v','error','-y','-ss','4.5','-t',str(D),'-i','media/raw/IMG_6176.mp4',*inp,'-i',S+'/r.wav','-filter_complex',fl,'-map','[v]','-map','[a]','-t',str(D),'-r','30','-c:v','libx264','-crf','18','-preset','veryfast','-c:a','aac','-b:a','160k','-movflags','+faststart','media/ads/nochebuena-storm-v1.mp4'],check=True)
