import cv2,numpy as np,math,json,os,functools,random
from PIL import Image,ImageDraw,ImageFont
cv2.setNumThreads(1)
W,H=1920,1080
I='/home/claude/mat/i/';R='/home/claude/mat/real/u/files/';G='/home/claude/geo/seq/';S='/home/claude/film/seq/'
SERIF='/usr/share/fonts/opentype/noto/NotoSerifCJK-Bold.ttc';SANS='/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc'
if not os.path.exists(SANS): SANS='/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc'
@functools.lru_cache(None)
def font(p,s): return ImageFont.truetype(p,s,index=2 if p.endswith("ttc") else 0)
clamp=lambda x,a=0.,b=1.:max(a,min(b,x))
def ss(x,a=0.,b=1.):
    x=clamp((x-a)/(b-a));return x*x*(3-2*x)
def lerp(a,b,t):return a+(b-a)*t
def keys(t,K):
    if t<=K[0][0]:return K[0][1]
    for (a,x),(b,y) in zip(K,K[1:]):
        if t<b:return lerp(x,y,ss(t,a,b))
    return K[-1][1]
@functools.lru_cache(40)
def pyr(p):
    m=cv2.imread(p,cv2.IMREAD_UNCHANGED);assert m is not None,p
    if m.ndim==3 and m.shape[2]==4 and m[...,3].min()==255:m=m[...,:3]
    q=4200/max(m.shape[:2])
    if q<1 and 'R15' not in p and 'R17_01' not in p: m=cv2.resize(m,None,fx=q,fy=q,interpolation=cv2.INTER_AREA)
    L=[m]
    while min(L[-1].shape[:2])>300:L.append(cv2.resize(L[-1],None,fx=.5,fy=.5,interpolation=cv2.INTER_AREA))
    return L
def cam(L,cx,cy,scale,rot=0,bv=(0,0,0),size=(W,H),border=cv2.BORDER_CONSTANT):
    "L pyramid; (cx,cy) source px at frame centre; scale = out px / src px"
    k=0
    while k+1<len(L) and scale*2**(k+1)<=1.05:k+=1
    f=2**k;s=scale*f
    c,n=math.cos(rot)*s,math.sin(rot)*s
    X,Y=cx/f,cy/f
    M=np.float32([[c,-n,size[0]/2-c*X+n*Y],[n,c,size[1]/2-n*X-c*Y]])
    return cv2.warpAffine(L[k],M,size,flags=cv2.INTER_LINEAR,borderMode=border,borderValue=bv)
def kb(p,t,a,b,rot=0):
    "ken burns: a/b=(u,v,zoom) in relative coords; zoom 1 = cover"
    L=pyr(p) if isinstance(p,str) else p;h,w=L[0].shape[:2];cov=max(W/w,H/h);e=ss(t)*.6+t*.4
    z=lerp(a[2],b[2],e)*cov;u=lerp(a[0],b[0],e)*w;v=lerp(a[1],b[1],e)*h
    hw,hh=W/2/z,H/2/z;u=clamp(u,hw,w-hw) if w>2*hw else w/2;v=clamp(v,hh,h-hh) if h>2*hh else h/2
    m=cam(L,u,v,z);return m[...,:3].copy()
def over(f,s,x,y,a=1.):
    "paste BGRA s with top-left x,y (ints)"
    x=int(round(x));y=int(round(y));h,w=s.shape[:2];x0,y0,x1,y1=max(x,0),max(y,0),min(x+w,f.shape[1]),min(y+h,f.shape[0])
    if x0>=x1 or y0>=y1 or a<=0:return f
    q=s[y0-y:y1-y,x0-x:x1-x];r=f[y0:y1,x0:x1];al=q[...,3:4].astype(np.float32)*(a/255.)
    r[:]=(r*(1-al)+q[...,:3]*al+.5).astype(np.uint8);return f
def spr(f,s,x,y,scale=1.,a=1.,rot=0.,anc=(.5,1.),flip=False,shear=0.):
    "sprite with anchor placed at x,y"
    h,w=s.shape[:2]
    if flip:s=s[:,::-1]
    c,n=math.cos(rot)*scale,math.sin(rot)*scale;ax,ay=anc[0]*w,anc[1]*h
    P=np.array([[0,0],[w,0],[0,h],[w,h]],float)-[ax,ay];A=np.array([[c,-n+shear*scale*-1],[n,c]]);Q=P@A.T+[x,y]
    x0,y0=np.floor(Q.min(0)-1).astype(int);x1,y1=np.ceil(Q.max(0)+1).astype(int);x0=max(x0,0);y0=max(y0,0);x1=min(x1,f.shape[1]);y1=min(y1,f.shape[0])
    if x0>=x1 or y0>=y1:return f
    t=np.array([x,y])-A@np.array([ax,ay])-[x0,y0];M=np.float32([[A[0,0],A[0,1],t[0]],[A[1,0],A[1,1],t[1]]])
    src=s
    if scale<.55:
        src=cv2.resize(s,None,fx=.5,fy=.5,interpolation=cv2.INTER_AREA);M[:,:2]*=2
    o=cv2.warpAffine(src,M,(int(x1-x0),int(y1-y0)),flags=cv2.INTER_LINEAR,borderValue=(0,0,0,0));return over(f,o,x0,y0,a)
def fitcov(L,flip=False):return L
@functools.lru_cache(600)
def text(s,size,col=(255,255,255),fnt=SERIF,stroke=0,sc=(20,14,8),shadow=0,sp=0):
    F=font(fnt,size);x=0;pad=stroke+shadow*2+6;ws=[F.getlength(c)+sp for c in s] if sp else [F.getlength(s)]
    w=int(sum(ws))+2*pad;h=int(size*1.45)+2*pad;im=Image.new('RGBA',(w,h),(0,0,0,0));d=ImageDraw.Draw(im)
    def dr(d,c,st,scc,dy=0):
        x=pad
        if sp:
            for ch,wi in zip(s,ws): d.text((x,pad+dy),ch,font=F,fill=c,stroke_width=st,stroke_fill=scc);x+=wi
        else: d.text((x,pad+dy),s,font=F,fill=c,stroke_width=st,stroke_fill=scc)
    if shadow:
        sh=Image.new('RGBA',(w,h),(0,0,0,0));dr(ImageDraw.Draw(sh),(0,0,0,210),stroke,(0,0,0,210),shadow//2)
        a=np.array(sh);a[...,3]=cv2.GaussianBlur(a[...,3],(0,0),shadow*.7);im=Image.fromarray(a);d=ImageDraw.Draw(im);
        lay=Image.new('RGBA',(w,h),(0,0,0,0));dr(ImageDraw.Draw(lay),col+(255,),stroke,sc+(255,));im=Image.alpha_composite(im,lay)
    else: dr(d,col+(255,),stroke,sc+(255,))
    a=np.array(im);return a[...,[2,1,0,3]].copy()
def ctext(f,s,cx,cy,size,a=1.,scale=1.,**k):
    T=text(s,size,**k)
    if abs(scale-1)<.004:return over(f,T,cx-T.shape[1]/2,cy-T.shape[0]/2,a)
    return spr(f,T,cx,cy,scale,a,anc=(.5,.5))
GOLD=(255,214,120);RED=(214,70,48);INK=(60,38,22);CREAM=(255,246,226)
def grade(f,sat=1.0,gam=1.0,warm=0.):
    if sat!=1:
        g=cv2.cvtColor(f,cv2.COLOR_BGR2GRAY)[...,None].astype(np.float32);f=np.clip(g+(f-g)*sat,0,255).astype(np.uint8)
    b=np.arange(256)/255.;lut=np.stack([np.clip((b**gam)*(1-warm),0,1),b**gam,np.clip((b**gam)*(1+warm*.5),0,1)],-1)*255
    return cv2.LUT(f,lut.astype(np.uint8).reshape(256,1,3))
_v=None
def vig(f,k=.35):
    global _v
    if _v is None:
        y,x=np.mgrid[0:H,0:W].astype(np.float32);r=((x/W-.5)**2*1.1+(y/H-.5)**2*1.2);_v=np.clip(r*2.2,0,1)[...,None]
    return (f*(1-k*_v)).astype(np.uint8)
def dim(f,k):return cv2.convertScaleAbs(f,alpha=k)
def mix(a,b,t):return cv2.addWeighted(a,1-t,b,t,0)
def seqf(d,i,base=G):
    fs=_ls(d,base);i=int(clamp(i,0,len(fs)-1));return cv2.imread(base+d+'/'+fs[i])
@functools.lru_cache(None)
def _ls(d,base):return sorted(os.listdir(base+d))
def ge(k,i,credit=True):
    f=grade(seqf(k,i),1.12,.84);return f
def poly(f,P,col,w,a=1.,closed=False):
    o=f.copy();cv2.polylines(o,[np.round(np.array(P)*8).astype(np.int32)],closed,col[::-1],w,cv2.LINE_AA,3);return mix(f,o,a) if a<1 else o
def glow(f,P,col,w,a=1.,closed=False):
    m=np.zeros((H//2,W//2,3),np.uint8);cv2.polylines(m,[np.round(np.array(P)*4).astype(np.int32)],closed,col[::-1],max(2,w),cv2.LINE_AA,3)
    m=cv2.GaussianBlur(m,(0,0),7);m=cv2.resize(m,(W,H));f=cv2.addWeighted(f,1,m,1.5*a,0);return poly(f,P,col,w,a,closed)
def cut(P,t):
    P=np.array(P,float);d=np.r_[0,np.cumsum(np.hypot(*np.diff(P,axis=0).T))];L=d[-1]*clamp(t);n=np.searchsorted(d,L)
    if n>=len(P):return P
    if n==0:return P[:1].repeat(2,0)
    u=(L-d[n-1])/max(d[n]-d[n-1],1e-6);return np.vstack([P[:n],P[n-1]+(P[n]-P[n-1])*u])
def smooth(P,n=12):
    P=np.array(P,float);Q=np.vstack([2*P[0]-P[1],P,2*P[-1]-P[-2]]);o=[]
    for a,b,c,d in zip(Q,Q[1:],Q[2:],Q[3:]):
        for u in np.linspace(0,1,n,endpoint=False): o.append(.5*(2*b+(c-a)*u+(2*a-5*b+4*c-d)*u*u+(-a+3*b-3*c+d)*u**3))
    return np.array(o+[P[-1]])
# ---- water
_tex=None
def water(f,y,t,x0=0,x1=W,y1=H,a=.9,col=(176,132,74),amp=7,flow=60):
    "muddy water, top line y (scalar)"
    global _tex
    if _tex is None:
        r=np.random.RandomState(3);n=r.rand(1100,2600).astype(np.float32);n=cv2.GaussianBlur(n,(0,0),sigmaX=42,sigmaY=3.2);n=(n-n.mean())/n.std();_tex=n
    x0,x1,y1=int(x0),int(x1),int(min(y1,H));yt=int(max(0,y-amp*2.5))
    if yt>=y1 or x1<=x0:return f
    xs=np.arange(x0,x1);top=y+amp*(np.sin(xs*.013+t*2.3)+.5*np.sin(xs*.031-t*3.1)+.3*np.sin(xs*.071+t*4.7))
    ys=np.arange(yt,y1)[:,None];al=np.clip(ys-top[None],0,1)*a
    off=int(t*flow)%600;off2=int(t*flow*.55)%600;n=_tex[(ys[:,0]-yt)%1100][:,off:off+(x1-x0)]*.6+_tex[(ys[:,0]-yt+300)%1100][:,600-off2:600-off2+(x1-x0)]*.6
    dep=np.clip((ys-top[None])/500,0,1);br=1+.10*n-.28*dep
    c=np.array(col[::-1],np.float32);w=c*br[...,None];foam=np.clip(1-np.abs(ys-top[None]-3)/5,0,1)[...,None]*.6+np.clip(n-1.3,0,1)[...,None]*.35
    w=w+(np.array([205,232,245],np.float32)-w)*np.clip(foam,0,1);r=f[yt:y1,x0:x1];r[:]=np.clip(r*(1-al[...,None])+w*al[...,None],0,255).astype(np.uint8);return f
def rain(f,t,n=420,a=.35,seed=1):
    r=np.random.RandomState(int(t*30)*7+seed);o=f.copy();X=r.rand(n)*(W+300);Y=r.rand(n)*H;L=r.rand(n)*50+30
    for x,y,l in zip(X,Y,L):cv2.line(o,(int(x),int(y)),(int(x-l*.28),int(y+l)),(235,225,215),1,cv2.LINE_AA)
    return mix(f,o,a)
# ---- people
def _person(role,c,ph,seed):
    K=4;w,h=80*K,130*K;im=Image.new('RGBA',(w,h),(0,0,0,0));d=ImageDraw.Draw(im);ink=(58,36,22,255);r=random.Random(seed)
    p=ph/12*2*math.pi;sw=math.sin(p);bob=abs(math.cos(p))*2.2;cx=40;hip=78-bob;sh=44-bob;gr=122
    P=lambda *q:[(x*K,y*K) for x,y in q];lw=int(1.7*K)
    skin=(228,184,146,255);dark=tuple(int(v*.72) for v in c)+(255,);c=c+(255,);mod=role.startswith('mod')
    def limb(a,b,cc,col,wd):
        d.line(P(a,b,cc),fill=ink,width=int((wd+2.4)*K),joint='curve');d.line(P(a,b,cc),fill=col,width=int(wd*K),joint='curve')
        for q in(b,cc):d.ellipse([(q[0]-wd/2)*K,(q[1]-wd/2)*K,(q[0]+wd/2)*K,(q[1]+wd/2)*K],fill=col)
    def leg(s,col):
        a=s*.42;fx=cx+math.sin(a)*42;lift=max(0,math.cos(p if s==sw else p+math.pi))*7
        kx=cx+math.sin(a+.16)*21;limb((cx,hip),(kx,hip+20),(fx-1,gr-3-lift),col,6.5);d.ellipse([(fx-5)*K,(gr-6-lift)*K,(fx+8)*K,(gr+1-lift)*K],fill=ink)
    def arm(s,col):
        a=s*.55;ex=cx+math.sin(a)*15;ey=sh+8+15;limb((cx,sh+6),(ex,ey),(ex+math.sin(a+.5)*13+2,ey+11),col,5.5);hx,hy=ex+math.sin(a+.5)*13+3,ey+13;d.ellipse([(hx-3)*K,(hy-3)*K,(hx+3)*K,(hy+3)*K],fill=skin,outline=ink)
    legc=(74,76,92,255) if mod else (150,120,88,255)
    arm(-sw,dark);leg(-sw,tuple(int(v*.8) for v in legc[:3])+(255,));leg(sw,legc)
    sk=16 if role in('woman','scholar') else 9;bt=112-bob if role in('woman','scholar') else 92-bob
    if mod:bt=82-bob;sk=1
    body=P((cx-9,sh+2),(cx+9,sh+2),(cx+10,hip-8),(cx+11+sk*.55+sw*2,bt),(cx-11-sk*.55+sw*2,bt),(cx-10,hip-8));d.polygon(body,fill=c);d.line(body+[body[0]],fill=ink,width=lw,joint='curve')
    if not mod:d.line(P((cx-10,hip-10),(cx+10,hip-10)),fill=(150,58,40,255),width=int(3.4*K));d.line(P((cx+4,sh+2),(cx-4,sh+15)),fill=(240,226,200,255),width=int(2*K))
    hy=sh-9;d.ellipse([(cx-7.5)*K,(hy-9)*K,(cx+9)*K,(hy+8)*K],fill=skin,outline=ink,width=lw)
    if role in('man','porter'):d.pieslice([(cx-9)*K,(hy-11)*K,(cx+9)*K,(hy+7)*K],175,350,fill=(44,32,28,255));d.ellipse([(cx-4)*K,(hy-17)*K,(cx+4)*K,(hy-9)*K],fill=(44,32,28,255))
    if role=='woman':d.pieslice([(cx-10)*K,(hy-11)*K,(cx+9)*K,(hy+9)*K],150,340,fill=(38,28,26,255));d.ellipse([(cx-9)*K,(hy-18)*K,(cx+3)*K,(hy-6)*K],fill=(38,28,26,255))
    if role=='scholar':d.polygon(P((cx-9,hy-4),(cx-8,hy-17),(cx+8,hy-17),(cx+9,hy-4)),fill=(36,34,40,255),outline=ink)
    if role=='farmer':d.polygon(P((cx-17,hy-3),(cx+1,hy-17),(cx+18,hy-3)),fill=(214,178,108,255),outline=ink)
    if role=='soldier':d.pieslice([(cx-10)*K,(hy-13)*K,(cx+10)*K,(hy+9)*K],180,360,fill=(120,112,108,255),outline=ink);d.line(P((cx,hy-13),(cx,hy-22)),fill=(190,50,36,255),width=3*K)
    if mod:d.pieslice([(cx-9)*K,(hy-11)*K,(cx+9)*K,(hy+8)*K],165,350,fill=(40,32,30,255))
    if role=='porter':
        y=sh+1;d.line(P((cx-33,y+3),(cx-15,y-1),(cx+15,y-1),(cx+33,y+3)),fill=ink,width=int(3.4*K),joint='curve');s2=math.sin(p*2)*1.5
        for sx in(-31,31):
            d.line(P((cx+sx,y+3),(cx+sx-6,y+30+s2)),fill=ink,width=K);d.line(P((cx+sx,y+3),(cx+sx+6,y+30+s2)),fill=ink,width=K);d.pieslice([(cx+sx-9)*K,(y+18+s2)*K,(cx+sx+9)*K,(y+42+s2)*K],0,180,fill=(196,150,84,255),outline=ink)
    arm(sw,c)
    if role=='soldier':
        hx=cx+15;d.line(P((hx,8),(hx,118)),fill=ink,width=int(2.4*K));d.polygon(P((hx-3,12),(hx,0),(hx+3,12)),fill=(210,212,216,255),outline=ink)
    a=np.array(im.resize((160,260),Image.LANCZOS));return a[...,[2,1,0,3]].copy()
PAL=[(186,92,64),(92,120,132),(196,150,86),(118,132,92),(150,110,130),(214,190,150),(88,92,120),(168,70,56),(110,150,146)]
@functools.lru_cache(4000)
def person(role,ci,ph):return _person(role,PAL[ci%len(PAL)],ph,ci)
def crowd(f,t,n,y,x0=-60,x1=W+60,h=70,seed=0,roles=('man','woman','scholar','porter','farmer'),dirn=0,speed=1.,dy=26,tint=None,cont=True):
    r=random.Random(seed);P=[]
    for i in range(n):
        d=dirn or r.choice((-1,1));v=(38+r.random()*26)*h/70*speed;L=x1-x0;x=r.random()*L;yy=r.random()*dy;ro=r.choice(roles);c=r.randrange(9);p0=r.random()*12
        X=(x+d*v*t)%L+x0;P.append((yy,X,d,ro,c,p0,v,.92+.16*r.random()))
    for yy,X,d,ro,c,p0,v,hs in sorted(P):
        ph=int(p0+t*12*v/(h*1.05))%12;s=person(ro,c,ph)
        if tint is not None:s=s.copy();s[...,:3]=(s[...,:3]*tint).astype(np.uint8)
        spr(f,s,X,y+yy,h*hs/245,flip=d<0,anc=(.5,.95))
    return f
def parts(p,minarea=1500,dil=5):
    m=cv2.imread(p,cv2.IMREAD_UNCHANGED);a=(m[...,3]>50).astype(np.uint8);b=cv2.dilate(a,np.ones((dil,dil),np.uint8));n,lab,st,_=cv2.connectedComponentsWithStats(b);o=[]
    for i in range(1,n):
        x,y,w,h,ar=st[i]
        if ar<minarea:continue
        q=m[y:y+h,x:x+w].copy();q[...,3]=np.where(lab[y:y+h,x:x+w]==i,q[...,3],0);o.append((y//330,x,q))
    return [q for *_,q in sorted(o,key=lambda z:(z[0],z[1]))]
@functools.lru_cache(None)
def P_(name):return parts(I+name+'.png')
