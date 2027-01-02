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

FD='/home/claude/fonts/'
OPT=[('ZhiMangXing-Regular.ttf',1.22,1),('LiuJianMaoCao-Regular.ttf',1.22,1),('MaShanZheng-Regular.ttf',1.05,1),('ZCOOLXiaoWei-Regular.ttf',1.0,0),('WDXLLubrifontSC-Regular.ttf',1.06,0),('LongCang-Regular.ttf',1.2,1)]
def art(f,items,path,wear=.5,seed=3):
    "items: (char, size, centre x, centre y, tilt); white letters, lightly eroded like carved rock"
    H_,W_=f.shape[:2];A=Image.new('L',(W_,H_))
    for c,z,x,y,t in items:
        F=ImageFont.truetype(path,int(z));b=F.getbbox(c);w,h=b[2]-b[0],b[3]-b[1];g=Image.new('L',(int(z*2.2),)*2);ImageDraw.Draw(g).text((z*1.1-w/2-b[0],z*1.1-h/2-b[1]),c,255,font=F);g=g.rotate(t,resample=Image.BICUBIC);l=Image.new('L',(W_,H_));l.paste(g,(int(x-z*1.1),int(y-z*1.1)));A=Image.fromarray(np.maximum(np.asarray(A),np.asarray(l)))
    A=np.asarray(A,np.float32)/255;r=np.random.RandomState(seed);N=lambda a,b:cv2.resize(r.randn(H_//a+2,W_//b+2).astype(np.float32),(W_,H_),interpolation=cv2.INTER_CUBIC)
    n=.55*N(3,9)+.5*N(8,26)+.35*N(2,2);e=np.clip((n-1.25)*2.2,0,1)*wear;M=A*(1-e);S=np.clip(cv2.GaussianBlur(np.roll(A,(6,2),(0,1)),(0,0),5)*1.5+cv2.GaussianBlur(A,(0,0),26)*1.1,0,1)*.78
    y=np.linspace(0,1,H_)[:,None,None];sh=np.clip(A-np.roll(cv2.GaussianBlur(A,(0,0),2),(3,3),(0,1)),0,1)[...,None];c=np.array([244,250,254])*(1-.05*N(40,60)[...,None]*.5)+sh*20;f=f*(1-S[...,None]);return (f*(1-M[...,None])+c*M[...,None]).clip(0,255).astype(np.uint8)
def tall_title(f,p,k,brushy):
    if brushy:I=[('开',318*k,250,222,3),('封',262*k,545,262,-2),('地',286*k,842,214,2),('下',330*k,1150,262,-3)]
    else:I=[('开',268*k,265,222,0),('封',268*k,565,222,0),('地',268*k,865,222,0),('下',268*k,1165,222,0)]
    t='为什么叠着六座古城？';z=(132 if brushy else 118)*k;zz=[.92,.92,.86,1.14,.92,1.22,1.10,1.02,1.10,.95] if brushy else [1]*10;w=[z*(.90 if brushy else 1.05)*q for q in zz];x=720-sum(w)/2
    for n,(c,q) in enumerate(zip(t,zz)):I.append((c,z*q,x+w[n]/2+(-10 if c=='？' else 0),482+((-8,8)[n%2] if brushy else 0),(2,-2)[n%2] if brushy else 0));x+=w[n]
    return art(f,I,FD+p,.55 if brushy else .35)
if __name__=='__main__' and V=='a':
    a=compose(1440,1920,img,1.50,.62,-.10,1290,60,46,1);a=dark(cool(a,420,820),640,.40);np.save('/tmp/abase.npy',a);R=[]
    for n,(p,k,b_) in enumerate(OPT):
        f=tall_title(a.copy(),p,k,b_)[:960];f=cv2.resize(f,(720,480),interpolation=cv2.INTER_AREA);cv2.circle(f,(44,444),30,(40,40,210),-1,cv2.LINE_AA);cv2.putText(f,str(n+1),(32,458),cv2.FONT_HERSHEY_SIMPLEX,1.3,(255,255,255),3,cv2.LINE_AA);R.append(cv2.copyMakeBorder(f,4,4,4,4,cv2.BORDER_CONSTANT,value=(255,255,255)))
    cv2.imwrite('/home/claude/cover/font_options.jpg',np.vstack([np.hstack(R[i:i+2]) for i in(0,2,4)]),[1,93])
