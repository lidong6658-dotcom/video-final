import sys,os,json,subprocess
sys.path[:0]=['/home/claude/geo','/home/claude/film'];
import numpy as np,cv2,math
from numba import njit,prange
from tiles import ll2t
from lib import *
import lib
OX,OY=393*128,189*128   # z8 pixel origin
M='/home/claude/map/'
def xy(lo,la):
    a,b=ll2t(la,lo,8);return np.array([a*256-OX,b*256-OY])
KM=.5
class MS:
    pass
SET={};O_='/home/claude/v2/maps/'
EXS={'main':9.,'wide':13.,'loess':2.2,'tao':5.5,'kf':4.}
def mk(n):
    if n in SET:return SET[n]
    m=MS();ex=EXS[n]
    if n=='main':h=np.load(M+'h.npy');m.ox,m.oy,m.st,m.sh=0.,0.,2.,1.;km=.5
    else:h=np.load(O_+n+'_h.npy');m.ox,m.oy,m.st,m.sh=[float(v) for v in np.load(O_+n+'_m.npy')];km=.5
    z=h/1000/km*ex
    if n in('main','wide'):z=40*np.log1p(z/40)
    if n=='loess':
        z=z-z.min();m.base=z
    if n=='kf':z=z*0+ (z-np.median(z))*.15+2
    if n=='tao':z=z-85/1000/km*ex;z=np.maximum(z,0)
    m.h=np.ascontiguousarray(z.astype(np.float32));m.n=n
    f=O_+n+'_mip'
    if not os.path.exists(f+'4.npy'):
        t=(np.load(M+'t0.npy') if n=='main' else np.load(O_+n+'_t.npy'))
        hh=cv2.GaussianBlur(m.h,(0,0),.8);gy,gx=np.gradient(hh*m.sh);q={'main':.55,'wide':.7,'loess':.0,'tao':.5,'kf':.0}[n]
        sh=np.clip(1+(gx*.75+gy*.75)*q,.45,1.6).astype(np.float32);sh=cv2.resize(sh,(t.shape[1],t.shape[0]))
        for a in range(0,t.shape[0],512):
            b=t[a:a+512].astype(np.float32)/255;g=b.mean(2,keepdims=True);b=g+(b-g)*{'kf':1.25,'loess':1.3}.get(n,1.35);b=np.clip(b,0,1)**{'kf':.72,'loess':.66,'wide':.78}.get(n,.80)
            if n=='kf':b=b*np.array([.86,1.,1.05],np.float32)
            if n=='loess':b=b*np.array([.78,1.0,1.16],np.float32)
            t[a:a+512]=np.clip(b*sh[a:a+512,:,None]*1.08*255,0,255)
        for k in range(5):
            np.save(f+f'{k}.npy',np.ascontiguousarray(t));t=cv2.resize(t,None,fx=.5,fy=.5,interpolation=cv2.INTER_AREA)
    m.T=[np.asarray(np.load(f+f'{k}.npy',mmap_mode='r')) for k in range(5)]
    SET[n]=m;return m
CUR=None
def use(n):
    global CUR;CUR=mk(n);return CUR
def hz_(x,y):
    m=CUR;return float(m.h[int(np.clip((y-m.oy)*m.sh,0,m.h.shape[0]-1)),int(np.clip((x-m.ox)*m.sh,0,m.h.shape[1]-1))])
@njit(parallel=True,fastmath=True)
def cast(W,H,c,f,r,u,fov,hz,zmax,T0,T1,T2,T3,T4,ox,oy,st_,sh,lit,e0,e1,e2):
    o=np.zeros((H,W,3),np.uint8);ny,nx=hz.shape
    for j in prange(H):
        for i in range(W):
            a=(i-W/2)/(W/2)*fov;b=-(j-H/2)/(W/2)*fov
            dx=f[0]+a*r[0]+b*u[0];dy=f[1]+a*r[1]+b*u[1];dz=f[2]+a*r[2]+b*u[2]
            if dz>-.02:dz=-.02
            t=(zmax-c[2])/dz;te=-c[2]/dz;n=26;st=(te-t)/n;x=0.;y=0.;pv=0.;ix=0.;iy=0.
            for k in range(n+1):
                x=c[0]+t*dx;y=c[1]+t*dy;z=c[2]+t*dz
                ix=min(nx-2.001,max(0.,(x-ox)*sh));iy=min(ny-2.001,max(0.,(y-oy)*sh));p=int(ix);q=int(iy);ax=ix-p;ay=iy-q
                v=z-((hz[q,p]*(1-ax)+hz[q,p+1]*ax)*(1-ay)+(hz[q+1,p]*(1-ax)+hz[q+1,p+1]*ax)*ay)
                if v<=0:
                    if k>0 and pv>0:
                        w=v/(v-pv);t-=st*w;x=c[0]+t*dx;y=c[1]+t*dy
                    break
                pv=v;t+=st
            fp=t*fov/(W/2)*st_*1.15;lv=0
            if fp>1.5:lv=1
            if fp>3:lv=2
            if fp>6:lv=3
            if fp>12:lv=4
            T=T0 if lv==0 else T1 if lv==1 else T2 if lv==2 else T3 if lv==3 else T4
            s=st_/(1<<lv);X=(x-ox)*s-.5;Y=(y-oy)*s-.5;tw=T.shape[1];th=T.shape[0];m=min(min(X,tw-X)/tw,min(Y,th-Y)/th);X=min(tw-2.001,max(0.,X));Y=min(th-2.001,max(0.,Y));p=int(X);q=int(Y);ax=X-p;ay=Y-q
            e=1.
            if m<.03:e=max(0.,m/.03)
            g=1.
            if lit>0:
                p2=min(nx-2,max(1,int((x-ox)*sh)));q2=min(ny-2,max(1,int((y-oy)*sh)));g=1+((hz[q2,p2+1]-hz[q2,p2-1])*.8+(hz[q2+1,p2]-hz[q2-1,p2])*.8)*sh*.5*lit;g=min(1.7,max(.35,g))
            for k in range(3):
                v=(T[q,p,k]*(1-ax)+T[q,p+1,k]*ax)*(1-ay)+(T[q+1,p,k]*(1-ax)+T[q+1,p+1,k]*ax)*ay
                o[j,i,k]=int(min(255.,v*e*g+(1-e)*(e0,e1,e2)[k]*(1. if e0<100 else 1.12-.25*j/H)))
    return o
class Cam:
    def __init__(s,lo,la,w,pitch,yaw=0,fov=.42):
        "w: map width in px across the frame centre; pitch: degrees above horizon"
        c=xy(lo,la);d=w/2/fov;p=math.radians(pitch);y=math.radians(yaw);s.d=d;s.fov=fov
        dirv=np.array([math.sin(y)*math.cos(p),-math.cos(y)*math.cos(p),-math.sin(p)])
        s.c=np.array([c[0],c[1],0.])-dirv*d;s.f=dirv;s.r=np.array([math.cos(y),math.sin(y),0.]);s.u=-np.cross(s.r,s.f)
        if s.u[2]<0:s.u=-s.u
    def bg(s,hz=None,lit=0.):
        m=CUR;h=m.h if hz is None else hz
        return cast(W,H,s.c,s.f,s.r,s.u,s.fov,h,float(h.max())+.01,*m.T,m.ox,m.oy,m.st,m.sh,float(lit),*((182.,160.,134.) if m.n in('tao','kf') else (70.,78.,30.) if m.n=='gold' else (52.,32.,18.)))
    def P(s,x,y,z=None):
        if z is None:z=hz_(x,y)
        d=np.array([x,y,z])-s.c;w=max(1,d@s.f);return np.array([W/2+(d@s.r)/w/s.fov*W/2,H/2-(d@s.u)/w/s.fov*W/2]),W/2/(w*s.fov)
    def L(s,Q,dz=0,flat=False):return np.array([s.P(a,b,(0 if flat else hz_(a,b))+dz)[0] for a,b in Q])
def resamp(Q,n):
    Q=np.array(Q);d=np.r_[0,np.cumsum(np.hypot(*np.diff(Q,axis=0).T))];u=np.linspace(0,d[-1],n);return np.stack([np.interp(u,d,Q[:,0]),np.interp(u,d,Q[:,1])],1)
def ll(Q):return np.array([xy(a,b) for a,b in Q])
def line(f,S,col,w,a=1.,core=(255,255,240)):
    if len(S)<2 or a<=0:return f
    m=np.zeros((H//2,W//2,3),np.uint8);q=[np.int32(np.round(S*4))]
    cv2.polylines(m,q,False,col[::-1],max(2,int(w*.9)),cv2.LINE_AA,3);g=cv2.GaussianBlur(m,(0,0),3.5)*1.0;g=cv2.addWeighted(cv2.GaussianBlur(m,(0,0),4),1.5*a,cv2.GaussianBlur(m,(0,0),13),1.6*a,0)
    f=cv2.add(f,cv2.resize(g,(W,H)));o=f.copy();q=[np.int32(np.round(S*8))];cv2.polylines(o,q,False,col[::-1],int(w),cv2.LINE_AA,3);cv2.polylines(o,q,False,core[::-1],max(1,int(w*.42)),cv2.LINE_AA,3);return mix(f,o,a)
def lying(f,C,s,lo,la,wpx,col=GOLD,a=1.,rot=0,sp=18,flat=True):
    "text lying on the map"
    if a<=0:return f
    _f=f
    T=text(s,150,col,SANS,stroke=9,sc=(40,26,14),sp=sp);th,tw=T.shape[:2];c=xy(lo,la);k=wpx/tw;r=math.radians(rot);R=np.array([[math.cos(r),-math.sin(r)],[math.sin(r),math.cos(r)]])
    z=hz_(c[0],c[1]);src=np.float32([[0,0],[tw,0],[tw,th],[0,th]]);dst=np.float32([C.P(*(c+R@((p-[tw/2,th/2])*k*np.array([1,1.25]))),z+3)[0] for p in src])
    Mx=cv2.getPerspectiveTransform(src,dst);o=cv2.warpPerspective(T,Mx,(W,H),flags=cv2.INTER_AREA);return over(f,o,0,0,a)
def tag(f,C,s,lo,la,a=1.,t=0,dy=-58,star=True):
    if a<=0:return f
    c=xy(lo,la);(x,y),_=C.P(*c)
    if star:
        m=np.zeros_like(f);k=a*(1+.12*math.sin(t*6));
        for ang,L in((0,150),(90,150),(45,60),(135,60)):
            r=math.radians(ang+6);v=np.array([math.cos(r),math.sin(r)])*L*k;cv2.line(m,(int(x-v[0]),int(y-v[1])),(int(x+v[0]),int(y+v[1])),(255,255,255),2,cv2.LINE_AA)
        cv2.circle(m,(int(x),int(y)),int(12*k)+1,(255,255,255),-1,cv2.LINE_AA);f=cv2.add(cv2.add(f,m),cv2.GaussianBlur(m,(0,0),9))
    T=text(s,38,(255,255,255),SERIF);w=T.shape[1]+22;hh=58;y+=dy;o=f.copy();cv2.rectangle(o,(int(x-w/2),int(y-hh)),(int(x+w/2),int(y)),(12,12,14),-1);cv2.fillPoly(o,[np.int32([(x-11,y),(x+11,y),(x,y+16)])],(12,12,14),cv2.LINE_AA);f=mix(f,o,a*.92);return over(f,T,x-T.shape[1]/2,y-hh/2-T.shape[0]/2-2,a)
def region(f,C,Q,col,a=1.,lift=0.,mode=.55,side=(140,100,60)):
    "raised glowing slab"
    if a<=0:return f
    B=C.L(Q,0);T=C.L(Q,lift);o=f.copy()
    sh=np.zeros((H,W),np.float32);cv2.fillPoly(sh,[np.int32(B+[14,20])],1.);sh=cv2.GaussianBlur(sh,(0,0),14);f=(f*(1-.45*a*min(1,lift/12)*sh)[...,None]).astype(np.uint8)
    for k in np.linspace(0,1,10):cv2.fillPoly(f,[np.int32(np.round((B*(1-k)+T*k)*8))],side[::-1] if a>.5 else side[::-1],cv2.LINE_AA,3) if lift>1.5 and a>.9 else None
    m=np.zeros((H,W),np.float32);cv2.fillPoly(m,[np.int32(np.round(T*8))],1.,cv2.LINE_AA,3)
    d=(T-B).mean(0);src=cv2.warpAffine(o,np.float32([[1,0,d[0]],[0,1,d[1]]]),(W,H),borderMode=cv2.BORDER_REPLICATE)
    lum=cv2.cvtColor(src,cv2.COLOR_BGR2GRAY)[...,None]/255.;c=np.array(col[::-1],np.float32)*(.45+1.15*lum);top=src*(1-mode)+c*mode;m=(m*a)[...,None];f=np.clip(f*(1-m)+top*m,0,255).astype(np.uint8)
    return line(f,np.vstack([T,T[:1]]),col,3,a*.9)
def sticker(f,C,s,lo,la,wpx,a=1.,pop=1.,lift=0,rot=0,flip=False):
    "billboard standing on map, width in map px"
    if a<=0 or pop<=0.01:return f
    c=xy(lo,la);(x,y),k=C.P(*c);sc=wpx*k/s.shape[1]*pop
    sw=s.shape[1]*sc;o=f.copy();cv2.ellipse(o,(int(x),int(y)),(int(sw*.5),max(2,int(sw*.05))),0,0,360,(20,26,24),-1,cv2.LINE_AA);f=mix(f,cv2.GaussianBlur(o,(0,0),5) if 0 else o,.4*a)
    return spr(f,s,x,y-lift*k,sc,a,rot=rot,flip=flip)
def outline(s,w=9,col=(255,250,240)):
    "white sticker border"
    p=w+4;q=cv2.copyMakeBorder(s,p,p,p,p,cv2.BORDER_CONSTANT,value=(0,0,0,0));A=q[...,3].astype(np.float32)/255;K=cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(2*w+1,)*2);D=cv2.GaussianBlur(cv2.dilate((A>.35).astype(np.float32),K),(0,0),1.2)
    o=np.zeros_like(q);al=np.maximum(D,A);o[...,:3]=(q[...,:3]*A[...,None]+np.array(col[::-1])*(1-A[...,None]));o[...,3]=al*255;return o
def crop(n):
    s=cv2.imread(I+n+'.png',-1);ys=np.where((s[...,3]>60).sum(1)>3)[0];xs=np.where((s[...,3]>60).sum(0)>3)[0];return s[ys[0]:ys[-1]+1,xs[0]:xs[-1]+1]
def sub(f,z,e,a=1.):
    ctext(f,z,W/2,975,56,a,fnt=SANS,stroke=6,sc=(20,14,8));ctext(f,e,W/2,1034,28,a,fnt=SANS,stroke=4,sc=(20,14,8));return f
