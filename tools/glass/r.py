import cv2,numpy as np,cairocffi as C,math,sys,subprocess
from PIL import Image,ImageDraw,ImageFont
W,H=1080,1920;FPS=30;DUR=12.4;N=int(DUR*FPS)
INK=np.array([16,16,16],np.float32);CREAM=np.array([255,251,234],np.float32);RED=np.array([230,39,39],np.float32)
def ss(a,b,x):
    x=np.clip((x-a)/(b-a),0,1);return x*x*(3-2*x)
def kf(t,ks):
    if t<=ks[0][0]:return np.array(ks[0][1],float)
    for (a,u),(b,v) in zip(ks,ks[1:]):
        if t<=b:
            s=ss(a,b,t);return np.array(u,float)*(1-s)+np.array(v,float)*s
    return np.array(ks[-1][1],float)
# ---------- mano: cada dedo = 4 puntos (x,y,r), unidades = largo de mano
def fg(b,ang,L,r,curl=0,bend=0):
    a=math.radians(ang);p=[(b[0],b[1],r*1.08)];x,y=b
    for i,(f,k) in enumerate(((.46,1.0),(.29,.9),(.25,.74))):
        a2=a+math.radians(bend*(i+.3));x+=math.sin(a2)*L*f*(1-curl);y+=math.cos(a2)*L*f*(1-curl);p.append((x,y,r*k))
    return p
B=[(-.145,.455),(-.045,.49),(.058,.475),(.15,.415)]
def pose(n):
    if n=='open':
        return [fg(B[0],-13,.405,.048,0,2),fg(B[1],-3,.455,.050,0,1),fg(B[2],7,.42,.047,0,-1),fg(B[3],21,.325,.040,0,-3),
                [(-.10,.10,.085),(-.225,.235,.066),(-.325,.345,.053),(-.385,.455,.041)]]
    if n=='point':
        return [fg(B[0],-3,.43,.048,0,1),fg(B[1],0,.455,.054,.74),fg(B[2],5,.42,.052,.78),fg(B[3],10,.325,.046,.76),
                [(-.10,.12,.085),(-.19,.26,.066),(-.13,.37,.056),(-.05,.42,.047)]]
    if n=='pinch':
        tip=(-.235,.70)
        return [[(B[0][0],B[0][1],.052),(-.20,.63,.049),(-.245,.70,.043),(tip[0]-.01,tip[1]+.045,.037)],
                fg(B[1],4,.455,.050,.16,5),fg(B[2],13,.42,.047,.12,5),fg(B[3],27,.325,.040,.08,3),
                [(-.10,.10,.085),(-.235,.27,.066),(-.285,.47,.052),(tip[0]-.035,tip[1]-.03,.041)]]
P={k:np.array(pose(k)) for k in('open','point','pinch')}
PALM=[(-.135,-.02),(-.175,.12),(-.195,.30),(-.185,.45),(-.10,.51),(.06,.505),(.175,.43),(.195,.27),(.165,.10),(.125,-.02)]
SC=2;w,h=W//SC,H//SC
def capsule(c,p,q):
    (x1,y1,r1),(x2,y2,r2)=p,q;d=math.hypot(x2-x1,y2-y1)
    c.arc(x1,y1,r1,0,7);c.fill();c.arc(x2,y2,r2,0,7);c.fill()
    if d<1e-3:return
    a=math.atan2(y2-y1,x2-x1);k=math.acos(max(-1,min(1,(r1-r2)/d)))
    c.move_to(x1+r1*math.cos(a+k),y1+r1*math.sin(a+k));c.line_to(x2+r2*math.cos(a+k),y2+r2*math.sin(a+k))
    c.line_to(x2+r2*math.cos(a-k),y2+r2*math.sin(a-k));c.line_to(x1+r1*math.cos(a-k),y1+r1*math.sin(a-k));c.fill()
def hand(F,ax,ay,S,rot,anchor,near,swing=None):
    """near 1=pegada al vidrio, 0=lejos. anchor: punto local que cae en (ax,ay)"""
    S=S*(1+.16*(1-near))/SC;ax/=SC;ay/=SC;a=math.radians(rot);ca,sa=math.cos(a),math.sin(a)
    def T(x,y):
        x-=anchor[0];y-=anchor[1];return ax+S*(x*ca+y*sa),ay+S*(x*sa-y*ca)
    im=np.zeros((h,w),np.uint8);st=(w+3)//4*4;buf=np.zeros((h,st),np.uint8)
    s=C.ImageSurface(C.FORMAT_A8,w,h,buf.data.cast("B"),st);c=C.Context(s)
    pts=[T(*p) for p in PALM];n=len(pts);c.move_to(*[(pts[-1][i]+pts[0][i])/2 for i in(0,1)])
    m=lambda i:[(pts[i%n][k]+pts[(i+1)%n][k])/2 for k in(0,1)]
    c.move_to(*m(-1))
    for i in range(n):
        p0=m(i-1);q=pts[i];p2=m(i);c.curve_to(p0[0]+(q[0]-p0[0])*.8,p0[1]+(q[1]-p0[1])*.8,p2[0]+(q[0]-p2[0])*.8,p2[1]+(q[1]-p2[1])*.8,*p2)
    c.fill()
    for f in F:
        g=[(*T(x,y),r*S) for x,y,r in f]
        for p,q in zip(g,g[1:]):capsule(c,p,q)
    wr=[(0,.06,.142),(.0,-.10,.118),(.01,-.45,.145),(.03,-1.1,.185),(.05,-2.2,.21)]
    g=[(*T(x,y),r*S) for x,y,r in wr]
    for p,q in zip(g,g[1:]):capsule(c,p,q)
    s.flush();im=buf[:,:w].copy()
    k=S*.017;im=cv2.GaussianBlur(im,(0,0),k)                     # une dedos y palma como piel
    im=np.clip((im.astype(np.float32)-127)*(k*.55)+127,0,255).astype(np.uint8)
    key=None
    if swing is not None:
        buf2=np.zeros((h,st),np.uint8);s=C.ImageSurface(C.FORMAT_A8,w,h,buf2.data.cast("B"),st);c=C.Context(s)
        tx,ty=T(-.25,.715);c.translate(tx,ty);c.rotate(swing);u=S
        c.set_line_width(.014*u);c.arc(0,.075*u,.075*u,0,7);c.stroke()
        # llave
        c.save();c.translate(-.01*u,.14*u);c.rotate(.20+swing*.5)
        c.set_fill_rule(C.FILL_RULE_EVEN_ODD)
        c.arc(0,.085*u,.085*u,0,7);c.new_sub_path();c.arc(0,.045*u,.024*u,0,7);c.fill()
        c.rectangle(-.024*u,.15*u,.048*u,.31*u);c.fill()
        for yy,l in((.27,.035),(.325,.05),(.38,.03),(.425,.045)):c.rectangle(.02*u,yy*u,l*u,.03*u);c.fill()
        c.restore()
        # control
        c.save();c.translate(.02*u,.14*u);c.rotate(-.30+swing*.3);X,Y,ww,hh,r=-.075*u,.02*u,.15*u,.27*u,.06*u
        c.arc(X+r,Y+r,r,math.pi,1.5*math.pi);c.arc(X+ww-r,Y+r,r,-math.pi/2,0);c.arc(X+ww-r,Y+hh-r,r,0,math.pi/2);c.arc(X+r,Y+hh-r,r,math.pi/2,math.pi);c.close_path();c.fill()
        c.restore();s.flush();key=buf2[:,:w]
        im=np.maximum(im,key)
    # desenfoque por profundidad: puntas cerca, brazo lejos
    base=1.0+30*(1-near)**1.3
    L=[cv2.GaussianBlur(im,(0,0),base*z) if z<6 else cv2.resize(cv2.GaussianBlur(cv2.resize(im,(w//4,h//4),interpolation=cv2.INTER_AREA),(0,0),base*z/4),(w,h),interpolation=cv2.INTER_LINEAR) for z in(1,3.2,9)]
    yy,xx=GRID;ly=((xx-ax)*sa-(yy-ay)*ca)/S+anchor[1]          # coord a lo largo de la mano
    d=np.clip((.30-ly)/.75,0,1)*2 
    if near<.5:d=d*near*2
    a0=np.clip(1-d,0,1);a2=np.clip(d-1,0,1);a1=1-a0-a2
    o=(L[0]*a0+L[1]*a1+L[2]*a2)/255
    o*=(1-.30*np.clip(d/2,0,1))*(.60+.40*near)
    return cv2.resize(o.astype(np.float32),(W,H),interpolation=cv2.INTER_LINEAR)
GRID=np.mgrid[0:h,0:w].astype(np.float32)
# ---------- textos
def text(lines,maxw=930,gap=1.16,cap=175,cy=None,font='Krona.ttf'):
    im=Image.new('L',(W,H));d=ImageDraw.Draw(im);sz=cap
    while max(d.textlength(l,font=ImageFont.truetype(font,sz)) for l in lines)>maxw:sz-=1
    f=ImageFont.truetype(font,sz);y=cy-sz*gap*(len(lines)-1)/2
    for l in lines:d.text((75,y),l,font=f,fill=255,anchor='lm');y+=sz*gap
    return np.asarray(im,np.float32)/255
T1=text(["YOU","DON'T SEE","THE GUY."],cy=640);T2=text(["YOU","JUST","KNOW HIM."],cy=640)
T3=text(["RIDE","CANCELED?"],cy=560);T4=text(["HANDLED."],cy=560)
lg=np.asarray(Image.open('logo.png').convert('RGBA')).astype(np.float32);LW=930;sc=LW/lg.shape[1];LH=round(lg.shape[0]*sc)
def place(a,x,y):
    o=np.zeros((H,W),np.float32);o[y:y+a.shape[0],x:x+a.shape[1]]=a;return o
isr=(lg[...,0]>150)*lg[...,3]/255;isk=(lg[...,0]<=150)*lg[...,3]/255
fd=isr.copy();fd[:,:1800]=0;idot=isr.copy();idot[:,1800:]=0
rs=lambda a:cv2.resize(a.astype(np.float32),(LW,LH),interpolation=cv2.INTER_AREA)
LX,LY=75,480
LK=place(rs(isk),LX,LY);LD=place(rs(idot),LX,LY)
DX,DY,DR=LX+2104*sc,LY+874*sc,70*sc
CTA=text(['DM "GUY"'],maxw=470,cy=1010)
CT2=Image.new('L',(W,H));mf=ImageFont.truetype('/usr/share/fonts/truetype/google-fonts/ofl/montserrat/Montserrat[wght].ttf',40);mf.set_variation_by_axes([600])
ImageDraw.Draw(CT2).text((77,1085),'iknowaguycancun.com',font=mf,fill=255,anchor='lm');CTA=np.maximum(CTA,np.asarray(CT2,np.float32)/255)
def disc(x,y,r,soft=1.2):
    yy,xx=FG;return np.clip((r-np.hypot(xx-x,yy-y))/soft+.5,0,1)
FG=np.mgrid[0:H,0:W].astype(np.float32)
# ---------- vidrio
rng=np.random.default_rng(4)
yy,xx=FG;lite=np.exp(-(((xx-560)/760)**2+((yy-760)/980)**2))
g=cv2.GaussianBlur(rng.normal(size=(H,W)).astype(np.float32),(0,0),1.1);g/=g.std()
g2=cv2.resize(rng.normal(size=(24,14)).astype(np.float32),(W,H),interpolation=cv2.INTER_CUBIC)
SH=(.80+.20*lite+.008*g2)
BG=CREAM[None,None]*SH[...,None]
TEX=g*2.6
XG=np.arange(W,dtype=np.float32)[None]
# tiempos (90 bpm, 1er golpe .333)
b=lambda n:.333+n*2/3
HIT,SW,KEY,KNOCK,TAP=b(0),b(4),b(8),b(10),b(13)
def frame(i):
    t=i/FPS;wob=lambda a,f,p:a*math.sin(t*f+p);keys=None
    if t<KEY-.35:                                   # palma
        F=P['open'].copy()
        x,y,near,rot=kf(t,[(0,(690,1010,.55,9)),(HIT,(640,1050,1,4)),(HIT+1.5,(640,1056,.99,3)),(SW-.25,(250,1000,.93,-16)),(SW+.45,(880,960,.97,17)),(SW+1.3,(800,1040,.99,8)),(KEY-.95,(790,1050,.98,7)),(KEY-.35,(800,1250,0,4))])
        sp=1+.10*math.exp(-max(0,t-HIT)*9)*(t>HIT)-.05*(t<HIT)
        F[:4,1:,0]=F[:4,:1,0]+(F[:4,1:,0]-F[:4,:1,0])*sp
        for k in range(5):F[k,1:,0]+=wob(.006,2.1,k*1.3)*np.array([.4,.8,1.1])
        m=hand(F,x+wob(4,1.7,0),y+wob(5,1.3,1),1010,rot,(0,.35),near)
        if t>KEY-.6:m*=1-ss(KEY-.6,KEY-.35,t)
    elif t<TAP-.72:                                 # llave, entra desde arriba
        near=kf(t,[(KEY-.35,(0,)),(KEY+.15,(.93,)),(TAP-1.25,(.95,)),(TAP-.78,(0,))])[0]
        y=kf(t,[(KEY-.35,(700,)),(KEY+.15,(905,)),(KNOCK-.12,(890,)),(KNOCK,(925,)),(KNOCK+.25,(905,)),(TAP-1.25,(905,)),(TAP-.78,(700,))])[0]
        sw=.42*math.exp(-(t-KEY+.2)*.9)*math.cos((t-KEY)*6.2)+(t>KNOCK)*.40*math.exp(-(t-KNOCK)*1.5)*math.sin((t-KNOCK)*7.5)
        m=hand(P['pinch'],700+wob(5,1.5,0),y,900,196+wob(1.2,1.4,0),(-.25,.70),near,sw)
        m*=ss(KEY-.35,KEY-.1,t)*(1-ss(TAP-.95,TAP-.75,t))
    else:                                           # dedo que pone el punto rojo
        x,y,near=kf(t,[(TAP-.72,(DX-90,DY+190,0)),(TAP-.14,(DX-30,DY+75,.9)),(TAP,(DX,DY-6,1)),(TAP+.30,(DX,DY-2,1)),(TAP+1.0,(DX-130,DY+380,.35)),(TAP+1.6,(DX-200,DY+760,0)),(DUR-.45,(690,1500,0)),(DUR,(690,1010+0,.55))])
        q=ss(TAP+1.1,TAP+1.8,t);F=P['point']*(1-q)+P['open']*q
        an=np.array([-.165,.90])*(1-q)+np.array([0,.35])*q
        m=hand(F,x,y,900*(1-q)+1010*q,24*(1-q)+9*q,an,near)
        m*=ss(TAP-.72,TAP-.5,t)
        if t>TAP+1.2: m*=1-.75*ss(TAP+1.2,TAP+1.7,t)*(1-ss(DUR-.45,DUR-.05,t))
    # texto
    fog=lambda a,z:cv2.GaussianBlur(a,(0,0),z) if z>.4 else a
    tx=np.zeros((H,W),np.float32);red=np.zeros((H,W),np.float32)
    if t<KEY-.05:
        if t<SW-.3:tx=T1
        elif t>SW+.5:tx=T2
        else:
            c=kf(t,[(SW-.3,(-160,)),(SW+.5,(1240,))])[0];k=np.clip((c-XG)/36+.5,0,1);tx=T2*k+T1*(1-k)
        o=ss(KEY-.6,KEY-.1,t)
        if o>0:tx=fog(tx,26*o)*(1-o)
    elif t<TAP-.62:
        if t<KNOCK:o=1-ss(KEY-.05,KEY+.22,t);tx=fog(T3,20*o)*(1-o)
        else:
            tx=T4;z=1+.05*math.exp(-(t-KNOCK)*13)
            tx=cv2.warpAffine(tx,np.float32([[z,0,75*(1-z)],[0,z,560*(1-z)]]),(W,H))
            o=ss(TAP-1.05,TAP-.68,t)
            if o>0:tx=fog(tx,24*o)*(1-o)
    else:
        o=1-ss(TAP-.62,TAP-.2,t);tx=fog(LK,22*o)*(1-o);red=fog(LD,22*o)*(1-o)
        c=ss(TAP+.62,TAP+.95,t);tx=np.maximum(tx,fog(CTA,14*(1-c))*c)
        if t>=TAP:
            u=t-TAP;r=DR*(1+.35*math.exp(-u*9)*math.cos(u*22));red=np.maximum(red,disc(DX,DY,r))
        e=ss(DUR-.4,DUR,t)
        if e>0:tx=fog(tx,24*e)*(1-e)+T1*e;red=fog(red,24*e)*(1-e)
    # anillo del golpe: el vidrio vibra
    sh=0
    for q,a in((HIT,9),(KNOCK,7),(TAP,5)):
        if t>=q:sh+=a*math.exp(-(t-q)*14)*math.cos((t-q)*75)
    m3=m[...,None];inv=ss(.42,.74,m)[...,None]
    img=BG*(1-m3)+(INK+6)*m3
    halo=cv2.resize(cv2.GaussianBlur(cv2.resize(m,(135,240),interpolation=cv2.INTER_AREA),(0,0),16),(W,H));img*=(1-.13*halo*(1-m))[...,None]
    img=img*(1-tx[...,None])+(INK*(1-inv)+CREAM*inv)*tx[...,None]
    r3=red[...,None];img=img*(1-r3)+RED*r3
    img+=np.roll(TEX,(i*37%H,i*53%W),(0,1))[...,None]*.55+TEX[...,None]*.7
    if abs(sh)>.3:img=cv2.warpAffine(img,np.float32([[1,0,0],[0,1,sh]]),(W,H),borderMode=cv2.BORDER_REFLECT)
    return np.clip(img,0,255).astype(np.uint8)
if __name__=='__main__':
    if sys.argv[1]=='s':
        o=[cv2.resize(frame(int(float(x)*FPS)),(360,640),interpolation=cv2.INTER_AREA) for x in sys.argv[2:]]
        k=6;o+= [o[0]*0]*(-len(o)%k);Image.fromarray(np.vstack([np.hstack(o[j:j+k]) for j in range(0,len(o),k)])).save('s.jpg',quality=90)
    else:
        cv2.setNumThreads(1);a,e=int(sys.argv[2]),int(sys.argv[3]);out=sys.argv[4]
        p=subprocess.Popen(f'ffmpeg -v error -y -f rawvideo -pix_fmt rgb24 -s {W}x{H} -r {FPS} -i - -c:v libx264 -crf 17 -preset veryfast -pix_fmt yuv420p {out}',shell=True,stdin=subprocess.PIPE)
        for i in range(a,min(e,N)):p.stdin.write(frame(i).tobytes())
        p.stdin.close();sys.exit(p.wait())
