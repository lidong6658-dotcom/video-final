import sys;sys.argv=['x','a'];sys.path.insert(0,'/home/claude/v3')
src=open('/home/claude/cover/cv3.py').read();src=src.replace('A=lay(fat);O=lay(fat+ol)','A=np.maximum(lay(fat),lay(0));O=np.maximum(lay(fat+ol),A)');exec(src[:src.index("a=cover(1440")])
import rest as RR
from film3 import cam_,use,xy,HH,near,ss
import stage2 as ST
O='/home/claude/cover/'
def skyimg(W,h):
    s=cv2.imread(KFD+'G09_breach_v2.png')[...,:3].astype(np.float32);s=s[:int(s.shape[0]*.17)];k=max(W/s.shape[1],h/s.shape[0]);s=cv2.resize(s,(int(s.shape[1]*k),int(s.shape[0]*k)),interpolation=cv2.INTER_CUBIC);x=(s.shape[1]-W)//2;s=cv2.GaussianBlur(s,(0,0),2.5)[:h,x:x+W];l=s.mean(2,keepdims=True);l=(l-l.min())/(l.max()-l.min());y=np.linspace(0,1,h)[:,None,None]
    return (np.array([62,44,26])*(1-y)+np.array([96,150,214])*y**1.6)*(.45+.95*l)+np.array([30,96,190])*np.clip(y-.55,0,1)**1.4*1.6
def compose(W,H,img,sc0,cxf,y0f,cut,lab,lx,names,warm=1.):
    "photographic land above, cut earth below"
    A=cv2.imread(KFD+img+'.png')[...,:3].astype(np.float32);k=sc0*W/A.shape[1];A=cv2.resize(A,None,fx=k,fy=k,interpolation=cv2.INTER_CUBIC);A=sharp(A,.55);X=int((A.shape[1]-W)*cxf);Y=int(y0f*A.shape[0]);out=np.zeros((H,W,3),np.float32);B_=A[max(0,Y):,X:X+W];pad=max(0,-Y);top=np.repeat(B_[:1],pad,0) if pad else B_[:0]
    if pad:top=cv2.GaussianBlur(np.vstack([B_[:pad][::-1]]),(0,0),6)
    G=np.vstack([top,B_])[:cut+60];out[:len(G)]=G;y=np.arange(H)[:,None,None]
    f=out[:cut+60]/255;f=np.clip(f,0,1)**.92;f=f*f*(3-2*f)*.45+f*.55;hs=cv2.cvtColor(f.astype(np.float32),cv2.COLOR_BGR2HSV);hs[...,1]=np.clip(hs[...,1]*1.38,0,1);f=cv2.cvtColor(hs,cv2.COLOR_HSV2BGR)*np.array([.90,1.0,1.10])*1.10;out[:cut+60]=f.clip(0,1)*255
    # cut face
    r=np.random.RandomState(8);y,x=np.mgrid[0:H,0:W].astype(np.float32);sm=lambda v,s=9:cv2.GaussianBlur(v.astype(np.float32)[None],(0,0),s)[0];nz=lambda s,a_:np.interp(np.arange(W),np.arange(0,W+s,s),r.randn(len(np.arange(0,W+s,s))))*a_
    ed=cut+sm(nz(50,5)+nz(300,9),6);E=beds(H-cut+80,37,(104,164,214),thin=(5,34),con=.42,w=W);idx=np.clip(y-cut+30,0,len(E)-1).astype(int);soilc=E[idx,x.astype(int)]*(.86-.34*np.clip((y-cut)/(H-cut),0,1))[...,None];m_=np.clip((y-ed)/2,0,1)[...,None];out=out*(1-.5*np.exp(-np.clip(ed-y,0,999)/26)*(y<ed))[...,None] if 0 else out;out=out*(1-m_)+soilc*m_;out*=1-.45*(np.exp(-np.abs(y-ed)/9)*(y>ed))[...,None]
    e=np.exp(-((y-ed)/2.4)**2)[...,None];out=out*(1-.9*e)+np.array([150,222,255])*.9*e;out+=(np.exp(-np.abs(y-ed)/24)*.5)[...,None]*np.array([22,92,168])
    first=int((H-cut)*.07);hh=(H-cut-first-12)/6;gap=hh*.24;cs=[]
    for q,(p,n,d,cy,z,cxx) in enumerate(LY):
        t0=cut+first+q*hh;b0=t0+hh-gap;A=sharp(cv2.imread(p)[...,:3].astype(np.float32));sc=W/A.shape[1]*(1 if W<1500 else .82);A=cv2.resize(A,None,fx=sc,fy=sc,interpolation=cv2.INTER_CUBIC)
        if A.shape[1]<W:A=np.hstack([A,A[:,::-1]])
        A=grade(A,.80,1.25,1.12);cc=int(A.shape[0]*cy-(b0-t0)/2);top=t0+sm(nz(70,3)+nz(260,5));bot=b0+sm(nz(60,3)+nz(220,4));pic=A[np.clip(y-t0+cc,0,A.shape[0]-1).astype(int),np.clip(x,0,A.shape[1]-1).astype(int)];mk=np.clip((y-top)/2,0,1)*np.clip((bot-y)/2,0,1);ins=1-.7*np.exp(-np.clip(y-top,0,999)/10);pic=pic*ins[...,None]*np.array([.86,.98,1.08]);out=out*(1-mk[...,None])+pic*mk[...,None]
        ln=np.exp(-((y-bot)/1.8)**2)*.9+.6*np.exp(-((y-top)/1.3)**2);gg=np.exp(-np.abs(y-bot)/11)*.45;out=out+gg[...,None]*np.array([22,92,168])*.7;out=out*(1-.8*ln.clip(0,1)[...,None])+np.array([120,206,250])*.8*ln.clip(0,1)[...,None];cs.append((t0,b0))
    for t0,b0 in cs:out*=1-(.72*np.clip(1-(x-lx)/(lab*5.2),0,1)**.8*np.clip((y-t0)/12,0,1)*np.clip((b0-y)/12,0,1))[...,None]
    v=1-.40*np.clip(np.hypot((x/W-.5)*1.1,(y/H-.5)*.9)-.38,0,1)*1.6;out=(out*v[...,None]).clip(0,255)
    for q,(t0,b0) in enumerate(cs):
        n,d=LY[q][1:3];c=(t0+b0)/2;out=sput(out,n,int(lab*.92),c-lab*.70,x=lx);D=text(d.replace('地下 ','').replace('地下',''),int(lab*.50),(255,255,255),SANS,stroke=4,sc=(8,14,24));out=put(out,D,lx+lab*2.25,c-D.shape[0]/2)
    return out.clip(0,255).astype(np.uint8)
def mark(f,p,z):
    o=f.copy();x,y=p
    for rr,cw in((z*.62,3),(z*.40,4)):cv2.circle(o,(int(x*8),int(y*8)),int(rr*8),(255,255,255),cw,cv2.LINE_AA,3)
    cv2.circle(o,(int(x*8),int(y*8)),int(z*.24*8),(30,36,232),-1,cv2.LINE_AA,3);B=big('开封',z,fat=2,sh=8,ol=6);return put(o,B,x+z*.75-80,y-z*.62-50)
WT=dict(top=(255,255,255),bot=(255,255,255));YL=dict(top=(255,240,40),bot=(255,214,0))
def sub(f,s,z,cx,y):T=text(s,z,(255,255,255),SANS,stroke=6,sc=(8,12,18),sp=int(z*.14));return put(f,T,cx-T.shape[1]/2,y)

def song(s_,z,sp=0,sh=1.):
    F=ImageFont.truetype(SERIF,z,index=2);P=int(z*.5)+30;w=int(sum(F.getlength(c)+sp for c in s_)-sp)+2*P;h=int(z*1.5)+2*P;m=Image.new('L',(w,h));d=ImageDraw.Draw(m);x=P
    for c in s_:d.text((x,P),c,255,font=F);x+=F.getlength(c)+sp
    A=np.asarray(m,np.float32)/255;S=np.clip(cv2.GaussianBlur(np.roll(A,(z//40+1,0),(0,1)),(0,0),max(2,z/34))*1.5+cv2.GaussianBlur(A,(0,0),max(4,z/7))*1.2,0,1)*.80*sh;al=A+S*(1-A);o=np.zeros((h,w,4),np.uint8);o[...,:3]=(np.array([250,254,255])*A[...,None]+np.array([14,12,8])*(1-A[...,None])*S[...,None]*0)/np.maximum(al,1e-3)[...,None]*1. if 0 else np.clip(np.array([248,252,255])*(A/np.maximum(al,1e-3))[...,None],0,255);o[...,3]=al*255;return o,P
def sput(f,s_,z,y,cx=None,x=None,sp=0,shift=0):
    T,P=song(s_,z,sp);X=(cx-T.shape[1]/2+shift) if cx is not None else x-P;return over(f,T,X,y-P,1.)
def dark(f,h,k):
    d=np.clip(np.arange(f.shape[0])/h,0,1)[:,None,None];return (f*(k+(1-k)*d**1.5)).astype(np.uint8)

def cool(f,y0,y1):
    "blue distance, warm foreground"
    d=np.clip((np.arange(f.shape[0])-y0)/(y1-y0),0,1)[:,None,None];c=f.astype(np.float32)*np.array([1.34,1.06,.82]);l=c.mean(2,keepdims=True);c=c*.86+l*.14;return (f*d+c*(1-d)).clip(0,255).astype(np.uint8)
img='G13_loess_gullies'
a=compose(1440,1920,img,1.50,.62,-.10,1290,60,46,1);a=dark(cool(a,420,820),620,.42);a=sput(a,'开封地下，',250,78,cx=720,sp=14,shift=62);a=sput(a,'为什么叠着六座古城？',126,400,cx=720,sp=6,shift=22)
b=compose(1920,1080,img,1.0,.5,-.02,690,42,52,1);b=dark(cool(b,250,470),330,.46);b=sput(b,'开封地下，',150,22,cx=960,sp=16,shift=38);b=sput(b,'为什么叠着六座古城？',104,206,cx=960,sp=10,shift=20)
cv2.imwrite(O+'kaifeng_cover_3x4.png',a);cv2.imwrite(O+'kaifeng_cover_16x9.png',b)
t=np.zeros((800,230,3),np.uint8);t[20:260,25:205]=cv2.resize(a,(180,240),interpolation=cv2.INTER_AREA);t[300:422,7:223]=cv2.resize(b,(216,122),interpolation=cv2.INTER_AREA)
cv2.imwrite('/tmp/cov.jpg',np.hstack([cv2.resize(a,(600,800),interpolation=cv2.INTER_AREA),cv2.resize(b,(1422,800),interpolation=cv2.INTER_AREA),t]))
