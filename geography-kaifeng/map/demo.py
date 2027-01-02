import sys;sys.path.insert(0,'/home/claude/map')
from stage import *
from river import S as _S
a=[s for s in _S if len(s)>1000][0];b=[s for s in _S if len(s)==197][0];c=[s for s in _S if len(s)==210][0]
HH=resamp(ll(a+b+c),1400);HH=np.stack([np.convolve(np.pad(HH[:,i],6,'edge'),np.hanning(15)[1:-1]/np.hanning(15).sum(),'valid') for i in(0,1)],1);KF=(114.35,34.80);ik=int(np.argmin(np.hypot(*(HH-xy(*KF)).T)))
iA=int(np.argmin(np.hypot(*(HH-xy(111.1,39.0)).T)))
R=[[(113.55,34.95),(114.2,35.25),(114.55,35.6),(115.0,35.78),(115.05,36.05),(115.3,36.5),(115.7,36.85),(116.25,37.42),(116.55,37.9),(116.85,38.3),(117.5,38.45)],
[(115.0,35.78),(115.5,35.9),(115.8,36.15),(116.25,36.6),(116.65,36.95),(117.5,37.45),(118.0,37.45),(118.55,37.6)],
[(115.0,35.78),(115.15,36.28),(115.35,36.6),(115.65,37.05),(115.7,37.5),(115.75,37.75),(116.3,38.2),(116.8,38.6),(117.5,38.95)],
[(115.35,36.45),(115.9,36.85),(116.45,37.2),(117.1,37.65),(117.75,37.98)],
[(114.82,34.9),(115.1,34.72),(115.65,34.52),(116.35,34.5),(117.2,34.28),(117.9,34.0),(118.3,33.95),(119.0,33.6),(119.3,33.8),(120.2,34.3)],
[(114.35,34.82),(114.5,34.5),(114.85,34.07),(115.4,33.9),(115.78,33.85),(116.2,33.5),(116.55,33.27),(117.2,32.95)],
[(113.7,34.9),(114.0,34.72),(114.2,34.4),(114.4,34.07),(114.55,33.8),(114.65,33.62),(115.1,33.35),(115.8,32.9),(116.25,32.63),(116.6,32.55)]]
OLD=[resamp(smooth(ll(r)),90) for r in R];OC=[(255,120,60),(255,160,50),(255,205,70),(190,235,90),(90,215,255),(120,150,255),(225,120,255)]
rs=np.random.RandomState(2)
def wob(Q,amp,n=8,s=1):
    Q=smooth(np.vstack([Q,Q[:1]]),n);r=np.random.RandomState(s);q=r.randn(len(Q),2)*amp;q=cv2.GaussianBlur(q.astype(np.float32),(1,0),0,sigmaY=1.6) if 0 else q;return Q+q
FAN=wob(ll([(113.35,35.0),(113.9,35.45),(114.5,36.1),(114.95,36.8),(115.6,37.35),(116.3,37.45),(116.75,37.0),(116.55,36.35),(116.3,35.9),(116.75,35.3),(116.9,34.7),(116.8,33.95),(116.55,33.3),(115.7,33.35),(114.8,33.6),(114.2,34.1),(113.75,34.6)]),1.2)
LOE=wob(ll([(101.6,36.6),(102.4,37.0),(103.8,37.2),(105.0,37.3),(106.3,38.0),(107.4,37.9),(108.6,38.4),(109.8,39.6),(110.8,40.4),(112.2,40.3),(113.3,39.7),(113.6,38.7),(113.3,37.6),(113.2,36.5),(112.6,35.5),(111.4,35.0),(110.2,34.55),(108.6,34.2),(107.0,34.45),(105.4,34.6),(104.0,35.0),(102.6,35.4)]),1.4,s=2)
CITY=[outline(crop(n),8) for n in('A05_qing','A04_ming','A02_jin','A03_song','A01_tang','A01_tang')];NM=['清 · 开封','明 · 开封','金 · 汴京','北宋 · 东京','唐 · 汴州','战国 · 大梁？'];g=CITY[5].copy();gg=cv2.cvtColor(g[...,:3],cv2.COLOR_BGR2GRAY);g[...,:3]=(gg[...,None]*np.array([.75,.9,1.])).astype(np.uint8);CITY[5]=g
BT=[outline(b,9) for b in P_('F04_boats')]
SUB=[(0.1,3.2,'开封地下，叠着六座古城','Six ancient cities lie stacked beneath Kaifeng'),(3.5,6.6,'埋掉它们的，是一条比城市还高的河','What buried them is a river that runs higher than the city'),(6.9,9.0,'它从黄土高原带走泥沙','It carries silt off the Loess Plateau'),(9.1,11.6,'一层一层，铺出了脚下的平原','and, layer by layer, lays down the plain'),(11.9,15.4,'两千五百多年里，大改道二十六次','26 major course changes in over 2,500 years'),(16.2,19.6,'河，是怎么跑到城市头顶上的？','How did a river end up above a city?')]
back=lambda t,a,d=.45:0 if t<a else (lambda u:1+2.2*(u-1)**3+1.2*(u-1)**2 if u<1 else 1)((t-a)/d)
K1=[(0,(114.5,35.5,900,40,-7)),(3.1,(114.5,35.5,930,40,-3)),(6.3,(111.6,36.4,2350,50,-4)),(8.9,(112.4,36.0,2150,47,0)),(11.5,(114.6,35.55,1750,45,6)),(15.6,(115.6,35.55,1820,50,8)),(18.0,(114.5,35.25,640,33,0)),(20,(114.5,35.2,590,31,4))]
def C_(t):return Cam(*[ (math.exp(keys(t,[(a,math.log(b[i])) for a,b in K1])) if i==2 else keys(t,[(a,b[i]) for a,b in K1])) for i in range(5)])
def frame(t,T=20):
    C=C_(t);f=C.bg()
    # plateau
    a=ss(t,6.6,7.3)*(1-ss(t,11.2,12));
    if a>0:f=region(f,C,LOE,(255,150,50),a,16*ss(t,6.7,7.6)*(1-ss(t,11.2,12)),.62);f=lying(f,C,'黄土高原',108.3,36.5,330,(255,236,120),a)
    a=ss(t,9.1,9.7)*(1-.65*ss(t,11.9,12.6))*(1-ss(t,15.3,16.2))
    if a>0:
        g=ss(t,9.1,11.0);ap=xy(113.5,34.95);f=region(f,C,ap+(FAN-ap)*max(.03,g),(250,200,70),a,13*g*(1-ss(t,11.9,12.8)),.6);f=lying(f,C,'黄河冲积扇',115.5,34.35,330,(255,250,220),ss(t,10.1,10.6)*(1-ss(t,11.7,12.1)),sp=10)
    for k,(q,c) in enumerate(zip(OLD,OC)):
        u=ss(t,11.9+k*.42,12.8+k*.42);a=1-ss(t,15.3,16.2)
        if u>0 and a>0:f=line(f,C.L(cut(q,u),2),c,5,a)
    u=ss(t,3.2,5.9);a=1
    if u>0:f=line(f,C.L(cut(HH,u),2),(255,165,60),8)
    f=lying(f,C,'黄 河',117.9,36.75,210,GOLD,ss(t,6.0,6.5)*(1-ss(t,11.2,11.8)),rot=-33)
    # silt grains
    a=ss(t,7.0,7.6)*(1-ss(t,11.2,11.9))
    if a>0:
        o=f.copy()
        for i in range(150):
            p=((t*.17*(.8+.4*(i%7)/7)+i*.6180)%1);j=iA+p*(ik+70-iA);q=HH[int(j)]+np.array([math.sin(i*7.1),math.cos(i*3.3)])*(3+5*(i%3));s,_=C.P(*q);cv2.circle(o,(int(s[0]*8),int(s[1]*8)-32),int(8*(3+(i%3))),(20,62,120),-1,cv2.LINE_AA,3)
        f=mix(f,o,a)
    for k,p0,bi,w in((0,.0,0,150),(1,.5,1,110)):
        a=ss(t,6.1,6.6)*(1-ss(t,11.4,12))
        if a>0:
            j=iA+40+((t-6)*.035+p0*.55)*(ik-iA);q=HH[int(j)];(x,y),kk=C.P(*q);f=spr(f,BT[bi],x,y+4,w*kk/BT[bi].shape[1]*a,a,rot=.03*math.sin(t*3+k))
    # cities
    hide=ss(t,3.0,3.5)
    for k in range(5,-1,-1):
        p=back(t,.55+.22*(5-k) if 0 else .5+.24*k);a=(1-hide)*min(1,p*1.5)
        if a<=0:continue
        up=(5-k)*0
    if hide<1:
        c=xy(*KF);(x,y),kk=C.P(*c);ck=[CITY[i] for i in range(6)];w=200*kk;hh=47*kk
        for k in range(5,-1,-1):
            r=back(t,.35+.2*k,.5)
            if r<=0:continue
            a=(1-hide)*min(1,r);s=ck[k];sc=w/s.shape[1];yy=y-(5-k)*hh*min(1.05,max(0,r))*(1-hide*.6)
            if k==5:cv2.ellipse(f,(int(x),int(y)),(int(w*.56),int(w*.10)),0,0,360,(24,34,40),-1,cv2.LINE_AA)
            f=spr(f,s,x,yy+10,sc,a*(.8 if k==5 else 1))
            la=a*ss(t,.6+.2*k,.9+.2*k)
            if la>0:f=over(f,text(NM[k],40,CREAM,stroke=5,sc=INK),x+w*.53,yy-hh*.72,la)
    a=ss(t,15.9,16.6)
    if a>0:
        up=ss(t,16.3,17.9);x0=np.hypot(*(HH-xy(*KF)).T);i0=ik-75;i1=ik+62;Q=HH[i0:i1];e=np.linspace(0,1,len(Q));lf=46*up*(np.sin(np.pi*e)**.55)
        Bt=C.L(Q,0);Tp=np.array([C.P(q[0],q[1],hz[int(q[1]),int(q[0])]+v)[0] for q,v in zip(Q,lf)])
        ov=f.copy();N=7;cols=[(70,110,160),(92,140,192),(78,120,172),(104,156,208),(86,130,184),(110,164,214),(96,146,198)]
        for n_ in range(N):
            A_=Bt+(Tp-Bt)*n_/N;B_=Bt+(Tp-Bt)*(n_+1)/N;cv2.fillPoly(ov,[np.int32(np.round(np.vstack([A_,B_[::-1]])*8))],cols[n_],cv2.LINE_AA,3)
        f=mix(f,ov,.93*a);ov=f.copy();cv2.polylines(ov,[np.int32(np.round(Tp*8))],False,(70,150,205),26,cv2.LINE_AA,3);cv2.polylines(ov,[np.int32(np.round((Tp+[0,-2])*8))],False,(110,190,235),16,cv2.LINE_AA,3);f=mix(f,ov,a*up)
        f=line(f,Tp,(255,175,70),5,a)
        for m_,o_,wd,bi in((50,0,58,0),(88,1,40,1)):
            jj=m_+(t-17)*3;jx=int(jj);fr=jj-jx;p=Tp[jx]*(1-fr)+Tp[jx+1]*fr;_,kk=C.P(*Q[jx]);b_=ss(t,17.0,17.5)
            if b_>0:f=spr(f,BT[bi],p[0],p[1]+4,wd*kk/BT[bi].shape[1],b_,rot=.03*math.sin(t*3+o_))
    f=sticker(f,C,CITY[1],114.35,34.45,135,min(1,ss(t,16.8,17.2)*2),back(t,16.8,.5))
    f=tag(f,C,'开封',114.35,34.45,ss(t,17.2,17.6),t,dy=-175,star=False);a=ss(t,17.5,18)
    if a>0:over(f,text('示意：高差已夸大',26,(240,240,235),SANS,stroke=4,sc=INK),50,40,a)
    f=tag(f,C,'开封',*KF,ss(t,4.2,4.7)*(1-ss(t,11.3,11.8)),t)
    n=int(clamp((t-11.9)/3.0)*26);a=ss(t,11.9,12.3)*(1-ss(t,15.3,15.8))
    if a>0:ctext(f,str(n),330,250,190,a,col=GOLD,fnt=SANS,stroke=10,sc=INK);over(f,text('次大改道',54,CREAM,SANS,stroke=7,sc=INK),235,350,a);over(f,text('河道走向为示意',24,(240,240,235),SANS,stroke=4,sc=INK),235,440,a)
    f=vig(f,.22)
    for a,b,z,e in SUB:
        if a<=t<b:sub(f,z,e)
    return f
if __name__=='__main__':
    if sys.argv[1]=='p':
        A=[cv2.resize(frame(float(t)),(960,540),interpolation=cv2.INTER_AREA) for t in sys.argv[3:]];cv2.imwrite(sys.argv[2],np.vstack([np.hstack(A[i:i+2]) for i in range(0,len(A)//2*2,2)]))
    else:
        i0,i1=int(sys.argv[2]),int(sys.argv[3]);p=subprocess.Popen(f'ffmpeg -y -loglevel error -f rawvideo -pix_fmt bgr24 -s 1920x1080 -r 30 -i - -c:v libx264 -crf 17 -pix_fmt yuv420p {sys.argv[1]}'.split(),stdin=subprocess.PIPE)
        for i in range(i0,i1):p.stdin.write(frame(i/30).tobytes())
        p.stdin.close();p.wait()
