import numpy as np, wave, subprocess
SR=48000; DUR=14.94; N=int(SR*DUR); L=np.zeros(N); Rr=np.zeros(N); rng=np.random.default_rng(5)
tt=lambda s: np.arange(int(s*SR))/SR
def add(s,t0,g=1,pan=0):
    i=int(t0*SR); 
    if i>=N: return
    j=min(N,i+len(s)); L[i:j]+=s[:j-i]*g*(1-max(0,pan)*.7); Rr[i:j]+=s[:j-i]*g*(1+min(0,pan)*.7)
def bell(f,l=2.2):
    t=tt(l); return (np.sin(2*np.pi*f*t)*np.exp(-t*2.6)+.45*np.sin(2*np.pi*f*2.76*t)*np.exp(-t*6)+.2*np.sin(2*np.pi*f*5.4*t)*np.exp(-t*14))*np.minimum(1,t/.002)
def filt(x,a,b):
    X=np.fft.rfft(x); f=np.fft.rfftfreq(len(x),1/SR); X*=1/(1+(f/b)**6)*(1-1/(1+(f/a)**4)); return np.fft.irfft(X,len(x))
m=lambda n:440*2**((n-69)/12)
CR=3.77  # crossing the glass
# cold wind
t=tt(4.4); w=filt(rng.normal(0,1,len(t)),250,900); w/=np.abs(w).max(); w*=(.55+.45*np.sin(2*np.pi*.33*t+1))*np.minimum(1,t/.05)*np.clip((CR+.25-t)/.4,0,1); add(w,0,.20)
# music box: original phrase, slows into the glass
for k,(n,b) in enumerate([(83,0),(78,.32),(81,.64),(74,.96),(85,1.44),(81,1.76),(78,2.08),(76,2.4),(83,2.88),(88,3.2)]): add(bell(m(n)),b,.21,(-1)**k*.45)
for n,b in [(59,0),(55,1.44),(57,2.88)]: add(bell(m(n),3),b,.16)
# riser + glass pass
t=tt(1.5); r=filt(rng.normal(0,1,len(t)),900,7000); r/=np.abs(r).max(); add(r*(t/1.5)**3,CR-1.5,.42)
t=tt(1.2); f=60+90*np.exp(-t*7); add(np.sin(2*np.pi*np.cumsum(f)/SR)*np.exp(-t*3.2),CR,.75)
for k in range(16): add(bell(rng.uniform(2200,6200),.9),CR+rng.uniform(0,.45),.055,rng.uniform(-1,1))
# warm groove from inside the globe to the end card
bpm=108; bt=60/bpm; S=CR+.05; E=12.42
def kick(): t=tt(.32); return np.sin(2*np.pi*np.cumsum(48+110*np.exp(-t*26))/SR)*np.exp(-t*9)
def shk(): t=tt(.07); x=np.diff(rng.normal(0,1,len(t)),prepend=0); return x*np.exp(-t*48)*np.minimum(1,t/.008)
def clap(): t=tt(.2); x=filt(rng.normal(0,1,len(t)),800,5000); return x/np.abs(x).max()*np.exp(-t*20)
def mar(f): t=tt(.7); return (np.sin(2*np.pi*f*t)*np.exp(-t*7)+.35*np.sin(2*np.pi*f*3.93*t)*np.exp(-t*22))*np.minimum(1,t/.002)
def bass(f,l): t=tt(l); return np.tanh(1.8*np.sin(2*np.pi*f*t))*np.exp(-t*2.2)*np.minimum(1,t/.006)*np.clip((l-t)/.03,0,1)
def pad(ns,l): t=tt(l); return sum(np.sin(2*np.pi*m(n)*(1+d)*t) for n in ns for d in(-.002,.002))*np.minimum(1,t/.25)*np.clip((l-t)/.3,0,1)/len(ns)
prog=[(38,(62,66,69,73)),(43,(62,67,71,74)),(35,(62,66,71,73)),(45,(61,64,69,73))]
pat=[(0,3),(.75,2),(1.5,1),(2,2),(2.75,3),(3.5,0)]
b=0
while S+b*bt<E:
    t0=S+b*bt; bar=b//4; root,ch=prog[bar%4]
    add(kick(),t0,.62)
    if b%2: add(clap(),t0,.22)
    for q in range(4):
        if t0+q*bt/4<E: add(shk(),t0+q*bt/4,.10 if q%2 else .16,.3)
    if b%4==0:
        l=min(bt*4,E-t0+.3); add(pad(ch,l),t0,.075)
        for o,k in pat:
            if t0+o*bt<E: add(mar(m(ch[k]+12)),t0+o*bt,.23,(k-1.5)/2)
        for o,l in((0,.9),(1.5,.45),(2,.9),(3.5,.45)):
            if t0+o*bt<E: add(bass(m(root),bt*l),t0+o*bt,.27)
    b+=1
# real ambience of Franco's palm clip
raw=subprocess.run(['ffmpeg','-v','error','-ss','1','-t','4','-i','/home/claude/iknowaguycancun-web/media/raw/IMG_6171.mp4','-ac','1','-ar',str(SR),'-f','f32le','-'],capture_output=True).stdout
a=np.frombuffer(raw,np.float32).copy(); a/=max(1e-6,np.abs(a).max()); n=len(a); e=np.minimum(1,np.arange(n)/4800)*np.minimum(1,(n-np.arange(n))/9600); add(a*e,5.55,.20)
for c in(5.6,9.4,12.4):
    t=tt(.5); x=filt(rng.normal(0,1,len(t)),500,5000); add(x/np.abs(x).max()*np.sin(np.pi*t/.5)**2,c-.28,.22)
# back to winter: loops into the first note
t=tt(2.5); w=filt(rng.normal(0,1,len(t)),250,900); add(w/np.abs(w).max()*np.minimum(1,t/.5),12.42,.18)
for k,(n,b) in enumerate([(74,0),(78,.32),(81,.64),(85,.96),(86,1.44),(81,1.9)]): add(bell(m(n)),12.45+b,.21,(-1)**k*.45)
st=np.stack([L,Rr],1); st=np.tanh(st*1.15); st/=np.abs(st).max()*1.05; st[-2400:]*=np.linspace(1,.0,2400)[:,None]
with wave.open('a.wav','wb') as f: f.setnchannels(2); f.setsampwidth(2); f.setframerate(SR); f.writeframes((st*32767).astype(np.int16).tobytes())
