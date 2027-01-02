import sys,subprocess,json
sys.path[:0]=['/home/claude/v2']
from film2 import *
import stage2 as ST
G_='/home/claude/gold/'
m=ST.MS();m.ox,m.oy,m.st,m.sh=[float(v) for v in np.load(G_+'m.npy')];m.h=np.ascontiguousarray(np.load(G_+'h.npy'));m.n='gold';m.T=[np.asarray(np.load(G_+f'mip{k}.npy',mmap_mode='r')) for k in range(5)];ST.SET['gold']=m
BR='/home/claude/fonts/MaShanZheng-Regular.ttf'
G1=(255,222,140);G0=(214,160,70);CINN=(190,44,30)
def brush(s,z):
    "gold brush lettering with a light edge and a soft shadow"
    T=text(s,z,(255,255,255),BR,stroke=0,sp=int(z*.04));A=T[...,3].astype(np.float32)/255;h,w=A.shape;p=24;A=np.pad(A,p)
    y=np.linspace(0,1,A.shape[0])[:,None];c=np.stack([np.interp(y,[.15,.5,.85],v) for v in((150,110,52),(214,176,104),(255,232,178))],-1)*np.ones((1,A.shape[1],1))
    r=np.random.RandomState(1);n=cv2.GaussianBlur(r.randn(*A.shape).astype(np.float32),(0,0),2);n/=n.std();c=c*(1+.05*n[...,None]);e=A-np.roll(cv2.GaussianBlur(A,(0,0),1.5),(2,2),(0,1));c=c+np.clip(e,0,1)[...,None]*70
    S=np.roll(cv2.GaussianBlur(A,(0,0),6),(5,4),(0,1))*.85;al=A+S*(1-A);o=np.zeros(A.shape+(4,),np.uint8);o[...,:3]=np.clip(c*(A/np.maximum(al,1e-4))[...,None],0,255);o[...,3]=np.clip(al*255,0,255);return o
def seal(s,z=30):
    n=len(s);o=np.zeros((z*n+22,z+22,4),np.uint8);o[...,:3]=CINN[::-1];o[...,3]=245
    for k,c in enumerate(s):
        T=text(c,z,(255,236,214),SERIF);f=o[...,:3].copy();f=over(f,T,(z+22-T.shape[1])//2,11+k*z+(z-T.shape[0])//2,1.);o[...,:3]=f
    cv2.rectangle(o,(4,4),(o.shape[1]-5,o.shape[0]-5),(214,236,255,255),1);return o
_k={}
def memo(k,fn):
    if k not in _k:_k[k]=fn()
    return _k[k]
def lab(f,C,s,lo,la,a,z=36,dx=22,dy=-4,dot=True,t=0,col=(255,246,226),z0=3):
    if a<=0:return f
    (x,y),_=C.P(*xy(lo,la));T=memo((s,z,col),lambda:text(s,z,col,SERIF,stroke=4,sc=(22,30,26)))
    if dot:
        o=f.copy()
        for q in range(2):
            u=(t*.55+q*.5)%1;oo=o.copy();cv2.circle(oo,(int(x*8),int(y*8)),int((12+44*u)*8),G1[::-1],2,cv2.LINE_AA,3);o=mix(o,oo,.55*(1-u))
        cv2.circle(o,(int(x),int(y)),12,(214,236,255),-1,cv2.LINE_AA);cv2.circle(o,(int(x),int(y)),9,CINN[::-1],-1,cv2.LINE_AA);cv2.circle(o,(int(x),int(y)),3,(230,244,255),-1,cv2.LINE_AA);f=mix(f,o,a)
    return over(f,T,int(x+(dx if dx>=0 else dx-T.shape[1])),int(y-T.shape[0]/2+dy),a)
def area(f,C,s,lo,la,a,z=44,sp=30,col=(238,214,160)):
    if a<=0:return f
    (x,y),_=C.P(*xy(lo,la));a*=clamp(max((y-290)/50,(x-760)/50))*clamp(max((1400-x)/50,(y-400)/50))
    if a<=0:return f
    T=memo((s,z,sp,col),lambda:text(s,z,col,SERIF,stroke=3,sc=(20,28,28),sp=sp));return over(f,T,int(x-T.shape[1]/2),int(y-T.shape[0]/2),a*.9)
def compass(yaw=0):
    R=150;o=np.zeros((2*R+60,2*R+60,4),np.uint8);c=R+30;q=8
    def L(a,r0,r1,w):p=lambda r:(int((c+r*math.sin(a))*q),int((c-r*math.cos(a))*q));cv2.line(o,p(r0),p(r1),(110,176,226,230),w,cv2.LINE_AA,3)
    for r,w in((128,2),(118,1),(92,1)):cv2.circle(o,(c*q,c*q),r*q,(110,176,226,220),w,cv2.LINE_AA,3)
    for k in range(72):L(k*math.pi/36,118 if k%6 else 108,128,1 if k%6 else 2)
    for k in range(16):
        a=k*math.pi/8;r=[104,50,76,50][k%4];b=11 if k%4==0 else 7
        P=lambda a,r:[c+r*math.sin(a),c-r*math.cos(a)]
        for s_,cl in((-1,(150,214,250,255)),(1,(62,112,160,255))):cv2.fillPoly(o,[np.int32(np.array([P(a,r),P(a+s_*math.pi/8*(.75 if k%4==0 else .6),b+4),P(0,0)])*q)],cl,cv2.LINE_AA,3)
    cv2.circle(o,(c,c),8,CINN[::-1]+(255,),-1,cv2.LINE_AA);T=text('北',26,(255,240,214),SERIF,stroke=3,sc=(20,28,28));f=o[...,:3].copy();y=0;x=c-T.shape[1]//2;a=T[...,3:]/255.;reg=o[y:y+T.shape[0],x:x+T.shape[1]];reg[...,:3]=reg[...,:3]*(1-a)+T[...,:3]*a;reg[...,3]=np.maximum(reg[...,3],T[...,3]);return o
def gline(f,P,a=1.,w=5,hot=1.,head=False):
    "glowing ink-gold river line"
    if a<=0 or len(P)<2:return f
    g=np.zeros((H//2,W//2),np.float32);cv2.polylines(g,[np.int32(np.round(P*4))],False,1.,max(2,w),cv2.LINE_AA,3);g=cv2.GaussianBlur(g,(0,0),4)*.9+cv2.GaussianBlur(g,(0,0),14)*1.1;g=cv2.resize(g,(W,H))[...,None]*hot*a
    f=np.clip(f+g*np.array([40,140,225]),0,255).astype(np.uint8);o=f.copy();q=[np.int32(np.round(P*8))];cv2.polylines(o,q,False,(20,40,60),w+4,cv2.LINE_AA,3);o=mix(f,o,.5);cv2.polylines(o,q,False,G0[::-1],w,cv2.LINE_AA,3);cv2.polylines(o,q,False,(196,240,255) if hot>.6 else (110,186,232),max(1,w//2),cv2.LINE_AA,3);f=mix(f,o,a)
    if head:
        x,y=P[-1];b=np.zeros((H//2,W//2),np.float32);cv2.circle(b,(int(x/2),int(y/2)),5,1.,-1,cv2.LINE_AA);b=cv2.GaussianBlur(b,(0,0),3)*1.2+cv2.GaussianBlur(b,(0,0),12)*2;f=np.clip(f+cv2.resize(b,(W,H))[...,None]*np.array([150,220,255]),0,255).astype(np.uint8)
    return f
def flowdots(f,C,Q,T,a,n=46):
    if a<=0:return f
    o=np.zeros((H,W),np.float32)
    for i in range(n):
        p=(T*.10+i/n)%1;q=Q[int(p*(len(Q)-1))];s,_=C.P(*q,ST.hz_(*q)+1);cv2.circle(o,(int(s[0]*8),int(s[1]*8)),20,1.,-1,cv2.LINE_AA,3)
    return np.clip(f+(o+cv2.GaussianBlur(o,(0,0),5)*1.5)[...,None]*a*np.array([150,200,230]),0,255).astype(np.uint8)
def head(f,T,t0,t1,small,title,sl=None):
    a=win(T,t0,t1,.5,.4)
    if a<=0:return f
    S=memo(('sm',small),lambda:text(small,27,(236,206,146),SERIF,stroke=3,sc=(18,26,26),sp=6));f=over(f,S,92,74,a);cv2.line(f,(92,120),(92+int(300*ss(T,t0,t0+.8)),120),(120,180,220),1,cv2.LINE_AA)
    B=memo(('br',title),lambda:brush(title,112));u=ss(T,t0+.1,t0+1.0);w=max(2,int(B.shape[1]*u));f=over(f,B[:,:w],70,116,a)
    if sl:K=memo(('se',sl),lambda:seal(sl));f=over(f,K,70+B.shape[1]-2,160,a*ss(T,t0+.9,t0+1.2))
    return f
CP=compass()
SB=json.load(open('/home/claude/v2/subs.json'))
n0=near(108.5,34.9)
def frame(T):
    use('gold');C=cam_(T,[(84.2,114.6,35.0,1500,50,-4),(87.3,115.5,35.5,1750,54,-2),(89.0,115.9,36.6,1560,50,2),(91.4,116.4,34.2,1640,50,3),(95.4,115.9,35.05,2060,57,0),(99.0,115.2,34.85,1820,57,0),(101.8,114.6,34.6,1420,46,-5),(104.8,115.5,34.75,1840,54,0),(109.2,115.7,34.6,1960,55,2),(111.6,115.4,34.6,1700,45,5)])
    f=C.bg(lit=0.)
    fan=ss(T,97.1,99.0);ap=xy(113.5,34.95)
    if fan>0:
        Q=ap+(FAN-ap)*max(.03,fan);P=C.L(Q,0);mk_=np.zeros((H,W),np.float32);cv2.fillPoly(mk_,[np.int32(np.round(P*8))],1.,cv2.LINE_AA,3);ed=mk_-cv2.erode(mk_,np.ones((3,3)));inn=mk_*(.30+.5*cv2.GaussianBlur(1-mk_,(0,0),26)) 
        lum=f.mean(2,keepdims=True)/255;g=(.35+1.5*lum)*np.array([84,176,236]);k=(inn*fan*(.9+.25*ss(T,109.3,110.2)))[...,None];f=np.clip(f*(1-k)+g*k,0,255).astype(np.uint8);f=gline(f,np.vstack([P,P[:1]]),.95,4,.8)
        # ribs: arcs of the fan spreading outwards
        for r_ in range(4):
            u=(T*.22+r_/4)%1;R=C.L(ap+(FAN-ap)*(.1+.9*u),0);n=len(R);f=gline(f,R[int(n*.0):],.22*fan*math.sin(math.pi*u),2,.3)
    dim=1-.62*fan
    now=HH[n0:];f=gline(f,C.L(now,1),.95*(1-.35*fan),6,.9)
    f=flowdots(f,C,now,T,1-.6*fan)
    if T<87.5:
        for k in range(7):
            t0=84.6+k*.38;a=win(T,t0,t0+1.0,.18,.6)
            if a>0:f=gline(f,C.L(OLD[(k*3+1)%7],1),a,6,1.)
    for grp,t0 in(((1,0,2,3),87.35),((4,5,6),89.25)):
        for n,k in enumerate(grp):
            b=t0+n*.32;u=ss(T,b,b+1.1)
            if u>0:fresh=1-ss(T,b+1.2,b+2.4);f=gline(f,C.L(cut(OLD[k],u),1),(.55+.4*fresh)*dim,4+int(2*fresh),.35+.65*fresh,head=u<.995)
    sea=win(T,84.4,98.6,.5,.5)
    f=area(f,C,'渤 海',119.9,38.75,sea,40,18,(150,206,214));f=area(f,C,'黄 海',122.0,35.3,sea,44,24,(150,206,214));f=area(f,C,'太行山',113.45,36.9,win(T,84.6,98.6),32,14);f=area(f,C,'泰山',117.25,36.25,win(T,84.6,98.6),30,8)
    f=lab(f,C,'开封',114.35,34.8,ss(T,84.6,85.0),t=T,dy=34,dx=-10)
    f=lab(f,C,'天津',117.2,39.05,win(T,88.2,104,.3,.4),t=T);f=lab(f,C,'淮安',119.0,33.55,win(T,90.1,92.5,.3,.3),t=T)
    f=lab(f,C,'桃花峪',113.45,34.98,win(T,99.3,111.6,.3,.3),t=T,dx=-24,dy=-30)
    for n,lo,la,t0,dx in(('德州',116.3,37.43,105.0,22),('济南',117.0,36.66,105.9,22),('蒙城',116.55,33.27,107.9,22)):f=lab(f,C,n,lo,la,ss(T,t0,t0+.3),t=T,dx=dx)
    a=win(T,102.6,104.9,.3,.3)
    if a>0:
        q=ap+(xy(116.8,34.98)-ap)*ss(T,102.7,103.8);p0,p1=C.P(*ap)[0],C.P(*q)[0];f=gline(f,np.array([p0,p1]),a,3,.4);f=ctext(f,'约 300 公里',(p0[0]+p1[0])/2,(p0[1]+p1[1])/2+44,46,a*ss(T,103.1,103.5),col=CREAM,stroke=5,sc=(22,30,26))
    y,x=np.mgrid[0:H,0:W];v=1-.62*np.clip(np.hypot((x/W-.5)*1.05,(y/H-.5)*1.1)-.30,0,1)**1.25*1.5;v=v*(1-.30*np.clip(1-x/(W*.42),0,1)*np.clip(1-y/(H*.42),0,1));f=(f*v[...,None]*1.06).clip(0,255).astype(np.uint8)
    f=head(f,T,84.5,95.3,'两千五百多年','黄河改道','改道');f=head(f,T,95.7,111.9,'一条河铺出的平原','冲积扇','地理')
    a=win(T,92.4,95.4,.3,.3)
    if a>0:
        nn='〇 一 二 三 四 五 六 七 八 九 十 十一 十二 十三 十四 十五 十六 十七 十八 十九 二十 二十一 二十二 二十三 二十四 二十五 二十六'.split();k=int(round(ss(T,92.5,94.5)*26));B=memo(('n',k),lambda:brush(nn[k]+' 次',150));f=over(f,B,W-170-B.shape[1],610,a);f=over(f,memo('dg',lambda:text('有记载的大改道',34,(244,220,170),SERIF,stroke=4,sc=(20,28,26),sp=8)),W-195-330,800,a)
    f=over(f,CP,W-420,40,.92);f=over(f,memo('note',lambda:text('河道走向为示意 · 高程数据真实，起伏有夸张',21,(214,206,180),SANS,stroke=3,sc=(18,24,24))),92,H-52,.8*ss(T,85,85.5))
    for s,b,z,en,_ in SB:
        if s<=T<b:f=ctext(f,z,W/2,948,54,fnt=SANS,stroke=5,sc=(16,12,8));f=ctext(f,en,W/2,1006,29,fnt=SANS,stroke=3,sc=(16,12,8));break
    return f
if __name__=='__main__':
    if sys.argv[1]=='p':
        A=[cv2.resize(frame(float(t)),(960,540),interpolation=cv2.INTER_AREA) for t in sys.argv[2:]];cv2.imwrite('/tmp/o.jpg',np.vstack([np.hstack(A[i:i+2]) for i in range(0,len(A)//2*2,2)]))
    else:
        a,b=int(sys.argv[2]),int(sys.argv[3]);p=subprocess.Popen(f'ffmpeg -y -loglevel error -f rawvideo -pix_fmt bgr24 -s 1920x1080 -r 30 -i - -c:v libx264 -crf 17 -pix_fmt yuv420p /home/claude/gold/p{a}.mp4'.split(),stdin=subprocess.PIPE)
        for i in range(a,b):p.stdin.write(frame(84.2+i/30).tobytes())
        p.stdin.close();p.wait()
