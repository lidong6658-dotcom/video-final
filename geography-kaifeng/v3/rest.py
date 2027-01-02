from film3 import *
from film3 import _V2,_V,_xx,_yy
import film2 as F2
from film2 import ge2
GM.SB=[]
q=ST.MS();q.ox,q.oy,q.st,q.sh=[float(v) for v in np.load(G_+'gkf_m.npy')];q.h=np.ascontiguousarray(np.load(G_+'gkf_h.npy'));q.n='gold';q.T=[np.asarray(np.load(G_+f'gkf_mip{k}.npy',mmap_mode='r')) for k in range(5)];ST.SET['gkf']=q
q=ST.MS();q.ox,q.oy,q.st,q.sh=[float(v) for v in np.load(G_+'gkc_m.npy')];q.h=np.ascontiguousarray(np.load(G_+'gkc_h.npy'));q.n='gold';q.T=[np.asarray(np.load(G_+f'gkc_mip{k}.npy',mmap_mode='r')) for k in range(5)];ST.SET['gkc']=q
RD='/home/claude/mat/real/u/files/';KFD='/home/claude/kaifeng_film/in/'
U=lambda T,a,b:min(1.,max(0.,(T-a)/(b-a)))
fin=lambda f:(f*_V2).clip(0,255).astype(np.uint8)
u8=lambda f:f if f.dtype==np.uint8 else np.clip(f,0,255).astype(np.uint8)
def clp(v,T,t0,s0=0.,rate=1.25):return fin(clip(v,(T-t0)+s0/rate,rate))
# ---- moving water on stills
WAT={'G08_river_above_v2':([(0,.44),(.10,.31),(.20,.255),(.29,.215),(.33,.20),(.45,.205),(.44,.23),(.36,.30),(.24,.40),(.12,.53),(0,.66)],[(.05,.55,.16,-.14),(.2,.35,.10,-.07),(.33,.25,.06,-.02)]),
 'G09_breach_v2':([(0,.80),(.36,.83),(.42,.58),(.40,.42),(.20,.26),(.45,.20),(.55,.10),(.60,.25),(.84,.30),(.64,.44),(.58,.58),(.64,.72),(.86,.80),(1,.82),(1,1),(0,1)],[(.5,.95,0,-.16),(.1,.92,.16,-.04),(.9,.92,-.16,-.04),(.5,.6,0,-.22),(.5,.35,0,-.10),(.35,.28,-.08,-.03),(.65,.3,.08,-.03)]),
 'G15_gorge_exit':([(1,.96),(.80,1),(.70,1),(.62,.80),(.40,.72),(.38,.58),(.42,.44),(.30,.36),(.22,.31),(.45,.20),(.58,.19),(.66,.32),(.60,.44),(.50,.56),(.60,.62)],[(.8,.95,-.14,-.08),(.5,.72,-.08,-.12),(.45,.5,.02,-.10),(.4,.33,.06,-.05),(.5,.25,.04,-.02)]),
 'G10_city_bowl':([(0,.40),(.5,.44),(1,.40),(1,.52),(.55,.60),(.53,.74),(.47,.74),(.45,.60),(0,.50)],[(.2,.46,.05,.0),(.8,.46,-.05,0),(.5,.6,.0,.03)]),
 'G17_daliang':([(.47,.56),(.53,.56),(.63,.78),(.38,.80)],[(.5,.6,0,-.03),(.5,.75,0,-.04)]),
 'G08_river_above':(F3.WATER,[(.45,1.0,-.10,-.22),(.38,.7,-.10,-.18),(.30,.45,-.05,-.11),(.28,.28,.02,-.06),(.36,.15,.06,-.03),(.44,.10,.04,-.01)])}
_fl={}
def flow2(n,im,t):
    h,w=im.shape[:2]
    if n not in _fl:
        P,q=WAT[n];y,x=np.mgrid[0:h,0:w].astype(np.float32);x/=w;y/=h;vx=vy=ws=0
        for a,b,c,d in q:k=np.exp(-((x-a)**2+(y-b)**2)/.02)+1e-9;vx=vx+k*c;vy=vy+k*d;ws=ws+k
        m=np.zeros((h,w),np.float32);cv2.fillPoly(m,[(np.array(P)*[w,h]).astype(np.int32)],1.);m=cv2.GaussianBlur(m,(0,0),w/260);_fl[n]=(x*w,y*h,(-vx/ws*w*.5*m).astype(np.float32),(-vy/ws*w*.5*m).astype(np.float32),m)
    x,y,vx,vy,m=_fl[n];L=.6;o=0
    for k in(0,.5):p=(t/L+k)%1;a=1-abs(2*p-1);o=o+a*cv2.remap(im,x+vx*(p-.5)*L,y+vy*(p-.5)*L,cv2.INTER_LINEAR,borderMode=cv2.BORDER_REFLECT).astype(np.float32)
    return (im*(1-m[...,None])+o*m[...,None]).clip(0,255).astype(np.uint8)
def fl3(n,u,a,b,T=None):
    P=F3.pic(n)
    if T is not None and n in WAT:P=(flow2(n,P[0],T),)+P[1:]
    return F3.warp(*P,*[lerp(x,y,u) for x,y in zip(a,b)],W,H)
# ---- words
def title(f,s,sub,T,t0,t1,x=96,y=96,z=104,sl=None):
    a=win(T,t0,t1,.3,.3)
    if a<=0:return f
    B=memo(('tt',s,z),lambda:brush(s,z))
    def pl():
        m=np.zeros((H//8,W//8),np.float32);cv2.ellipse(m,(int((x+B.shape[1]/2)/8),int((y+70)/8)),(int(B.shape[1]*.6/8),15),0,0,360,1.,-1);return cv2.resize(cv2.GaussianBlur(m,(0,0),9),(W,H))[...,None]
    f=(f*(1-.5*a*memo(('tp',s,x,y),pl))).astype(np.uint8);w=max(2,int(B.shape[1]*ss(T,t0,t0+.5)));f=over(f,B[:,:w],x-24,y-24,a)
    if sub:f=over(f,memo(('ts',sub),lambda:text(sub,38,(250,228,180),SERIF,stroke=4,sc=(18,22,22),sp=6)),x+4,y+B.shape[0]-50,a*ss(T,t0+.2,t0+.5))
    return f
DEP=[('清',3,3),('明',5,6),('金',6,6.4),('北宋',8,10),('唐',10,12),('战国',12,14)]
def gauge(f,T,d,a=1.,act=-1):
    "depth ruler on the right edge, 0-14 m"
    if a<=0:return f
    x=1776;y0,y1=150,850;Y=lambda m:y0+(y1-y0)*m/14;o=f.copy();cv2.rectangle(o,(x-150,y0-64),(W,y1+34),(14,20,22),-1);f=mix(f,o,.50*a);o=f.copy();g=G0[::-1];cv2.line(o,(x,y0),(x,y1),g,3,cv2.LINE_AA)
    for m in range(15):cv2.line(o,(x,int(Y(m))),(x+(22 if m%2==0 else 12),int(Y(m))),g,2,cv2.LINE_AA)
    for k,(n,m0,m1) in enumerate(DEP):
        on=k==act;cv2.rectangle(o,(x-16,int(Y(m0))-3),(x-5,int(max(Y(m1),Y(m0)+5))),(60,110,240) if on else (70,120,160),-1,cv2.LINE_AA)
    y=int(Y(d));cv2.fillPoly(o,[np.int32([(x+30,y),(x+54,y-13),(x+54,y+13)])],CINN[::-1],cv2.LINE_AA);cv2.line(o,(x-18,y),(x+30,y),CINN[::-1],3,cv2.LINE_AA);f=mix(f,o,a)
    for m in range(0,15,2):f=over(f,memo(('gm',m),lambda:text(f'{m}',24,(240,220,170),SANS,stroke=3,sc=(16,20,20))),x+62,Y(m)-17,a)
    f=over(f,memo('gmt',lambda:text('深度（米）',24,(240,220,170),SANS,stroke=3,sc=(16,20,20))),x-66,y0-58,a)
    for k,(n,m0,m1) in enumerate(DEP):on=k==act;S=memo(('gn',n,on),lambda:text(n,32 if on else 25,(255,236,190) if on else (196,178,140),SERIF,stroke=3,sc=(16,20,20)));f=over(f,S,x-26-S.shape[1],Y((m0+m1)/2)-S.shape[0]/2+(0 if n!='金' else 12)-(6 if n=='明' else 0),a)
    return f
def scroll(fa,fb,u,band=700,off=900):
    "fall from one layer to the next through a band of earth"
    if u<=0:return fa
    if u>=1:return fb
    e=u*u*(3-2*u);tot=H+band;y=int(e*tot);S=soilS()[off:off+band];A=np.concatenate([fa,S,fb],0)[y:y+H];v=int(60*math.sin(math.pi*u));return cv2.blur(A,(1,v)) if v>2 else A
# ---- earth textures
def _nz(r,h,w,a,b):return cv2.resize(r.rand(max(2,int(h/a)+2),max(2,int(w/b)+2)).astype(np.float32),(w,h),interpolation=cv2.INTER_CUBIC)-.5
def beds(h,seed,base,thin=(5,46),con=.34,w=W,tilt=26):
    "crisply laminated sediment"
    r=np.random.RandomState(seed);N=lambda a,b:_nz(r,h,w,a,b);y=np.arange(h,dtype=np.float32)[:,None]+tilt*2*N(900,1100)+14*N(160,420)+3*N(30,120)
    ed=np.cumsum(thin[0]+(thin[1]-thin[0])*r.rand(int(h/thin[0]*.5)+60)**2.2)-120;ed=ed[ed<h+200];k=np.clip(np.searchsorted(ed,y.ravel()).reshape(h,w),1,len(ed)-1);val=r.rand(len(ed)+1);hue=r.rand(len(ed)+1);lo=ed[k-1];hi=ed[np.minimum(k,len(ed)-1)];p=np.clip((y-lo)/np.maximum(hi-lo,1),0,1)
    v=.64+con*(val[k]-.5)+.10*(.5-p)-.26*np.exp(-(y-lo)/1.6)+.05*np.sin(y*1.15+5*N(50,160))+.10*N(5,9)+.16*N(1.3,1.3)+.10*N(140,260);c=np.array(base,np.float32)*v[...,None];c*=1+np.array([-.10,-.02,.07],np.float32)*(hue[k]-.5)[...,None]*1.6
    for _ in range(int(h*w/9000)):x,yy,kk=r.randint(w),r.randint(h),.45+.7*r.rand();cv2.ellipse(c,(x,yy),(int(2+r.rand()*5),int(1+r.rand()*3)),r.rand()*40-20,0,360,tuple(float(q)*kk for q in base),-1,cv2.LINE_AA)
    return np.clip(c,0,255)
def rock(h,seed=5,w=W):
    r=np.random.RandomState(seed);n=190;P=np.stack([r.rand(n)*w*1.1-.05*w,r.rand(n)*h*1.1-.05*h],1);sc=4;hh,ww=h//sc,w//sc;Y,X=np.mgrid[0:hh,0:ww].astype(np.float32);X=X*sc+60*_nz(r,hh,ww,30,30);Y=Y*sc+60*_nz(r,hh,ww,30,30);d1=np.full((hh,ww),1e9,np.float32);d2=d1.copy();id_=np.zeros((hh,ww),np.int32)
    for i,(a,b) in enumerate(P):d=np.hypot((X-a)*.45,Y-b);m=d<d1;d2=np.where(m,d1,np.minimum(d2,d));id_[m]=i;d1=np.where(m,d,d1)
    t=r.rand(n)*6.28;sl=(.4+.6*r.rand(n));br=.42+.30*r.rand(n);g=br[id_]+sl[id_]*(np.cos(t)[id_]*(X-P[id_,0])+np.sin(t)[id_]*(Y-P[id_,1]))/420;e=np.exp(-((d2-d1)/3.2)**1.1);g=g*(1-.6*e);g=cv2.resize(g.astype(np.float32),(w,h),interpolation=cv2.INTER_CUBIC);N=lambda a,b:_nz(r,h,w,a,b);g=g+.16*N(10,14)+.18*N(3,3)+.16*N(1.3,1.3)+.15*N(60,90);return np.clip(g[...,None]*np.array([150,146,140],np.float32),0,255)
def rubble(S,y0,y1,n=1500,seed=7):
    "bricks, tiles, ash and porcelain"
    r=np.random.RandomState(seed);P=[(78,92,116),(66,80,104),(96,104,108),(84,92,96),(60,70,80),(70,96,140),(58,78,120)];por=[(214,220,214),(188,206,190),(206,196,176)]
    for _ in range(26):
        x,y=r.randint(W),int(y0+(y1-y0)*r.rand());o=S.copy() if 0 else None;cv2.ellipse(S,(x,y),(int(120+r.rand()*260),int(5+r.rand()*13)),r.rand()*6-3,0,360,(34,36,40),-1,cv2.LINE_AA)
    for k in range(n):
        u=r.beta(1.15,1.15);y=int(y0+(y1-y0)*u);x=r.randint(-20,W+20);q=r.rand();big_=8+r.rand()**2.4*46;th=math.radians(r.normal()*16)
        if q<.34:a,b=big_,max(5,big_*(.26+.16*r.rand()));L=np.array([[-a,-b],[a*(.7+.3*r.rand()),-b],[a,b*(.2+.8*r.rand())],[a*.9,b],[-a*(.85+.15*r.rand()),b]]);c=P[r.randint(2)] if r.rand()<.6 else P[5+r.randint(2)]
        elif q<.72:m=r.randint(5,8);an=np.sort(r.rand(m))*6.283;L=np.stack([np.cos(an)*big_*.8,np.sin(an)*big_*.42],1)*(.7+.5*r.rand(m))[:,None];c=P[r.randint(len(P))]
        elif q<.90:an=np.linspace(.3,2.6+r.rand()*.3,9);R=big_*.95;L=np.vstack([np.stack([np.cos(an)*R,-np.sin(an)*R*.55],1),np.stack([np.cos(an[::-1])*R*.78,-np.sin(an[::-1])*R*.40],1)]);c=P[2+r.randint(3)]
        else:an=np.linspace(.5,2.4,8);R=big_*.6;L=np.vstack([np.stack([np.cos(an)*R,np.sin(an)*R*.6],1),np.stack([np.cos(an[::-1])*R*.86,np.sin(an[::-1])*R*.46],1)]);c=por[r.randint(3)]
        M=np.array([[math.cos(th),-math.sin(th)],[math.sin(th),math.cos(th)]]);L=(L@M.T+[x,y]);f_=(.62+.5*r.rand());col=tuple(float(min(255,v*f_*1.25)) for v in c);cv2.fillPoly(S,[np.int32((L+[2,5])*8)],(26,32,40),cv2.LINE_AA,3);cv2.fillPoly(S,[np.int32(L*8)],col,cv2.LINE_AA,3);j=np.argsort(L[:,1])[:max(2,len(L)//2)];cv2.polylines(S,[np.int32(L[np.sort(j)]*8)],False,tuple(min(255.,v*1.35) for v in col),2,cv2.LINE_AA,3)
    y0_,y1_=max(0,y0-60),min(len(S),y1+60);S[y0_:y1_]*=(1+.22*_nz(r,y1_-y0_,W,2,2)+.12*_nz(r,y1_-y0_,W,40,60))[...,None]
    return S
def _soil():
    S=beds(3400,4,(128,186,228)).astype(np.float32);d=beds(1500,6,(92,128,160),con=.2).astype(np.float32);m=np.clip(np.minimum((np.arange(1500)-0)/90.,(1500-np.arange(1500))/90.),0,1)[:,None,None];S[1000:2500]=S[1000:2500]*(1-m)+d*m;S=np.ascontiguousarray(S);return np.clip(rubble(S,1080,2420),0,255).astype(np.uint8)
F3._c['S']=_soil()
def soilS():return F3._c['S']
_tall=None
def tall():
    global _tall
    if _tall is None:
        a=beds(1230,9,(126,186,230));b=beds(1260,12,(140,160,158),thin=(8,70),con=.26);c=rock(1180);r=np.random.RandomState(3);e=(60*_nz(r,1,W,1,260)[0]+18*_nz(r,1,W,1,50)[0]);top=ge('E11',330).astype(np.float32)/255;top=np.clip(top**.68*np.array([.84,.98,1.06]),0,1)*255
        S=np.concatenate([a[:1180],b[:1200],c],0);yy=np.arange(len(S))[:,None];k=np.clip((1180-26+e[None]*.35-yy)/2,0,1)[...,None];pad=np.concatenate([a,a[:len(S)-len(a)] if 0 else np.zeros((len(S)-len(a),W,3),np.float32)],0);S=np.where(yy[...,None]<1230,S*(1-k)+pad*k,S);rb=np.concatenate([np.zeros((2380-50,W,3),np.float32),b[:50+60] if 0 else b[-110:],np.zeros((len(S)-2380-60,W,3),np.float32)],0);k=np.clip((2380+e[None]-yy)/2,0,1)[...,None];z=(yy[...,None]>=2331)&(yy[...,None]<2439);S=np.where(z,S*(1-k)+rb*k,S)
        bd=2380+e;S*=1-.5*np.exp(-np.clip(yy-bd[None],0,999)/26)[...,None]*(yy>=bd[None])[...,None];S[:30]*=np.linspace(.2,1,30)[:,None,None];_tall=np.concatenate([top,S],0).clip(0,255).astype(np.uint8)
    return _tall
def s_cut(T):
    y=keys(T,[(121.0,0),(122.0,60),(123.6,640),(126.8,820),(128.2,1960),(130.3,2100),(131.7,3240),(133.2,3330),(134.7,1120)]);A=tall()[int(y):int(y)+H];v=int(abs(keys(T+.03,[(121.0,0),(122.0,60),(123.6,640),(126.8,820),(128.2,1960),(130.3,2100),(131.7,3240),(133.2,3330),(134.7,1120)])-y)*.5)
    f=cv2.blur(A,(1,v)) if v>2 else A.copy();f=fin(f)
    f=title(f,'黄河泥沙','最上面 · 黄河一层层铺下的',T,124.3,126.9);f=title(f,'河湖沉积','再往下 · 更早的河流和湖泊',T,127.9,130.5);f=title(f,'基岩','最底下 · 坚硬的石头',T,131.3,133.2)
    if T<121.9:f=chip_(f,'今天的开封',win(T,121.1,121.9,.2,.2))
    return over(f,memo('ntc',lambda:text('示意：各层厚度不按比例',21,(224,214,190),SANS,stroke=3,sc=(18,24,24))),92,H-44,.8)
# ---- six cities as sheets in the earth
PLN=('G04_qing_city','G16_ming_city_v2','G03_jin_city','G01_song_city','G02_tang_city','G17_daliang')
PNM=(('清','三米'),('明','五到六米'),('金','六米左右'),('北宋','八到十米'),('唐','十到十二米'),('战国','十二到十四米'))
def plate(k):
    a=cv2.imread(KFD+PLN[k]+'.png')[110:,:,:3] if k<5 else cv2.imread(KFD+PLN[k]+'.png')[250:,:,:3]
    w,h=1120,250;src=np.float32([[0,0],[a.shape[1],0],[a.shape[1],a.shape[0]],[0,a.shape[0]]]);dst=np.float32([[190,14],[w-190,14],[w-14,h-34],[14,h-34]]);M=cv2.getPerspectiveTransform(src,dst)
    o=np.zeros((h,w,4),np.uint8);o[...,:3]=cv2.warpPerspective(a,M,(w,h),flags=cv2.INTER_AREA);m=np.zeros((h,w),np.uint8);D=np.int32(dst);e=np.int32([[14,h-34],[w-14,h-34],[w-14,h-14],[14,h-14]])
    cv2.fillPoly(o,[e],(60,96,128,255));cv2.fillPoly(m,[D,],255,cv2.LINE_AA);cv2.fillPoly(m,[e],255);c=o[...,:3].copy();cv2.polylines(c,[D],True,(130,206,250),3,cv2.LINE_AA);o[...,:3]=c;o[...,3]=m;return o
def plates(f,T,t0,step=.18,zoom=1.,lab=True,a=1.):
    for k in range(5,-1,-1):
        u=ss(T,t0+step*k,t0+step*k+.35)*a
        if u<=0:continue
        P=memo(('pl',k),lambda:plate(k));y=78+k*124+46*(1-u);x=W/2-235-P.shape[1]/2
        if k==5:P=P.copy();P[...,3]=(P[...,3]*.55).astype(np.uint8)
        f=over(f,P,x-60*(1-u),y,u)
        if lab:
            n,d=PNM[k];B=memo(('pn',n),lambda:brush(n,76));f=over(f,B,x+P.shape[1]+6,y+54,u);f=over(f,memo(('pd',d),lambda:text('地下 '+d,32,(250,226,176),SERIF,stroke=4,sc=(18,22,22),sp=4)),x+P.shape[1]+40+memo(('pn',n),None).shape[1],y+112,u)
    return f
def earthbg(T,k=.42):
    S=memo('ebg',lambda:cv2.GaussianBlur(tall()[1090:1090+H+300],(0,0),1.5));y=int(150+60*math.sin(T*.25));return (S[y:y+H]*(k*_V2)).clip(0,255).astype(np.uint8)
def s_plates(T):return plates(earthbg(T),T,135.1 if T<150 else 164.4,.16 if T<150 else .10)
CITY_T=[(137.55,0,(3,3),'清代  开封','地下三米'),(139.95,1,(5,6),'明代  开封','地下五到六米'),(142.15,2,(6,6.4),'金代  汴京','地下六米左右'),(144.8,3,(8,10),'北宋  东京城','地下八到十米'),(151.25,4,(10,12),'唐代  汴州','地下十到十二米'),(154.9,5,(12,14),'战国  大梁','地下十二到十四米')]
def citypic(k,T):
    t0=CITY_T[k][0]
    if k==5:f=fl3('G17_daliang',U(T,154.6,161.6),(-.05,.04,0,0,0,1.05),(.05,-.02,.30,0,-.02,1.16),T)
    else:
        d=(2.6,2.4,2.8,3.2,3.9)[k];f=fl3(PLN[k],U(T,t0-.3,t0+d),(0,0,0,0,-.03,1.08),(0,.03,.20,0,-.12,1.40))
    return f
def scrollq(T):
    a=cv2.imread if 0 else None
    A=memo('qm',lambda:cv2.resize(cv2.imread(RD+'R15_02.jpg'),None,fx=.72,fy=.72,interpolation=cv2.INTER_AREA));u=U(T,147.5,151.5);w=int(1760-120*u);h=int(w*H/W);cx=int(lerp(900,1500,u));cy=640;f=A[cy-h//2:cy-h//2+h,cx-w//2:cx-w//2+w];f=cv2.resize(f,(W,H),interpolation=cv2.INTER_LANCZOS4);return np.clip(f*np.array([1.12,1.16,1.2])*_V2,0,255).astype(np.uint8)
def s_cities(T):
    ks=[j for j,c in enumerate(CITY_T) if T>=c[0]-.25];k=ks[-1] if ks else 0;t0,_,dd,nm,sub=CITY_T[k]
    if 147.75<=T<151.0:f=chip_(scrollq(T),'张择端《清明上河图》· 故宫博物院藏',ss(T,147.9,148.2))
    else:
        u=U(T,t0-.25,t0+.30);b=fin(citypic(k,T))
        if u<1:
            a=fin(citypic(k-1,T)) if k and k!=4 else (scrollq(T) if k==4 else plates(earthbg(T),T,135.1,.16));f=scroll(a,b,u)
        else:f=b
        if k==5 and T>158.7:
            g=ss(T,158.8,160.2);e=cv2.Canny(cv2.GaussianBlur(cv2.cvtColor(b,cv2.COLOR_BGR2GRAY),(0,0),1.6),40,110);e=cv2.GaussianBlur(e,(0,0),1.1).astype(np.float32)/255;d=b*.10+np.array([26,22,14]);d=d+(e[...,None]*1.5+cv2.GaussianBlur(e,(0,0),6)[...,None]*1.2)*np.array([90,170,225])*(.75+.25*math.sin(T*5));f=mix(f,np.clip(d,0,255).astype(np.uint8),g)
            f=title(f,'至今没有找到','推测位置 · 想象复原',T,159.2,161.9)
        end={0:139.7,1:141.9,2:144.5,3:147.6,4:154.6,5:158.8}[k];f=title(f,nm,sub,T,t0+.05,end)
    d=keys(T,[(137.3,0),(137.9,3),(139.7,3),(140.2,5.5),(141.9,5.5),(142.4,6.2),(144.5,6.2),(145.1,9),(151.0,9),(151.6,11),(154.6,11),(155.2,13)]);f=gauge(f,T,d,win(T,137.5,161.3,.3,.3),k);return f
def s_foss(T):
    def mk():
        a=beds(H,15,(150,166,176),thin=(14,110),con=.24)*.9;r=np.random.RandomState(3)
        for cx,cy,R,ph,sg in((560,470,210,0,1),(1290,620,250,2,-1),(1010,240,105,1,1),(1700,300,130,4,1),(190,800,120,3,-1)):
            y,x=np.mgrid[0:H,0:W].astype(np.float32);dx=(x-cx)*sg;dy=y-cy;rr=np.hypot(dx,dy)+1e-3;th=np.arctan2(dy,dx)+ph;b=.235;lg=np.log(rr/R)/b;w=(lg-th)/(2*np.pi);fr=w-np.floor(w);ring=np.sin(np.pi*fr)**.6;rib=.5+.5*np.sin(26*(th)+6*fr);ht=ring*(.72+.28*rib);m=np.clip((R*1.0-rr)/5,0,1)*np.clip((rr-R*.05)/4,0,1)
            edge=np.floor((lg-th)/(2*np.pi));hm=cv2.GaussianBlur((ht*m).astype(np.float32),(0,0),1.5);gy,gx=np.gradient(hm);L=np.clip(1-(gx*1.0+gy*1.0)*5.5,.3,1.9);col=np.array([104,134,158])*(.45+.6*hm)[...,None]*L[...,None];a=a*(1-.88*m[...,None])+col*.88*m[...,None]
        return a.clip(0,255).astype(np.uint8)
    f=memo('foss',mk);u=U(T,161.3,164.8);z=1.03+.07*u;f=cv2.warpAffine(f,cv2.getRotationMatrix2D((W/2,H/2),0,z),(W,H),flags=cv2.INTER_LINEAR,borderMode=cv2.BORDER_REFLECT);return title(fin(f),'石头和化石','别的地方',T,161.6,164.4)
# ---- spread / slope / avulsion
def s_exit2(T):return chip_(fin(fl3('G15_gorge_exit',U(T,62.3,65.6),(.04,-.06,.18,.0,-.05,1.16),(-.04,.06,.52,.0,-.14,1.50),T)),'出山口（情景图）',ss(T,62.9,63.2))
def s_spread(T):
    use('gmid');C=cam_(T,[(65.2,113.55,34.99,290,28,34),(67.9,114.05,35.0,400,36,20)]);f=C.bg();f=gline(f,C.L(HH[near(112.0,34.9):near(113.5,34.93)+2],1),1,10,.9)
    u=ss(T,65.4,67.2)
    for k,s in enumerate(F2._sp):f=gline(f,C.L(s[:max(2,int(70*(u if k!=2 else max(u,ss(T,65.2,66.2)))))],1),.95,5 if k!=2 else 7,.8,head=0<u<.98)
    f=mapv(f);return lab(f,C,'桃花峪',113.53,34.96,1,t=T,z=44,dx=-24,dy=-34)
def s_slope(T):
    im=memo('rv',lambda:cv2.imread(CL+'V08/084.jpg'));n='rv'
    if n not in WAT:WAT[n]=([(0,.10),(1,.10),(1,.80),(.45,.90),(0,.80)],[(.5,.2,.05,.0),(.5,.5,.10,.0),(.5,.8,.14,.01)])
    f=flow2(n,im,T*.8);z=1.04+.03*U(T,67.6,74);f=cv2.warpAffine(f,cv2.getRotationMatrix2D((W/2,H/2),0,z),(W,H),flags=cv2.INTER_LINEAR);f=(fin(f)*.55).astype(np.uint8)
    x0,x1,y=270,1650,430;u=ss(T,68.9,70.3);d=ss(T,70.3,71.4)
    if u>0:
        xe=x0+(x1-x0)*u;yy=lambda x:y+58*d*(x-x0)/(x1-x0);o=f.copy()
        for k in range(int(x0),int(x1),34):
            if k<xe:cv2.line(o,(k,y),(k+16,y),(190,210,220),2,cv2.LINE_AA)
        f=mix(f,o,.8);f=gline(f,np.array([[x0,y],[xe,yy(xe)]],np.float32),1,7,1.,head=u<.99);f=over(f,memo('km1',lambda:brush('一公里',110)),W/2-210,y-190,ss(T,69.1,69.5))
        if d>0:
            o=f.copy();cv2.line(o,(x1+26,y),(x1+26,int(yy(x1))),(70,90,230),6,cv2.LINE_AA)
            for q in(y,int(yy(x1))):cv2.line(o,(x1+8,q),(x1+44,q),(70,90,230),4,cv2.LINE_AA)
            f=mix(f,o,d);B=memo('cm',lambda:brush('只降十几厘米',84));f=over(f,B,x1-B.shape[1]+80,y+84,ss(T,70.9,71.3))
    p=ss(T,72.0,72.5)
    if p>0:
        o=np.zeros((120,800,4),np.uint8);c=o[...,:3].copy();cv2.rectangle(c,(70,30),(640,90),(40,150,214),-1);cv2.rectangle(c,(70,30),(640,50),(70,186,240),-1);cv2.rectangle(c,(70,70),(640,90),(24,110,170),-1);cv2.fillPoly(c,[np.int32([(640,30),(740,60),(640,90)])],(150,196,226));cv2.fillPoly(c,[np.int32([(712,51),(742,60),(712,69)])],(40,40,44));cv2.rectangle(c,(30,30),(70,90),(96,96,216),-1);cv2.rectangle(c,(64,30),(84,90),(170,190,200),-1);o[...,:3]=c;m=np.zeros((120,800),np.uint8);cv2.rectangle(m,(30,30),(640,90),255,-1);cv2.fillPoly(m,[np.int32([(640,30),(742,60),(640,90)])],255,cv2.LINE_AA);o[...,3]=m;f=over(f,o,W/2-400,640+40*(1-p),p);f=over(f,memo('pc',lambda:text('一支铅笔的长度',38,(250,228,180),SERIF,stroke=4,sc=(18,22,22),sp=6)),W/2-150,770,p)
    return over(f,memo('ns',lambda:text('示意：坡度已夸大',21,(224,214,190),SANS,stroke=3,sc=(18,24,24))),92,H-44,.8)
_A0=HH[near(113.95,35.0)]
def _path(g,n=120,ph=0.):
    u=np.linspace(0,1,n);a=xy(114.0,35.0);return np.array([_A0+(xy(114.0+1.5*t,35.0+g*t**1.25+.035*math.sin(t*11+ph)*min(1,t*5))-a) for t in u])
AVP=[_path(.10,ph=.4),_path(-.34,ph=2.),_path(.52,ph=1.2),_path(-.14,ph=3.)]
_dw=None
def _dist():
    global _dw
    if _dw is None:
        m=ST.SET['gmid'];al=np.vstack(AVP);x0,y0=al.min(0)-60;x1,y1=al.max(0)+60;X0,Y0,X1,Y1=[int(v) for v in((x0-m.ox)*m.sh,(y0-m.oy)*m.sh,(x1-m.ox)*m.sh,(y1-m.oy)*m.sh)];D=[]
        X1=min(X1,m.h.shape[1]-1)
        for Q in AVP:
            g=np.full((Y1-Y0,X1-X0),255,np.uint8);p=np.int32(np.round(((Q-[m.ox,m.oy])*m.sh-[X0,Y0])*8));cv2.polylines(g,[p],False,0,1,cv2.LINE_8,3);D.append(cv2.distanceTransform(g,cv2.DIST_L2,5)/m.sh)
        _dw=(X0,Y0,X1,Y1,D)
    return _dw
def s_avul(T):
    m=use('gmid');X0,Y0,X1,Y1,D=_dist();C=cam_(T,[(73.7,114.42,35.04,150,24,-18),(78.5,114.55,35.0,175,25,4),(81.0,114.6,35.0,215,29,14),(84.5,114.65,35.02,300,38,18)])
    S0=(73.0,79.1,81.5,83.1);keep=m.h[Y0:Y1,X0:X1].copy();z=keep.copy();sand=np.zeros_like(z);hd=[]
    for k in range(4):
        r=(ss(T,75.6,78.6) if k==0 else ss(T,S0[k]+.8,S0[k]+1.6) if T>S0[k] else 0)*(7.0 if k==0 else 5.0);b=np.exp(-(D[k]/5.2)**2);z=np.maximum(z,keep+r*b-r*.22*np.exp(-(D[k]/1.5)**2));sand=np.maximum(sand,b*min(1,r/4));hd.append(r)
    m.h[Y0:Y1,X0:X1]=z;f=C.bg(lit=1.5)
    # sand colour laid on the raised ground
    st=6;gy,gx=np.mgrid[0:z.shape[0]:st,0:z.shape[1]:st];sel=sand[::st,::st]>.12
    if sel.any():
        mk=np.zeros((H//3,W//3),np.float32);wx=m.ox+(X0+gx[sel])/m.sh;wy=m.oy+(Y0+gy[sel])/m.sh;zz=z[::st,::st][sel];d=np.stack([wx,wy,zz],1)-C.c;w=d@C.f;ok=w>5;px=(W/2+(d@C.r)/np.maximum(w,1)/C.fov*W/2)/3;py=(H/2-(d@C.u)/np.maximum(w,1)/C.fov*W/2)/3;sv=sand[::st,::st][sel];o=(px>=0)&(py>=0)&(px<W//3-1)&(py<H//3-1)&ok;np.maximum.at(mk,(py[o].astype(int),px[o].astype(int)),sv[o]);mk=cv2.dilate(mk,np.ones((5,5)));mk=cv2.resize(cv2.GaussianBlur(mk,(0,0),3),(W,H))[...,None]*.72;lum=f.mean(2,keepdims=True)/255;f=(f*(1-mk)+(.30+1.75*lum)*np.array([92,158,206])*mk).clip(0,255).astype(np.uint8)
    up=HH[near(112.6,34.85):near(113.95,35.0)+1];f=gline(f,C.L(up,.5),1,8,.8)
    for k in range(4):
        if T<S0[k]:break
        g=ss(T,S0[k],S0[k]+.95);old=ss(T,S0[k+1],S0[k+1]+.7) if k<3 else 0;P=C.L(AVP[k][:max(3,int(120*g))],.3)
        if old<1:f=gline(f,P,1-old,9,.95,head=g<.98)
        if old>0:f=gline(f,P,.25*old,4,.05)
    m.h[Y0:Y1,X0:X1]=keep;f=mapv(f)
    for s,sub,a,b in(('沙停了','水一慢，沙就沉',73.9,76.0),('河道垫高','',76.3,78.5),('水往低处跑','',78.9,81.0),('再垫高','再停下',81.7,83.0),('再换一条路','',83.2,84.5)):f=title(f,s,sub,T,a,b,z=92)
    return over(f,memo('ns2',lambda:text('示意：河道位置与高度为演示',21,(224,214,190),SANS,stroke=3,sc=(18,24,24))),92,H-44,.8)
def s_fan2(T):
    use('gold');C=cam_(T,[(111.4,115.4,34.6,1700,45,5),(113.4,115.3,34.9,1560,36,-4),(118.2,115.2,35.0,1420,31,-16),(121.2,114.5,34.95,560,34,-4)]);f=C.bg();ap=xy(113.5,34.95);f=gline(f,C.L(HH[120:],1),.9,6,.8);o=1-ss(T,118.0,119.0)
    f=gregion(f,C,FAN,o,.16+.07*sum(ss(T,113.2+k*.95,114.0+k*.95) for k in range(5)))
    for k in range(6):
        u=(T-112.4-k*.95)/1.5
        if 0<u<1 and o>0:
            Q=ap+(FAN-ap)*max(.04,ss(u,0,1));f=gregion(f,C,Q,.55*math.sin(math.pi*min(1,u*1.05)),.30,(255,214,130),6)
    f=mapv(f);f=title(f,'一层一层','黄河用泥沙铺出来的平原',T,115.2,118.1)
    a=ss(T,118.7,119.1);f=lab(f,C,'开封',114.35,34.80,a,t=T,z=60,dx=26);return f
# ---- where the river is
def rl(f,C,a=1.,w=8,hot=.9):return gline(f,C.L(HH[near(113.3,34.95):],0),a,w,hot)
def s_far(T):
    use('gkc');C=cam_(T,[(166.9,114.37,34.86,124,52,0),(169.6,114.36,34.86,120,40,4),(171.8,114.36,34.85,100,32,10)]);f=mapv(C.bg());f=flowdots(f,C,HH[near(113.9,34.95):near(115.0,34.95)],T*3,1,26);f=lab(f,C,'开封',114.35,34.795,1,t=T,z=52);f=lab(f,C,'黄河',114.55,34.895,ss(T,167.2,167.5),t=T,dot=False,z=50,col=(255,232,170))
    u=ss(T,168.0,168.9)
    if u>0:p=C.P(*xy(114.35,34.80))[0];q=C.P(*xy(114.35,34.80+.09*u))[0];f=gline(f,np.array([p,q]),1,4,.6);f=over(f,memo('10k',lambda:brush('十公里',80)),(p[0]+q[0])/2-330,(p[1]+q[1])/2-90,ss(T,168.6,169.0))
    return f
N_=OLD[0];S_=OLD[6]
N_=np.vstack([OLD[0][:27],OLD[2]]);S_=np.vstack([HH[near(113.6,34.95)+1:near(114.78,34.9)],OLD[4]])
TRK=HH[near(108.5,34.9):near(113.6,34.95)]
def s_song(T):
    use('gold');C=cam_(T,[(171.5,114.4,35.2,900,44,0),(175.0,115.3,36.3,1750,54,0),(180.4,115.6,36.5,1750,52,2)]);f=C.bg();f=gline(f,C.L(TRK,1),1,7,.9);P=np.vstack([TRK[-1:],N_]) if 1 else N_;u=ss(T,175.5,178.6);f=gline(f,C.L(cut(P,max(.02,u)),1),1,7,.95,head=0<u<.99) if u>0 else f
    f=mapv(f);f=lab(f,C,'开封',114.35,34.8,1,t=T,z=44);f=lab(f,C,'天津',117.2,39.05,ss(T,178.4,178.8),t=T,z=44,dx=-24);f=lab(f,C,'郑州',113.65,34.72,1,t=T,z=34,dx=-20,dy=24);return title(f,'北宋','黄河往北流',T,175.7,180.5)
def s_1128(T):return title(fin(fl3('G09_breach_v2',U(T,180.2,184.6),(0,-.02,0,0,0,1.06),(0,.05,.24,0,-.06,1.22),T)),'一一二八年','为阻挡金兵，掘开河堤（情景图）',T,180.6,184.3)
def s_south(T):
    use('gold');C=cam_(T,[(184.2,115.3,35.9,1750,52,0),(187.2,116.3,34.3,1650,50,0),(189.8,114.7,34.75,620,38,-6)]);f=C.bg();f=gline(f,C.L(TRK,1),1,7,.9);P=np.vstack([TRK[-1:],N_]);f=gline(f,C.L(P,1),1-.75*ss(T,184.3,185.3),6,.6*(1-ss(T,184.3,185.3)));Q=np.vstack([TRK[-1:],S_]);u=ss(T,184.5,187.0);f=gline(f,C.L(cut(Q,max(.02,u)),1),1,7,1.,head=u<.99)
    f=mapv(f);f=lab(f,C,'开封',114.35,34.8,1,t=T,z=44,dy=30);f=lab(f,C,'淮安',119.0,33.55,win(T,186.5,188.6),t=T,z=40);return title(f,'掉头向南','去抢淮河的路',T,184.7,187.6)
def s_near(T):return clp('V08',T,189.55,0)
_pr=None
def prof_data():
    global _pr
    if _pr is None:
        from tiles import ll2t
        h=np.clip(np.load(G_+'gkf_raw.npy'),0,400);h=cv2.GaussianBlur(cv2.medianBlur(h,5),(0,0),4);x0,y0=ll2t(35.75,113.5,11);la=np.linspace(35.02,34.72,400);o=[]
        for l in la:a,b=ll2t(l,114.35,11);X,Y=int((a-x0)*256),int((b-y0)*256);o.append(h[Y-4:Y+5,X-10:X+11].mean())
        _pr=(la,cv2.GaussianBlur(np.array(o,np.float32)[None],(0,0),3)[0])
    return _pr
def s_line(T):
    use('gkc');C=cam_(T,[(192.0,114.36,34.86,110,46,0),(194.8,114.35,34.86,108,30,58),(198.2,114.35,34.86,104,28,64)]);f=mapv(C.bg());f=flowdots(f,C,HH[near(113.9,34.95):near(115.0,34.95)],T*3,1,26);u=ss(T,193.0,194.4);a0,b0=xy(114.35,35.0),xy(114.35,34.74);Q=np.array([a0+(b0-a0)*t for t in np.linspace(0,max(.03,u),40)])
    if u>0:f=gline(f,C.L(Q,.6),1,6,.9,head=u<.99)
    g=ss(T,194.7,195.5);f=lab(f,C,'开封',114.35,34.795,1-g,t=T,z=46)
    if g>0:
        f=(f*(1-.72*g)).astype(np.uint8);la,h=prof_data();x=np.linspace(190,1730,400);y=760-(h-66)*26;w=max(2,int(400*ss(T,194.9,196.3)));P=np.stack([x,y],1)[:w];S=soilS();m=np.zeros((H,W),np.float32);cv2.fillPoly(m,[np.int32(np.vstack([P,[[P[-1,0],800],[P[0,0],800]]]))],1.,cv2.LINE_AA);s=(S[300:300+H]*.72);f=(f*(1-m[...,None]*g)+s*m[...,None]*g).astype(np.uint8);f=gline(f,P.astype(np.float32),g,5,.9,head=w<400)
        for n,l,sub,t0,dy in(('黄河','34.90','海拔约 80 米',196.0,-170),('开封城','34.79','海拔约 73 米',196.4,-196)):
            i=int(np.argmin(abs(la-float(l))));a=ss(T,t0,t0+.3);B=memo(('pf',n),lambda:brush(n,76));f=over(f,B,x[i]-B.shape[1]/2,y[i]+dy,a);Z=memo(('pg',sub),lambda:text(sub,32,(250,228,180),SERIF,stroke=4,sc=(18,22,22)));f=over(f,Z,x[i]-Z.shape[1]/2,y[i]+dy+96,a)
        f=over(f,memo('pn2',lambda:text('真实高程剖面 · 北 → 南 · 垂直方向已放大',24,(224,214,190),SANS,stroke=3,sc=(18,24,24))),190,812,g)
    return f
# ---- drawn cross-sections
def dbg(T):
    def mk():
        g=np.linspace(0,1,H)[:,None,None];b=np.array([52,44,22])*(1-g)+np.array([36,40,30])*g;r=np.random.RandomState(2);n=cv2.resize(r.randn(68,120).astype(np.float32),(W,H),interpolation=cv2.INTER_CUBIC)*2.5;b=b+n[...,None]
        b=b+np.exp(-((_xx-W*.5)**2/(2*700**2)+(_yy-330)**2/(2*260**2)))[...,None]*np.array([50,58,46]);return np.clip(b*_V2,0,255).astype(np.float32)
    return memo('dbg',mk).copy()
def ground(f,P,off=300,k=.85):
    m=np.zeros((H,W),np.float32);cv2.fillPoly(m,[np.int32(np.round(np.vstack([P,[[W+10,H+10],[-10,H+10]]])*8))],1.,cv2.LINE_AA,3);S=memo('gnd',lambda:beds(H,11,(112,166,208)))*k*np.linspace(1.05,.55,H)[:,None,None];return f*(1-m[...,None])+S*m[...,None]
def wat(f,x0,x1,yw,P,T,a=.94):
    top=np.interp(np.arange(W),P[:,0],P[:,1]);yy=yw+3*np.sin(np.arange(W)*.021+T*2.2)+2*np.sin(np.arange(W)*.047-T*3);m=((_yy>=yy[None])&(_yy<top[None])&(_xx>=x0)&(_xx<=x1)).astype(np.float32);m=cv2.GaussianBlur(m,(0,0),.8)[...,None]*a;c=np.array([70,132,186])*(1.12-.35*np.clip((_yy-yw)/160,0,1))[...,None]+9*np.sin(_xx*.03+T*3+_yy*.08)[...,None];f=f*(1-m)+c*m;e=np.exp(-((_yy-yy[None])/2.2)**2)*((_xx>=x0)&(_xx<=x1)&(yy[None]<top[None]));return f+e[...,None]*np.array([150,200,235])*.8
def town(f,x,y,w=430,a=1.):
    def mk():
        h=190;o=np.zeros((h*2,w*2,4),np.uint8);c=o[...,:3].copy();m=np.zeros((h*2,w*2),np.uint8);q=2;B=2*h;wall=(64,84,96);ed=(140,206,246)
        def box(x0,y0,x1,y1,col):cv2.rectangle(c,(int(x0*q),B-int(y1*q)),(int(x1*q),B-int(y0*q)),col,-1);cv2.rectangle(m,(int(x0*q),B-int(y1*q)),(int(x1*q),B-int(y0*q)),255,-1)
        def roof(cx,y0,hw,hh):
            P=np.int32([(int((cx-hw)*q),B-int(y0*q)),(int((cx-hw*.55)*q),B-int((y0+hh)*q)),(int((cx+hw*.55)*q),B-int((y0+hh)*q)),(int((cx+hw)*q),B-int(y0*q))]);cv2.fillPoly(c,[P],(48,58,64),cv2.LINE_AA);cv2.fillPoly(m,[P],255,cv2.LINE_AA);cv2.polylines(c,[P],True,ed,2,cv2.LINE_AA)
        r=np.random.RandomState(5)
        for k in range(9):xx=50+k*(w-100)/8;hh=46+r.rand()*26;box(xx-17,0,xx+17,hh,(70,96,118));roof(xx,hh,27,15)
        box(6,0,w-6,40,wall)
        for k in range(int((w-12)/14)):box(8+k*14,40,15+k*14,48,wall)
        box(w/2-46,0,w/2+46,62,(58,76,88));box(w/2-34,62,w/2+34,92,(66,92,116));roof(w/2,90,54,20);box(w/2-24,110,w/2+24,126,(66,92,116));roof(w/2,124,42,18);cv2.line(c,(12,B-96),(w*2-12,B-96),ed,2,cv2.LINE_AA);cv2.ellipse(c,(w,B),(26,60),0,180,360,(20,24,26),-1,cv2.LINE_AA);o[...,:3]=c;o[...,3]=m;return cv2.resize(o,(w,h),interpolation=cv2.INTER_AREA)
    S=memo(('town',w),mk);return over(f,S,x-w/2,y-S.shape[0]+4,a)
def s_normal(T,rise=0.,ttl=True):
    X=np.linspace(-10,W+10,200);Y=430+250*np.exp(-((X-900)/330)**2)+26*np.sin(X*.004)-60*np.clip(np.abs(X-900)/900,0,1);P=np.stack([X,Y],1);f=dbg(T);f=ground(f,P,300,.9);f=wat(f,0,W,lerp(600,455,rise),P,T);f=np.clip(f,0,255).astype(np.uint8);f=gline(f,P.astype(np.float32),.8,3,.25);f=town(f,1560,float(np.interp(1560,X,Y)),360)
    for sg in(-1,1):
        for k in range(5):
            u=((T*.55+k/5)%1);x=900+sg*(760-520*u);y=float(np.interp(x,X,Y))-14
            if rise==0:cv2.circle(f,(int(x),int(y)),8,(226,206,150),-1,cv2.LINE_AA)
    if ttl:f=title(f,'正常的河','两边的水，往低处的河里流',T,198.3,202.1)
    return f
def hprof(bed,lev):
    "bed, lev: height of river bed and levee crest above the plain, px"
    g=640.;return np.array([(-10,g),(150,g),(235,g-lev),(275,g-lev),(345,g-bed+30),(420,g-bed+44),(600,g-bed+52),(790,g-bed+44),(865,g-bed+30),(935,g-lev),(975,g-lev),(1060,g),(1250,g+4),(W+10,g+6)],np.float32)
def s_hang(T):
    K=[(205.6,-52),(207.6,-40),(209.2,30),(210.6,90),(211.9,140)] if T<300 else [(333.3,140),(335.0,140),(336.8,96),(337.5,92)];bed=keys(T,K);lev=max(18,max(bed+74,40)) if T<300 else 214;lev=18+ (math.floor((lev-18)/38+.35)*38) if 0 else lev;P=hprof(bed,lev);f=dbg(T);f=ground(f,P,420,.9)
    Lb=[b for b in(-10,25,60,95,125) if b<bed-6]
    f=np.clip(f,0,255).astype(np.uint8)
    for b in Lb:cv2.line(f,(360,int(640-b+34)),(850,int(640-b+34)),(120,176,214),2,cv2.LINE_AA)
    f=wat(f.astype(np.float32),280,930,640-bed-16,P,T);f=np.clip(f,0,255).astype(np.uint8);r=np.random.RandomState(1)
    if T<300:
        for k in range(60):p=(T*.5+k*.618)%1;cv2.circle(f,(int(380+450*r.rand()),int(lerp(640-bed-10,640-bed+44,p))),3,(60,110,160),-1,cv2.LINE_AA)
    f=gline(f,P,.85,3,.25);f=town(f,1540,646,430)
    if T<300:f=title(f,'沙出不去','只能堆在两道堤中间',T,205.9,208.2);f=title(f,'河高一尺，堤高一丈' if 0 else '河床长高，堤也加高','一年又一年',T,208.5,211.8,z=88)
    else:
        y0=640-140+52;y1=640-bed+52;a=ss(T,335.2,335.6);o=f.copy()
        for k in range(360,860,26):cv2.line(o,(k,y0),(k+12,y0),(170,210,240),2,cv2.LINE_AA)
        cv2.arrowedLine(o,(600,y0),(600,int(y1)),(70,90,230),6,cv2.LINE_AA,tipLength=.3) if y1-y0>12 else None;f=mix(f,o,a);f=title(f,'降了约三米','主河槽 · 二十多年',T,335.0,337.3)
    return over(f,memo('ns3',lambda:text('示意：高差已放大',21,(224,214,190),SANS,stroke=3,sc=(18,24,24))),92,H-44,.8)
def s_work(T):return clp('V05',T,202.1,0)
def s_above(T):
    u=U(T,211.7,219.8);f=fin(fl3('G08_river_above_v2',u,(-.03,0,0,0,0,1.06),(.05,.01,.16,0,-.01,1.12),T))
    a=ss(T,213.5,214.3)
    if a>0:
        y=348;o=f.copy();xe=int(250+1400*a)
        for k in range(250,xe,40):cv2.line(o,(k,y),(k+22,y),(150,214,250),4,cv2.LINE_AA)
        f=mix(f,o,.95);b=ss(T,214.6,215.2)
        if b>0:x=1180;o=f.copy();cv2.arrowedLine(o,(x,int(y+250*b)),(x,y+6),(60,80,230),7,cv2.LINE_AA,tipLength=.12);cv2.arrowedLine(o,(x,y+8),(x,int(y+6+250*b)),(60,80,230),7,cv2.LINE_AA,tipLength=.12);f=mix(f,o,b);f=over(f,memo('46',lambda:brush('四到六米',104)),x+20,y+66,ss(T,215.6,216.0)*(1-ss(T,217.9,218.1)));f=over(f,memo('46b',lambda:brush('开封段更高',92)),x+20,y+72,ss(T,218.2,218.5))
        f=over(f,memo('wl',lambda:text('河水的高度',30,(250,228,180),SERIF,stroke=4,sc=(18,22,22),sp=4)),1330,y-52,a)
    return over(f,memo('ns4',lambda:text('情景图 · 高差为示意',21,(224,214,190),SANS,stroke=3,sc=(18,24,24))),92,H-44,.8)
def s_xuan(T):
    f=clp('V08',T,219.5,6.3);return bignum(f,'地上悬河','',T,219.8,221.6,W/2,300,200)
BL=(214,206,120)
def s_rain(T):
    use('gold');C=cam_(T,[(221.2,115.2,35.3,900,38,0),(225.0,115.6,36.3,1650,48,0),(229.0,116.2,35.1,1800,50,0),(232.6,115.6,35.2,1250,36,14)]);f=C.bg();k=ss(T,229.0,230.6)*16+4;Q=HH[near(113.5,34.95):][::6]
    col=[(50,100,150),(66,122,176),(58,110,162),(80,142,198),(70,126,180),(96,164,220),(84,146,202)];f,_=raised(f,C,Q,k,1.,col,wet=False);lf=k*(np.sin(np.pi*np.linspace(0,1,len(Q))).clip(0)**.32);P=np.array([C.P(q[0],q[1],ST.hz_(*q)+v)[0] for q,v in zip(Q,lf)]);f=gline(f,C.L(TRK,1),1,6,.7);f=gline(f,P,1,7,.9)
    for pts,t0,n,la in(([(114.9,35.75),(115.3,36.6),(116.1,37.9),(116.9,38.8),(117.7,38.98)],225.2,'海河',(117.0,38.75)),([(114.9,34.5),(115.7,33.8),(116.9,33.0),(118.3,33.15),(119.0,33.5)],227.2,'淮河',(117.0,32.8))):
        Z=resamp(smooth(ll(pts)),90);u=ss(T,t0,t0+1.4)
        if u>0:
            S_2=C.L(cut(Z,max(.03,u)),1);o=f.copy();cv2.polylines(o,[np.int32(np.round(S_2*8))],False,(150,110,40),11,cv2.LINE_AA,3);cv2.polylines(o,[np.int32(np.round(S_2*8))],False,(240,214,150),5,cv2.LINE_AA,3);f=mix(f,o,.9)
            if u>.9:f=flowdots(f,C,Z,T*3,.7,16)
    f=mapv(f)
    w=win(T,221.4,226.5,.3,1.2)
    if w>0:f=rain(f,T,420,.45*w)
    f=lab(f,C,'海河',115.95,37.25,ss(T,226.2,226.6),t=T,dot=False,z=52,dx=-16,col=(206,236,246));f=lab(f,C,'淮河',115.75,33.95,ss(T,228.2,228.6)*(1-ss(T,231,231.5)),t=T,dot=False,z=52,col=(206,236,246));f=lab(f,C,'开封',114.35,34.8,1,t=T,z=42,dy=34);return title(f,'分水的山梁','河在最高处，水往两边走',T,229.4,232.4)
LK=(114.95,34.92)
def s_1855(T):
    use('gold');C=cam_(T,[(232.2,115.6,35.0,1500,50,0),(235.0,115.2,34.95,620,38,0),(237.0,115.8,35.8,1250,46,6),(239.0,116.4,35.3,1750,50,0),(241.9,115.8,34.75,900,40,-4)]);f=C.bg();i=near(*LK);dry=ss(T,238.8,240.6);TR=HH[near(108.5,34.9):i+1]
    j=int(np.argmin([math.hypot(*(p-xy(*LK))) for p in S_]));old=np.vstack([HH[i:i+1],S_[j:]]);f=gline(f,C.L(old,1),1-.45*dry,7,.9*(1-dry));f=gline(f,C.L(TR,1),1,7,.9);u=ss(T,236.5,238.8)
    if u>0:f=gline(f,C.L(cut(HH[i:],max(.02,u)),1),1,7,1.,head=u<.99)
    f=mapv(f);f=lab(f,C,'兰考',LK[0],LK[1],ss(T,233.9,234.3),t=T,z=50,dy=34);f=lab(f,C,'开封',114.35,34.8,1,t=T,z=38,dy=30,dx=-16);f=title(f,'一八五五年','黄河在兰考决口，掉头向北',T,233.9,238.6);return title(f,'旧河道','从此干了',T,239.2,242)
def s_dry(T):return title(fin(fl3('G12_dry_riverbed',U(T,241.5,245.2),(-.06,0,0,0,0,1.06),(.06,.03,.30,0,-.03,1.16))),'没有水的河','一百多年过去（情景图）',T,241.9,244.6)
def s_ridge(T):
    use('gkf');C=cam_(T,[(244.5,115.35,34.72,420,46,0),(247.6,115.45,34.72,300,34,16)]);f=mapv(C.bg());f=lab(f,C,'废黄河',115.35,34.72,ss(T,244.8,245.1),t=T,dot=False,z=54,dx=-60,col=(255,236,180));return title(f,'高出四到八米','真实高程 · 凸起的就是旧河床',T,245.3,247.6)
def s_calm(T):return fin(fl3('G16_ming_city_v2',U(T,247.3,250.4),(.04,0,.0,0,0,1.12),(-.04,.02,.16,0,-.05,1.24)))
def s_slow(T):return title(s_normal(T,rise=ss(T,250.3,252.9),ttl=False),'别处','水，慢慢涨上来',T,250.3,252.7)
def s_pour(T):return title(clp('V03',T,252.6,1.2),'这里','水，从高处倒下来',T,252.9,255.5)
def s_sand(T):return title(fin(fl3('G18_buried_roofs',U(T,255.4,261.2),(.14,-.04,.0,0,0,1.10),(-.12,.03,.42,0,-.02,1.20))),'几米厚的泥沙','一次大决口就能留下',T,257.9,261.0)
def s_1642a(T):return title(clp('V03',T,260.95,4.4),'一六四二年','大堤在战争中被掘开',T,261.2,263.8)
def s_1642b(T):return clp('V04',T,263.75,1.1)
def s_bowl(T):return title(fin(fl3('G10_city_bowl',U(T,266.0,269.4),(0,0,0,0,-.02,1.08),(0,.02,.16,0,-.08,1.30),T)),'城墙像一只碗','水和沙，都留在了城里',T,266.5,269.2)
def photo(n,T,t0,d,a,b,k=1.):
    im=memo(('ph',n),lambda:cv2.imread(RD+n));u=U(T,t0,t0+d);cx,cy,w=[lerp(x,y,u) for x,y in zip(a,b)];ih,iw=im.shape[:2];w*=iw;h=w*H/W;M=np.float32([[W/w,0,W/2-cx*iw*W/w],[0,W/w,H/2-cy*ih*W/w]]);s=memo(('phs',n,int(w/W)),lambda:cv2.GaussianBlur(im,(0,0),max(.1,w/W*.45))) if w>W*1.3 else im;return np.clip(cv2.warpAffine(s,M,(W,H),flags=cv2.INTER_CUBIC,borderMode=cv2.BORDER_REFLECT)*k*_V2,0,255).astype(np.uint8)
def s_palace(T):return chip_(photo('R06_01.jpg',T,269.0,2.8,(.55,.47,.98),(.60,.45,.80)),'明永宁王府遗址出土建筑饰件 · 河南博物院 · 实拍',ss(T,269.3,269.6))
def s_three(T):
    S=soilS();y=int(keys(T,[(271.3,60),(273.5,560)]));f=fin(S[y:y+H]);u=ss(T,271.7,272.7);o=f.copy();x=420;cv2.line(o,(x,170),(x,int(170+640*u)),(130,206,250),6,cv2.LINE_AA)
    for k in range(4):
        yy=170+640*k/3
        if yy<=170+640*u+1:cv2.line(o,(x-26,int(yy)),(x+26,int(yy)),(130,206,250),5,cv2.LINE_AA)
    f=mix(f,o,1.);return bignum(f,'三米厚的淤泥','王府被埋在下面',T,271.7,273.9,1080,430,150)
def s_1841m(T):return title(chip_(photo('R17_01.jpg',T,273.4,4.1,(.36,.56,.20),(.52,.56,.17),1.0),'清《豫省黄河全图》（局部）· 美国国会图书馆藏',ss(T,273.8,274.1),y=820),'一八四一年','围城八个月',T,273.8,277.2)
def s_1841(T):return title(fin(fl3('G11_sand_outside_v2',U(T,277.1,281.7),(.10,0,0,0,0,1.06),(-.08,.03,.26,.04,-.02,1.14))),'沙堆在城外','城墙挡住了水',T,279.9,281.6)
def s_gate(T):
    use('kf');C=cam_(T,[(281.4,114.345,34.80,34,48,0),(285.1,114.327,34.795,13,50,6)]);f=fin(C.bg());return over(lab(f,C,'顺天门遗址',114.3265,34.7945,ss(T,281.8,282.2),t=T,z=54),memo('esri',lambda:text('卫星影像：Esri / Maxar',20,(225,225,220),SANS,stroke=2,sc=(20,20,20))),24,H-34,.8)
def s_half(T):
    S=soilS();y=int(keys(T,[(284.7,60),(286.8,420),(288.4,1060),(291.6,1230)]));f=fin(S[y:y+H]);f=title(f,'黄河的泥沙','上面四到五米',T,285.0,287.5);return title(f,'人的痕迹','下面四到五米 · 砖瓦、灰烬、碎瓷片',T,287.9,291.5)
def s_split(T):
    a=clip('V08',(T-291.4)+1.9);b=clip('V01',(T-291.4)+.6);u=ss(T,292.3,292.9);a=np.roll(a,0,1);f=a.copy();x=int(W-(W/2)*u)
    if x<W:f[:,x:]=b[:,480:480+W-x];cv2.line(f,(x,0),(x,H),(130,206,250),4)
    if u<1:pass
    f=fin(f);f=over(f,memo('h1',lambda:brush('一半是河',120)),W*.25-270,150,ss(T,291.6,291.9));return over(f,memo('h2',lambda:brush('一半是人',120)),W*.75-270,150,ss(T,292.8,293.1))
def s_why(T):return title(fin(fl3('G07_rebuild',U(T,293.4,296.0),(.05,.0,0,0,0,1.05),(-.04,.03,.22,0,.02,1.12))),'为什么不搬走？','',T,294.0,295.7)
def s_geo(T):
    use('gold');C=cam_(T,[(295.5,114.6,35.0,1100,48,0),(301.6,114.9,34.9,1500,52,4)]);f=C.bg();f=gline(f,C.L(HH[120:],1),.9,6,.8);c=xy(114.35,34.8);u=ss(T,299.6,300.8)
    if u>0:
        for lo,la in((112.45,34.62),(113.65,34.75),(116.4,39.0),(118.8,32.05),(117.0,36.65),(114.3,30.9),(117.2,34.27)):q=xy(lo,la);f=gline(f,C.L(np.array([c+(q-c)*t for t in np.linspace(0,max(.03,u),30)]),1),.9,4,.6,head=u<.98)
    f=mapv(f);f=lab(f,C,'开封',114.35,34.8,1,t=T,z=52,dy=36);f=title(f,'答案还是地理','',T,295.8,297.3);f=title(f,'又平又宽','适合种粮，也适合走路',T,297.7,301.5);return f
def s_farm(T):return None
def s_boat(T):return title(clp('V02',T,301.4,.2),'汴河','穿城而过，运来江南的粮食',T,301.8,304.6)
def s_empty(T):return fin(fl3('G05_song_street',U(T,307.3,309.4),(0,0,0,0,0,1.06),(0,0,.16,0,.02,1.16)))
def s_back(T):return clp('V01',T,308.95,3.2)
def s_build(T):return clp('V06',T,311.35,1.0)
AX=('G02_tang_city','G01_song_city','G03_jin_city','G16_ming_city_v2','G04_qing_city')
def axis(f,T,t0,a=1.,x0=W/2,y0=250,y1=900):
    u=ss(T,t0,t0+.8);return gline(f,np.array([[x0,y1],[x0,y1+(y0-y1)*u]],np.float32),a,6,1.,head=u<.99) if u>0 else f
def s_axis(T):
    if T<317.55:f=ge('E11',lerp(120,210,U(T,315.3,317.8))).astype(np.float32)/255;f=fin(np.clip(f**.68*np.array([.84,.98,1.06]),0,1)*255);f=chip_(f,'今天的中山路',ss(T,315.6,315.9));f=over(f,CR,24,H-34,.8);return f
    def c(k):return fin(fl3(AX[k],.25,(0,0,0,0,-.03,1.08),(0,.03,.20,0,-.12,1.40)))
    if T<318.75:return chip_(photo('R01_01.jpg',T,317.4,1.5,(.5,.55,.92),(.5,.55,.74)),'州桥遗址（明代桥体，压在御街上）· 实拍',ss(T,317.6,317.85))
    if T<319.3:f=axis(c(1),T,318.55,y0=255,y1=1000);return title(f,'往下八米','就是北宋的御街',T,318.7,319.5)
    ord_=(1,0,1,2,3,4);d=.46;j=min(5,int((T-319.3)/d));u=ss(T,319.3+j*d,319.3+j*d+.2);f=c(ord_[j]) if u>=1 or j==0 else mix(c(ord_[j-1]),c(ord_[j]),u);f=axis(f,T,310,y0=255,y1=1000);n=('北宋','唐','北宋','金','明','清')[j];B=memo(('ax',n),lambda:brush(n,120));f=over(f,B,100,110,1.);return title(f,'一千年','中轴线几乎没有挪过',T,319.5,322.3,x=1330,y=110)
def s_now(T):return over(fin(u8(ge2('E04',T-322.0,4.0,60,170))),CR,24,H-34,.8)
def s_green(T):
    u=U(T,325.7,331.0);a,b=(.04,0,0,0,0,1.05),(-.04,.02,.22,0,-.02,1.14);A=fl3('G13_loess_gullies',u,a,b);w=ss(T,326.1,327.9)
    if w>0:B=fl3('G14_loess_green',u,a,b);m=np.clip((w*1.35*W-_xx)/(W*.30),0,1)[...,None];A=(A*(1-m)+B*m).astype(np.uint8)
    f=title(fin(A),'绿了起来','黄土高原（情景图）',T,326.1,327.8);return title(f,'少了八成以上','流进黄河的泥沙',T,328.2,330.9)
def s_dam(T):return chip_(over(fin(u8(ge2('E12',T-330.8,2.7,30,110))),CR,24,H-34,.8),'小浪底水库 · 调水调沙',ss(T,331.1,331.4))
def s_down(T):return fin(fl3('G08_river_above',U(T,336.7,340.7),(.06,0,.0,0,0,1.10),(-.05,.03,.20,0,-.03,1.18),T))
def s_out(T):return over(fin(u8(ge2('E14',T-340.3,5.4,40,273))),CR,24,H-34,.8)
def s_mnt(T):return fin(fl3('G13_loess_gullies',U(T,345.4,348.3),(-.05,0,0,0,0,1.06),(.05,.03,.24,0,-.02,1.16)))
def s_old2(T):
    use('gold');C=cam_(T,[(348.0,115.6,35.7,1900,54,0),(349.7,115.4,35.5,1650,50,0)]);f=C.bg()
    for k in range(7):f=gline(f,C.L(OLD[k],1),ss(T,348.0+k*.08,348.3+k*.08),5,.8)
    return mapv(gline(f,C.L(HH[120:],1),1,6,.9))
def s_six2(T):return plates(earthbg(T),T,349.35,.10)
def s_end(T):
    use('gwide');C=cam_(T,[(350.5,112.5,35.6,2500,50,0),(356.6,109.3,35.9,3500,58,0)]);k=ss(T,350.6,353.5);f=C.bg();f=(f*(1-.60*k)).astype(np.uint8);u=ss(T,350.9,354.9);f=gline(f,C.L(cut(HH,max(.01,u)),1),1,8,1.,head=u<.99);f=mapv(f);return bignum(f,'大地，是河写出来的','',T,354.2,360,W/2,230,150)
SRC2=F2.SRC
def s_src(T):
    use('gwide');C=cam_(T,[(356,109.3,35.9,3500,58,0)]);f=memo('srcb',lambda:(cv2.GaussianBlur(mapv(C.bg()),(0,0),3)*.26).astype(np.uint8)).copy();B=memo('srct',lambda:brush('资料来源',92));f=over(f,B,W/2-B.shape[1]/2,110,1.)
    for i,s in enumerate(list(SRC2)+['古城与洪水场景为想象复原']):S=memo(('sr',i),lambda:text(s,31,(236,226,200),SANS,stroke=2,sc=(14,18,18)));f=over(f,S,W/2-S.shape[1]/2,290+i*74,ss(T,356.5+i*.07,356.9+i*.07))
    return f
def s_gmap(T):return GM.frame(T)
TL2=[(62.55,s_exit2),(65.3,s_spread),(67.65,s_slope),(73.75,s_avul),(84.3,s_gmap),(111.5,s_fan2),(121.05,s_cut),(134.95,s_plates),(137.3,s_cities),(161.35,s_foss),(164.4,s_plates),(167.05,s_far),(171.55,s_song),(180.35,s_1128),(184.25,s_south),(189.55,s_near),(192.15,s_line),(198.05,s_normal),(202.1,s_work),(205.7,s_hang),(211.75,s_above),(219.65,s_xuan),(221.25,s_rain),(232.3,s_1855),(241.75,s_dry),(244.7,s_ridge),(247.4,s_calm),(250.2,s_slow),(252.65,s_pour),(255.55,s_sand),(261.05,s_1642a),(263.8,s_1642b),(266.2,s_bowl),(269.15,s_palace),(271.45,s_three),(273.55,s_1841m),(277.35,s_1841),(281.4,s_gate),(284.95,s_half),(291.45,s_split),(293.6,s_why),(295.65,s_geo),(301.45,s_boat),(307.45,s_empty),(309.05,s_back),(311.45,s_build),(315.4,s_axis),(322.1,s_now),(325.85,s_green),(330.85,s_dam),(333.35,s_hang),(336.8,s_down),(340.4,s_out),(345.55,s_mnt),(348.15,s_old2),(349.3,s_six2),(350.65,s_end),(356.35,s_src)]
import film3 as M3
TL.extend(TL2);XF.update({a:.3 for a,_ in TL2});XF.update({62.55:.3,121.05:.4,137.3:0,211.75:.2,252.65:.12,261.05:.15,263.8:.12,309.05:.6,340.4:.35,350.65:.5,356.35:.5,184.25:.35})
for fn in(s_spread,s_far,s_song,s_south,s_rain,s_1855,s_ridge,s_geo,s_old2,s_fan2):MAPF.add(fn)
if __name__=='__main__':
    if sys.argv[1]=='p':
        A=[]
        for t in sys.argv[3:]:
            try:A.append(cv2.resize(frame(float(t)),(640,360),interpolation=cv2.INTER_AREA))
            except Exception as e:
                import traceback;print('FAIL',t,traceback.format_exc()[-500:]);A.append(np.zeros((360,640,3),np.uint8))
        cv2.imwrite(sys.argv[2],np.vstack([np.hstack(A[i:i+4]) for i in range(0,len(A)//4*4,4)]))
    else:
        a,b=int(sys.argv[2]),int(sys.argv[3]);p=subprocess.Popen(f'ffmpeg -y -loglevel error -f rawvideo -pix_fmt bgr24 -s 1920x1080 -r 30 -i - -c:v libx264 -preset veryfast -crf 15 -pix_fmt yuv420p /home/claude/v3/q{a:05d}.part.mp4'.split(),stdin=subprocess.PIPE)
        for i in range(a,b):p.stdin.write(frame(i/30).tobytes())
        p.stdin.close()
        if p.wait()==0:os.rename(f'/home/claude/v3/q{a:05d}.part.mp4',f'/home/claude/v3/q{a:05d}.mp4')
