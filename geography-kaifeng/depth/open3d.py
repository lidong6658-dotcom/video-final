import sys;sys.path.insert(0,'/home/claude/film')
import numpy as np,cv2,math,subprocess,json
from numba import njit,prange
from lib import text,over,ctext,ss,lerp,keys,mix,CREAM,GOLD,INK,SANS,person,spr
W,H=1920,1080;I='/home/claude/mat/i/'
@njit(fastmath=True,inline='always')
def smp(D,u,v):
    p=int(u);q=int(v);a=u-p;b=v-q;return (D[q,p]*(1-a)+D[q,p+1]*a)*(1-b)+(D[q+1,p]*(1-a)+D[q+1,p+1]*a)*b
@njit(fastmath=True)
def hit(D,X,Y,tx,ty,tz,fx,fy,w,h,W,H,N,d0):
    pd=d0;u=v=0.;d=d0
    for k in range(N+1):
        d=d0*(1-k/N);s=1-tz*d;u=min(w-2.,max(0.,((X-fx)*s+fx+tx*d+1)*.5*w));v=min(h-2.,max(0.,(((Y-fy)*s+fy+ty*d)*W/H+1)*.5*h))
        if smp(D,u,v)>=d:
            lo,hi=d,pd
            for _ in range(6):
                e=.5*(lo+hi);s=1-tz*e;u=min(w-2.,max(0.,((X-fx)*s+fx+tx*e+1)*.5*w));v=min(h-2.,max(0.,(((Y-fy)*s+fy+ty*e)*W/H+1)*.5*h))
                if smp(D,u,v)>=e:lo=e
                else:hi=e
            return u,v,lo
        pd=d
    return u,v,0.
@njit(parallel=True,fastmath=True)
def warp(img,D,bi,Db,ED,tx,ty,tz,fx,fy,zo,W,H):
    o=np.zeros((H,W,3),np.uint8);h,w=D.shape
    for j in prange(H):
        for i in range(W):
            X=(i-W/2)/(W/2)/zo+fx;Y=(j-H/2)/(W/2)/zo+fy;u,v,d=hit(D,X,Y,tx,ty,tz,fx,fy,w,h,W,H,110,1.);S=img
            e=min(1.,max(0.,(smp(ED,u,v)-.035)/.03))
            p=int(u);q=int(v);a=u-p;b=v-q;c0=(S[q,p,0]*(1-a)+S[q,p+1,0]*a)*(1-b)+(S[q+1,p,0]*(1-a)+S[q+1,p+1,0]*a)*b;c1=(S[q,p,1]*(1-a)+S[q,p+1,1]*a)*(1-b)+(S[q+1,p,1]*(1-a)+S[q+1,p+1,1]*a)*b;c2=(S[q,p,2]*(1-a)+S[q,p+1,2]*a)*(1-b)+(S[q+1,p,2]*(1-a)+S[q+1,p+1,2]*a)*b
            if e>0:
                u,v,d=hit(Db,X,Y,tx,ty,tz,fx,fy,w,h,W,H,90,1.);S=bi;p=int(u);q=int(v);a=u-p;b=v-q;k0=(S[q,p,0]*(1-a)+S[q,p+1,0]*a)*(1-b)+(S[q+1,p,0]*(1-a)+S[q+1,p+1,0]*a)*b;k1=(S[q,p,1]*(1-a)+S[q,p+1,1]*a)*(1-b)+(S[q+1,p,1]*(1-a)+S[q+1,p+1,1]*a)*b;k2=(S[q,p,2]*(1-a)+S[q,p+1,2]*a)*(1-b)+(S[q+1,p,2]*(1-a)+S[q+1,p+1,2]*a)*b
                c0=c0*(1-e)+k0*e;c1=c1*(1-e)+k1*e;c2=c2*(1-e)+k2*e
            o[j,i,0]=int(c0);o[j,i,1]=int(c1);o[j,i,2]=int(c2)
    return o
@njit
def push_bg(img,D,R):
    "each pixel near a nearer object takes the picture from just outside that object, mirrored"
    h,w=D.shape;o=img.copy();B=D.copy()
    for y in range(h):
        for x in range(w):
            m=D[y,x];bx=x;by=y;bd=1e9
            for k in range(24):
                a=k*math.pi/12;dx,dy=math.cos(a),math.sin(a);lim=D[y,x]-.045
                for r in range(2,R,2):
                    X,Y=int(x+dx*r),int(y+dy*r)
                    if X<0 or Y<0 or X>=w or Y>=h:break
                    if D[Y,X]<lim:
                        if r<bd:
                            X2=min(w-1,max(0,int(x+dx*(2*r+3))));Y2=min(h-1,max(0,int(y+dy*(2*r+3))));bd=r;q=D[Y,X]
                            if D[Y2,X2]<lim:bx,by=X2,Y2
                            else:bx,by=min(w-1,max(0,int(X+dx*3))),min(h-1,max(0,int(Y+dy*3)))
                            m=min(D[by,bx],q)
                        break
            o[y,x]=img[by,bx];B[y,x]=m
    return o,B
_c={}
def pic(n):
    if n not in _c:
        a=cv2.imread(I+n+'.png')[...,:3];a=cv2.resize(a,None,fx=1.6,fy=1.6,interpolation=cv2.INTER_LANCZOS4);b=cv2.GaussianBlur(a,(0,0),1.4);a=cv2.addWeighted(a,1.5,b,-.5,0);d=np.load(n+'.npy').astype(np.float32);d=cv2.dilate(d,np.ones((3,3)));d=cv2.GaussianBlur(d,(0,0),.8);d=np.clip(cv2.resize(d,(a.shape[1],a.shape[0])),0,1).astype(np.float32);bi,Db=push_bg(a,d,46);bi=cv2.GaussianBlur(bi,(0,0),1.1);Db=cv2.GaussianBlur(cv2.erode(Db,np.ones((9,9))),(0,0),4);k=np.ones((5,5));ED=cv2.GaussianBlur(cv2.dilate(d,k)-cv2.erode(d,k),(0,0),1.);_c[n]=(a,d,bi,Db,ED)
    return _c[n]
def fly(n,u,a,b):
    p=[lerp(x,y,u) for x,y in zip(a,b)];return warp(*pic(n),*p,W,H)
G='/home/claude/geo/seq/'
def ge(n,i):
    k=int(i);a=cv2.imread(f'{G}{n}/f-{k:06d}.jpg')
    if a is None:
        import os;l=sorted(os.listdir(G+n));a=cv2.imread(G+n+'/'+l[min(len(l)-1,max(0,k))])
    return cv2.resize(a,(W,H))
def soil(t,u):
    "fall through sand and rubble"
    im=cv2.imread(I+('D01_sand.png'))[...,:3];im2=cv2.imread(I+'D02_culture.png')[...,:3]
    if 'S' not in _c:
        L=[]
        for k in range(3):
            for s in(im,im2):s=cv2.resize(s,(W,int(W*s.shape[0]/s.shape[1])));L.append(s[:,::-1] if k%2 else s)
        S=np.concatenate(L,0);n=60
        _c['S']=S
    S=_c['S'];y=int(u*(len(S)-H-2));f=S[y:y+H].copy();v=int(90*math.sin(math.pi*min(1,max(0,u))))
    if v>2:f=cv2.blur(f,(1,v))
    return f
SUB=[x for x in json.load(open('/home/claude/v2/subs.json')) if x[0]<13.4]
def dust(f,t,a):
    r=np.random.RandomState(2);o=f.copy()
    for k in range(120):x=(r.rand()*W+40*math.sin(t+k))%W;y=(r.rand()*H-t*(60+90*r.rand())*3)%H;cv2.circle(o,(int(x),int(y)),int(2+r.rand()*7),(120,170,205),-1,cv2.LINE_AA)
    return mix(f,o,a)
def frame(t):
    e=lambda a,b:ss(t,a,b);l=lambda a,b:min(1,max(0,(t-a)/(b-a)))
    def sc(k):
        if k==0:return ge('E01',lerp(0,345,ss(t,0,3.5)))
        if k==1:f=ge('E11',lerp(215,330,l(3.3,5.3)));z=1+1.6*l(4.6,5.4)**2.5;M=cv2.getRotationMatrix2D((W/2,H*.62),0,z);f=cv2.warpAffine(f,M,(W,H),flags=cv2.INTER_CUBIC,borderMode=cv2.BORDER_REFLECT).astype(np.float32)/255;f=f**.68*np.array([.84,.98,1.06]);return (np.clip(f,0,1)*255).astype(np.uint8)
        if k==2:return dust(soil(t,l(5.1,6.9)),t,.7)
        if k==3:return fly('C03_city_inside',l(6.5,8.5)**.8,(0,-.13,-.02,0,.03,1.10),(0,.03,.36,0,.03,1.12))
        if k==4:return fly('C04_mudplain',l(8.1,10.5),(-.16,-.06,.05,0,-.05,1.10),(.10,.02,.38,0,-.05,1.14))
        return fly('C01_daliang',l(10.1,13.4),(.18,.10,.0,0,0,1.10),(-.12,-.10,.42,.05,-.05,1.14))
    S=[(0,0),(3.3,.35),(5.1,.28),(6.55,.4),(8.15,.35),(10.15,.4)];k=max(i for i,(a,_) in enumerate(S) if t>=a);f=sc(k);a,d=S[k]
    if k and t<a+d:f=mix(sc(k-1),f,ss(t,a,a+d))
    y,x=np.mgrid[0:H,0:W];f=(f*(1.02-.5*((x/W-.5)**2+(y/H-.5)**2))[...,None]).clip(0,255).astype(np.uint8)
    for s,b,lab in((3.7,5.0,'今天的开封'),(6.9,8.1,'地下 · 古开封（想象图）')):
        if s<t<b:q=min(e(s,s+.25),1-e(b-.2,b));T=text(lab,54,CREAM,stroke=6,sc=INK);f=over(f,T,90,90,q)
    if t>10.6:q=e(10.7,11.1);f=ctext(f,'开封地下',W/2,125,128,q,col=GOLD,stroke=10,sc=INK);q=e(11.2,11.6);f=ctext(f,'为什么叠着六座古城？',W/2,245,76,q,col=CREAM,stroke=9,sc=INK)
    for s,b,z,en,_ in SUB:
        if s<=t<b:f=ctext(f,z,W/2,958,54,fnt=SANS,stroke=5,sc=(16,12,8));f=ctext(f,en,W/2,1018,29,fnt=SANS,stroke=3,sc=(16,12,8));break
    if t<5.1:f=over(f,text('Google Earth · Airbus / Maxar / CNES / Landsat Copernicus',20,(225,225,220),SANS,stroke=2,sc=(20,20,20)),24,H-34,.8)
    return f
if __name__=='__main__':
    if sys.argv[1]=='p':
        A=[cv2.resize(frame(float(t)),(800,450),interpolation=cv2.INTER_AREA) for t in sys.argv[2:]];cv2.imwrite('/tmp/o.jpg',np.vstack([np.hstack(A[i:i+2]) for i in range(0,len(A)//2*2,2)]))
    else:
        p=subprocess.Popen('ffmpeg -y -loglevel error -f rawvideo -pix_fmt bgr24 -s 1920x1080 -r 30 -i - -ss 0 -t 13.4 -i /home/claude/v2/mix.wav -c:v libx264 -crf 17 -pix_fmt yuv420p -c:a aac -b:a 256k -shortest -movflags +faststart /home/claude/kaifeng_opening_3d.mp4'.split(),stdin=subprocess.PIPE)
        for i in range(402):p.stdin.write(frame(i/30).tobytes())
        p.stdin.close();p.wait()
