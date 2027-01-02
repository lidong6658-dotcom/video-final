from lib import *
# cities: key,name,era text,file,base y,depth m, light band
C=[('A06_modern',0,0,'今天'),('A05_qing',980,3,'清 · 开封'),('A04_ming',1760,5.5,'明 · 开封'),('A02_jin',2540,6,'金 · 汴京'),('A03_song',3480,9,'北宋 · 东京'),('A01_tang',4300,11,'唐 · 汴州'),(None,5200,13,'战国 · 大梁')]
WW=2400;Y0=900;WH=6500  # world y0 offset for ground level
BASE=[c[1]+Y0 for c in C];DEP=['地面','约 3 米','5～6 米','约 6 米','8～10 米','10～12 米','12～14 米']
F='/home/claude/film/world.npy'
def tile(m,w,h):
    a=np.concatenate([m,m[:,::-1]],1);a=np.concatenate([a,a[::-1]],0);ry=h//a.shape[0]+1;rx=w//a.shape[1]+1;return np.tile(a,(ry,rx,1))[:h,:w]
def build():
    sand=tile(cv2.imread(I+'D01_sand.png')[:,:,:3],WW,WH).astype(np.float32);cul=tile(cv2.imread(I+'D02_culture.png')[:,:,:3],WW,WH).astype(np.float32)
    dep=np.linspace(1.,.62,WH)[:,None,None];w=sand*dep
    rs=np.random.RandomState(5);xs=np.arange(WW)
    def wavy(a,k):return a*(np.sin(xs*.004+k)+.5*np.sin(xs*.011+k*2)+.25*np.sin(xs*.027+k*3))
    yy=np.arange(WH)[:,None]
    sky=np.array([225,232,236],np.float32)
    m=np.clip((Y0+0-yy)/2.,0,1)[...,None];g=np.clip((Y0-yy)/900,0,1)[...,None];w=w*(1-m)+m*(sky*(1-g)+np.array([214,196,164],np.float32)*g)
    out=w
    for k,(fn,_,d,_) in enumerate(C):
        b=BASE[k]
        if k>0:
            top=b-(610 if fn else 560)+wavy(16,k);cav=(1/(1+np.exp(-(yy-top)/14.)))*(yy<b)
            par=np.array([186,212,232],np.float32)*(.97-.05*k);tx=(sand/sand.mean()-1)*18
            out=out*(1-cav[...,None])+(par+tx)*cav[...,None]
        t=b+(150 if k else 70)+wavy(14,k+9);cu=(yy>=b)*(1/(1+np.exp((yy-t)/5.)))
        out=out*(1-cu[...,None])+cul*(.95-.05*k)*cu[...,None]
        out[b-3:b+4]*=.55
        if fn:
            s=cv2.imread(I+fn+'.png',-1);A=s[...,3]>40;ys=np.where(A.any(1))[0];s=s[ys[0]:ys[-1]+1];s=cv2.resize(s,None,fx=1.0,fy=1.0)
            wd=s.shape[1];x=(WW-wd)//2;hh=s.shape[0]
            for xx,fl in((x-wd,1),(x+wd,1),(x,0)):
                q=s[:,::-1] if fl else s;a0=max(0,xx);a1=min(WW,xx+wd);qq=q[:,a0-xx:a1-xx].astype(np.float32);al=qq[...,3:]/255;r=out[b-hh:b,a0:a1];r[:]=r*(1-al)+qq[...,:3]*al
    np.save(F,np.clip(out,0,255).astype(np.uint8))
if not os.path.exists(F):build()
_L=None
def pyrw():
    global _L
    if _L is None:
        _L=[np.load(F)]
        for _ in range(3):_L.append(cv2.resize(_L[-1],None,fx=.5,fy=.5,interpolation=cv2.INTER_AREA))
    return _L
LIFT={0:28,1:70,2:78,3:100,4:104,5:20}
ROLE={0:('modm','modw'),1:('man','woman','porter','farmer'),2:('man','woman','porter','scholar'),3:('man','woman','porter'),4:('man','woman','scholar','porter','farmer'),5:('man','woman','porter','farmer')}
def world(cy,z,t,lit,axis=0.,labels=True,cx=WW/2,dash=0.,hud=1.,ppl=1.):
    "cy: world y (0=ground) at centre. lit: list of 7 floats"
    cyw=cy+Y0;f=cam(pyrw(),cx,cyw,z,bv=(70,110,140),border=cv2.BORDER_REFLECT)
    ys=(np.arange(H)-H/2)/z+cyw
    K=[0]+[b-560 for b in BASE[1:]]+[WH];g=np.zeros(H,np.float32)
    for k,b in enumerate(BASE):
        a=0 if k==0 else (BASE[k-1]+160+b-620)/2;e=(BASE[k+1]-620+b+160)/2 if k<6 else WH+3000
        w=1/(1+np.exp(-(ys-a)/45))*1/(1+np.exp((ys-e)/45));g+=w*lit[k]
    g=.33+.67*np.clip(g,0,1)
    f=(f*g[:,None,None]).astype(np.uint8)
    sx=lambda x:(x-cx)*z+W/2;sy=lambda y:(y+Y0-cyw)*z+H/2
    for k in range(6):
        y=sy(C[k][1])
        if ppl>0 and -50<y<H+160 and lit[k]>.05 and z>.35:
            h=(96 if k else 100)*z;crowd(f,t,16 if k else 12,y-LIFT[k]*z,x0=-80,x1=W+80,h=h,seed=k+20,roles=ROLE[k],dy=20*z,tint=.4+.6*lit[k] if lit[k]<.98 else None)
    if dash>0:
        y=sy(5200);o=f.copy();P=[(-820,0),(-820,-250),(-600,-250),(-600,-330),(-470,-330),(-470,-250),(-130,-250),(-130,-400),(130,-400),(130,-250),(470,-250),(470,-330),(600,-330),(600,-250),(820,-250),(820,0)]
        Q=[(sx(WW/2+a),y+b*z) for a,b in P];gate=[(sx(WW/2-60),y),(sx(WW/2-60),y-150*z),(sx(WW/2+60),y-150*z),(sx(WW/2+60),y)]
        for S_ in(Q,gate):
            S_=np.array(S_)
            for a,b in zip(S_,S_[1:]):
                L=np.hypot(*(b-a));n=max(1,int(L/26))
                for i in range(n):
                    u=(i+(t*.6)%1*.0)/n;v=(i+.55)/n;cv2.line(o,tuple(np.int32(a+(b-a)*u)),tuple(np.int32(a+(b-a)*v)),(96,206,255),max(2,int(5*z)),cv2.LINE_AA)
        gl=cv2.GaussianBlur(cv2.subtract(o,f),(0,0),9);o=cv2.addWeighted(o,1,gl,1.4,0);f=mix(f,o,dash*(.72+.28*math.sin(t*3)))
    if axis>0:
        a,b=sy(0),lerp(sy(0),sy(3480),min(axis,1));f=glow(f,[(sx(WW/2),a-40*z),(sx(WW/2),b)],GOLD,7,1.)
    if hud>0:
        x=150;o=f.copy();cv2.line(o,(x,-5),(x,H+5),(240,246,255),4,cv2.LINE_AA)
        for i in range(0,29):
            d=i/2;yw=np.interp(d,[c[2] for c in C],[c[1] for c in C]) if d<=13 else 5200+(d-13)*450;y=int(sy(yw));
            if 0<=y<H:cv2.line(o,(x,y),(x+(34 if i%2==0 else 18),y),(240,246,255),3,cv2.LINE_AA)
        f=mix(f,o,.85*hud)
        for k in range(1,7):
            y=sy(C[k][1])
            if -200<y<H+500 and lit[k]>.05:
                a=hud*lit[k];yt=y-440*z
                f=over(f,text(C[k][3],64,CREAM,stroke=5,sc=INK),205,yt-46,a);f=over(f,text(DEP[k],46,GOLD,SANS,stroke=5,sc=INK),205,yt+40,a)
    return f
