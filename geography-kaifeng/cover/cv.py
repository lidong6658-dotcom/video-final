import sys;sys.path.insert(0,'/home/claude/v3')
import numpy as np,cv2,math
from rest import beds,KFD,brush,text,SERIF,SANS,BR,over,soilS
from PIL import Image,ImageDraw,ImageFont
IM=[('G04_qing_city','清','3 米',.16),('G10_city_bowl','明','5～6 米',.12),('G03_jin_city','金','约 6 米',.16),('G01_song_city','北宋','8～10 米',.14),('G02_tang_city','唐','10～12 米',.16),('G17_daliang','战国','12～14 米',.30)]
soil=beds(900,21,(120,184,232),thin=(5,34),con=.4)
def big(s,z,path=BR,fat=0,top=(255,246,214),bot=(226,160,52),sh=16,sp=0):
    "large lettering with gradient, dark outline and shadow"
    F=ImageFont.truetype(path,z,index=2 if path.endswith('ttc') else 0);w=int(sum(F.getlength(c)+sp for c in s))+160;h=int(z*1.35)+120
    def lay(st):
        m=Image.new('L',(w,h));d=ImageDraw.Draw(m);x=80
        for c in s:d.text((x,50),c,255,font=F,stroke_width=st);x+=F.getlength(c)+sp
        return np.asarray(m,np.float32)/255
    A=lay(fat);O=lay(fat+max(4,z//28));S=cv2.GaussianBlur(np.roll(O,(z//22,z//40),(0,1)),(0,0),sh);yy=np.where(A.max(1)>.3)[0];g=np.clip((np.arange(h)-yy[0])/(yy[-1]-yy[0]),0,1)[:,None,None];c=np.array(top[::-1])*(1-g)+np.array(bot[::-1])*g;c=c*np.ones((1,w,1))
    e=np.clip(A-np.roll(cv2.GaussianBlur(A,(0,0),2),(3,3),(0,1)),0,1)[...,None];c=np.clip(c+e*90,0,255);col=c*A[...,None]+np.array([10,20,34])*(1-A[...,None]);al=np.clip(O+S*.9*(1-O),0,1);o=np.zeros((h,w,4),np.uint8);o[...,:3]=col;o[...,3]=al*255;return o
def put(f,T,x,y,a=1.):return over(f,T,x,y,a)
def slab(f,k,cx,y,w,hh,th,inset,dim):
    "city on a slice of ground: y = top of the rear edge"
    n,_,_,crop=IM[k];a=cv2.imread(KFD+n+'.png')[...,:3];H0,W0=a.shape[:2];a=a[int(H0*crop):int(H0*(.99 if k<5 else .95))];a=cv2.resize(a,None,fx=1.6,fy=1.6,interpolation=cv2.INTER_CUBIC).astype(np.float32);a=cv2.addWeighted(a,1.45,cv2.GaussianBlur(a,(0,0),2),-.45,0).clip(0,255)/255
    hs=cv2.cvtColor(a,cv2.COLOR_BGR2HSV);hs[...,1]=np.clip(hs[...,1]*1.25,0,1);a=cv2.cvtColor(hs,cv2.COLOR_HSV2BGR);a=(a**.80*1.12*dim).clip(0,1)*255;h,ww=a.shape[:2]
    x0,x1=cx-w/2,cx+w/2;D=np.float32([[x0+inset,y],[x1-inset,y],[x1,y+hh],[x0,y+hh]]);M=cv2.getPerspectiveTransform(np.float32([[0,0],[ww,0],[ww,h],[0,h]]),D);FH,FW=f.shape[:2]
    # shadow under the slab
    s=np.zeros((FH,FW),np.float32);cv2.fillPoly(s,[np.int32([[x0-10,y+hh*.4],[x1+10,y+hh*.4],[x1+6,y+hh+th+34],[x0-6,y+hh+th+34]])],1.);f=f*(1-.72*cv2.GaussianBlur(s,(0,0),22)[...,None])
    P=cv2.warpPerspective(a,M,(FW,FH),flags=cv2.INTER_AREA);m=np.zeros((FH,FW),np.float32);cv2.fillPoly(m,[np.int32(D*8)],1.,cv2.LINE_AA,3);f=f*(1-m[...,None])+P*m[...,None]
    r=np.random.RandomState(k);bx=np.linspace(x0,x1,60);by=y+hh+th+r.randn(60)*th*.07;by[0]=by[-1]=y+hh+th*.9;Q=np.vstack([[[x0,y+hh],[x1,y+hh]],np.stack([bx,by],1)[::-1]]);m=np.zeros((FH,FW),np.float32);cv2.fillPoly(m,[np.int32(Q*8)],1.,cv2.LINE_AA,3)
    T=np.zeros_like(f);yy=int(y+hh);z=int(min(FH-yy,th*1.4));S=cv2.resize(soil[k*110:k*110+220],(int(w)+4,220))
    S=S[:z] if z<=220 else S;X=int(x0)-1;xa=max(0,X);xb=min(FW,X+S.shape[1]);T[yy:yy+len(S),xa:xb]=S[:,xa-X:xb-X]*np.linspace(1.15,.55,len(S))[:,None,None]*(.55+.5*dim);f=f*(1-m[...,None])+T*m[...,None]
    g=np.zeros((FH,FW),np.float32);cv2.polylines(g,[np.int32(D*8)],True,1.,3,cv2.LINE_AA,3);cv2.line(g,(int(x0),int(y+hh)),(int(x1),int(y+hh)),1.,4,cv2.LINE_AA);gl=cv2.GaussianBlur(g,(0,0),9)*2.2;f=f+gl[...,None]*np.array([30,110,190]);f=f*(1-g[...,None]*.9)+np.array([150,222,255])*g[...,None]*.9;return f.clip(0,255)
def base(W,H,hz):
    e=beds(H-hz+40,33,(70,108,142),thin=(6,60),con=.3,w=W)[:H-hz];f=np.zeros((H,W,3),np.float32);s=cv2.imread(KFD+'G09_breach_v2.png')[...,:3];s=s[:int(s.shape[0]*.17)];s=cv2.GaussianBlur(cv2.resize(s,(W,hz+30),interpolation=cv2.INTER_CUBIC),(0,0),3).astype(np.float32)[:hz];y=np.linspace(0,1,hz)[:,None,None]
    f[:hz]=(s*.55)*np.array([.95,.86,.80])*(.45+.55*y)+np.array([24,92,170])*np.clip(y-.35,0,1)**1.5*1.3;f[hz:]=e*np.linspace(.62,.26,H-hz)[:,None,None];return f
def glow(f,cx,cy,rx,ry,c):
    H,W=f.shape[:2];y,x=np.mgrid[0:H,0:W];return f+np.exp(-(((x-cx)/rx)**2+((y-cy)/ry)**2))[...,None]*np.array(c)
def tag(s,z,pad=18):
    T=text(s,z,(255,240,214),SERIF,stroke=0,sp=int(z*.12));h,w=T.shape[0]+pad,T.shape[1]+pad*2;o=np.zeros((h,w,4),np.uint8);o[...,:3]=(28,36,176);o[...,3]=250;c=over(o[...,:3].copy(),T,pad,pad//2,1.);o[...,:3]=c;return o
def labels(f,x,ys,z1,z2,side=1):
    for k,y in enumerate(ys):
        n,d=IM[k][1:3];B=big(n,z1,fat=1,sh=8);D=text('地下 '+d if k==0 else d,z2,(255,236,190),SANS,stroke=5,sc=(8,16,26));f=put(f,B,x-80,y-50);f=put(f,D,x+4,y+z1*1.02)
    return f
def tall_():
    W,H=1440,1920;f=base(W,H,640);f=glow(f,W*.45,1200,760,700,(20,58,96));ys=[610+k*196 for k in range(6)]
    for k in range(5,-1,-1):f=slab(f,k,W*.435,ys[k],1130-0*k,206,46,150,1.-.05*k)
    f=labels(f,1210,[y+82 for y in ys],84,36);f=f.clip(0,255).astype(np.uint8)
    A=big('开封地下',230,fat=3,top=(255,255,250),bot=(238,220,190),sp=6);B=big('叠着六座城',258,fat=5,sp=0);f=put(f,A,(W-A.shape[1])/2,28);f=put(f,B,(W-B.shape[1])/2,268);return f
def wide_():
    W,H=1920,1080;f=base(W,H,250);f=glow(f,1260,640,620,460,(20,58,96));ys=[70+k*150 for k in range(6)]
    for k in range(5,-1,-1):f=slab(f,k,1235,ys[k],800,166,36,112,1.-.05*k)
    f=labels(f,1690,[y+60 for y in ys],66,29)
    y,x=np.mgrid[0:H,0:W];f=f*(1-.62*np.clip(1-x/800,0,1)**.7)[...,None];f=f.clip(0,255).astype(np.uint8)
    A=big('开封地下',190,fat=3,top=(255,255,250),bot=(238,220,190),sp=2);B=big('叠着',232,fat=5);C=big('六座城',232,fat=5);f=put(f,A,-20,120);f=put(f,B,-20,340);f=put(f,C,-20,590);return f
def finish(f):
    H,W=f.shape[:2];y,x=np.mgrid[0:H,0:W];v=1-.34*np.clip(np.hypot((x/W-.5)*1.3,(y/H-.5)*1.3)-.35,0,1)**1.3*1.6;return (f*v[...,None]).clip(0,255).astype(np.uint8)
a=tall_();b=wide_()
cv2.imwrite('kaifeng_cover_3x4.png',a);cv2.imwrite('kaifeng_cover_16x9.png',b)
h=1080;cv2.imwrite('/tmp/cov.jpg',np.hstack([cv2.resize(a,(810,1080),interpolation=cv2.INTER_AREA),b]))
