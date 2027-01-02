import sys;sys.path[:0]=['/home/claude/v2','/home/claude/map','/home/claude/film']
import io,contextlib
import stage2 as ST
from stage2 import *
with contextlib.redirect_stdout(io.StringIO()):
    from river import S as _S
sys.path.insert(0,'/home/claude/film')
import shots as OLDS
from shots import world,ph,qm,ge2,bl,push,big,chip,_ls
_d=open('/home/claude/map/demo.py').read();_i=_d.index('a=[s for s in _S');_j=_d.index('SUB=[')
exec(_d[_i:_j])
R='/home/claude/mat/real/u/files/'
back=lambda t,a,d=.45:0 if t<a else (lambda u:1+2.2*(u-1)**3+1.2*(u-1)**2 if u<1 else 1)((t-a)/d)
KX=xy(*KF)
def ss_(T,a,b):return ss(T,a,b)
def win(T,a,b,i=.5,o=.5):return ss(T,a,a+i)*(1-ss(T,b-o,b))
def cam_(T,K):
    g=lambda i:keys(T,[(k[0],math.log(k[3]) if i==3 else k[i]) for k in K]);return Cam(g(1),g(2),math.exp(g(3)),g(4),g(5))
def near(lo,la):return int(np.argmin(np.hypot(*(HH-xy(lo,la)).T)))
i0_,i1_=near(113.3,35.0),near(118.0,37.3)
def river(f,C,a=1.,u0=0,u1=1400,w=7,col=(255,165,60)):return line(f,C.L(HH[u0:max(u0+2,u1)],2),col,w,a) if a>0 else f
def silt(f,C,T,a,n=150,j0=None,j1=None,sp=.17):
    if a<=0:return f
    j0=iA if j0 is None else j0;j1=ik+70 if j1 is None else j1;o=f.copy()
    for i in range(n):
        p=((T*sp*(.8+.4*(i%7)/7)+i*.6180)%1);q=HH[int(j0+p*(j1-j0))]+np.array([math.sin(i*7.1),math.cos(i*3.3)])*(3+5*(i%3));s,_=C.P(*q);cv2.circle(o,(int(s[0]*8),int(s[1]*8)-32),int(8*(3+(i%3))),(20,62,120),-1,cv2.LINE_AA,3)
    return mix(f,o,a)
SANDC=[(70,110,160),(92,140,192),(78,120,172),(104,156,208),(86,130,184),(110,164,214),(96,146,198)];GREYC=[(96,104,110),(122,130,136),(106,114,120),(134,142,148),(114,122,128),(142,150,156),(126,134,140)]
def raised(f,C,Q,lift,a=1.,cols=SANDC,wet=True,pw=.32,w=5):
    if a<=0:return f,None
    e=np.linspace(0,1,len(Q));lf=lift*(np.sin(np.pi*e).clip(0)**pw);B=C.L(Q,0);Tp=np.array([C.P(q[0],q[1],ST.hz_(*q)+v)[0] for q,v in zip(Q,lf)])
    ov=f.copy();N=7
    for n in range(N):
        A_=B+(Tp-B)*n/N;B_=B+(Tp-B)*(n+1)/N
        for k in range(len(Q)-1):cv2.fillConvexPoly(ov,np.int32(np.round(np.array([A_[k],A_[k+1],B_[k+1],B_[k]])*8)),cols[n],cv2.LINE_AA,3)
    f=mix(f,ov,.94*a);u=clamp(lift/25);ov=f.copy();c1,c2=((70,150,205),(110,190,235)) if wet else ((120,140,150),(150,170,180))
    cv2.polylines(ov,[np.int32(np.round(Tp*8))],False,c1,24,cv2.LINE_AA,3);cv2.polylines(ov,[np.int32(np.round((Tp+[0,-2])*8))],False,c2,15,cv2.LINE_AA,3);f=mix(f,ov,a*(u if wet else max(u,.85)))
    if wet:f=line(f,Tp,(255,175,70),w,a)
    return f,Tp
def boatson(f,C,Q,Tp,T,L,a):
    if a<=0 or Tp is None:return f
    for m_,o_,wd,bi in L:
        jj=(m_*len(Q)+(T)*2.2)%(len(Q)-3)+1;jx=int(jj);fr=jj-jx;p=Tp[jx]*(1-fr)+Tp[jx+1]*fr;_,kk=C.P(*Q[jx]);f=spr(f,BT[bi],p[0],p[1]+4,wd*kk/BT[bi].shape[1],a,rot=.03*math.sin(T*3+o_))
    return f
def sink(f,C,s,lo,la,wpx,u,a=1.,T=0):
    "city sinks into the ground"
    c=xy(lo,la);(x,y),k=C.P(*c);sc=wpx*k/s.shape[1];hh=s.shape[0];n=int(hh*(1-u))
    o=f.copy();cv2.ellipse(o,(int(x),int(y)),(int(wpx*k*.56),int(wpx*k*.075)),0,0,360,(70,128,176),-1,cv2.LINE_AA);f=mix(f,o,a*clamp(u*6)*.95) if u>0 else f
    if n>6:f=spr(f,s[:n],x,y+6,sc,a)
    if 0<u<1:
        r=np.random.RandomState(int(T*15));o=f.copy()
        for _ in range(40):cv2.circle(o,(int(x+r.randn()*wpx*k*.26),int(y+r.randn()*8-abs(r.randn())*18)),int(4+r.rand()*13),(96,156,204),-1,cv2.LINE_AA)
        f=mix(f,o,.55*a)
    return f
def stack(f,C,T,t0,step=.24,a=1.,w0=200,h0=47,lab=True):
    (x,y),kk=C.P(*KX);w=w0*kk;hh=h0*kk
    for k in range(5,-1,-1):
        r=back(T,t0+step*k,.5)
        if r<=0:continue
        q=a*min(1,r);s=CITY[k];yy=y-(5-k)*hh*min(1.05,r)
        if k==5:o=f.copy();cv2.ellipse(o,(int(x),int(y)),(int(w*.56),int(w*.10)),0,0,360,(24,34,40),-1,cv2.LINE_AA);f=mix(f,o,clamp(q))
        f=spr(f,s,x,yy+10,w/s.shape[1],q*(.8 if k==5 else 1));la=a*ss(T,t0+.25+step*k,t0+.55+step*k)
        if la>0 and lab:f=over(f,text(NM[k],40,CREAM,stroke=5,sc=INK),x+w*.53,yy-hh*.72,la)
    return f
def note(f,s,a=1.):return over(f,text(s,26,(240,240,235),SANS,stroke=4,sc=INK),50,40,a)
def year(f,s,T,t0,t1=1e9):
    a=ss(T,t0,t0+.25)*(1-ss(T,t1,t1+.3))
    return ctext(f,s,250,130,96,a,scale=1+.4*(1-ss(T,t0,t0+.3)),col=GOLD,stroke=8,sc=INK) if a>0 else f
def arrow(f,a,b,col=(255,255,255),w=8,al=1.):
    o=f.copy();L=np.hypot(b[0]-a[0],b[1]-a[1]);cv2.arrowedLine(o,tuple(np.int32(a)),tuple(np.int32(b)),(30,24,20),w+6,cv2.LINE_AA,tipLength=min(.5,40/max(L,1)));cv2.arrowedLine(o,tuple(np.int32(a)),tuple(np.int32(b)),col[::-1],w,cv2.LINE_AA,tipLength=min(.5,36/max(L,1)));return mix(f,o,al)
def grey(f,a):
    if a<=0:return f
    g=cv2.cvtColor(cv2.cvtColor(f,cv2.COLOR_BGR2GRAY),cv2.COLOR_GRAY2BGR);return mix(f,cv2.convertScaleAbs(g,alpha=.62),a)
FULLQ=resamp(HH[near(113.62,34.93):near(115.75,35.95)],90)
# ------------------------------------------------ hook
def s_hook(T):
    use('main');C=cam_(T,[(0,114.5,35.5,900,40,-7),(2.9,114.5,35.5,930,40,-3),(4.4,114.5,35.25,640,33,0),(6.0,114.5,35.2,600,32,3),(7.6,115.3,35.7,1900,50,0),(8.3,114.9,35.5,1400,46,0),(10.3,114.5,35.3,760,38,0),(13.4,114.5,35.3,640,33,4)]);f=C.bg()
    if T<3.5:f=stack(f,C,T,.15,.2,1-ss(T,3.0,3.45))
    u=ss(T,2.9,3.9)
    g=ss(T,6.1,7.6)*(1-ss(T,8.0,8.7))
    if g>0:ap=xy(113.5,34.95);f=region(f,C,ap+(FAN-ap)*max(.03,ss(T,6.1,7.4)),(250,200,70),min(1,g*2),12*g,.58)
    if u>0:f=river(f,C,1,0,int(60+u*1340))
    up=ss(T,3.8,4.9)*(1-ss(T,5.8,6.6))+ss(T,10.0,11.2)
    if up>0:f,Tp=raised(f,C,FULLQ,46*up,min(1,up*3));f=boatson(f,C,FULLQ,Tp,T,((.28,0,58,0),(.62,1,40,1)),ss(up,.6,.9))
    if 4.2<T<6.5:f=sticker(f,C,CITY[1],114.35,34.45,135,1-ss(T,6.1,6.5),back(T,4.2,.4))
    if T>7.7:
        for k,(a,b) in enumerate(((7.75,8.55),(8.55,9.3),(9.3,10.1))):
            if a<=T<b:f=sink(f,C,CITY[4-k],114.35,34.5,230 if T<9 else 180,ss(T,a+.28,b),1,T)
        if T>=10.1:f=sticker(f,C,CITY[1],114.35,34.45,135,1,back(T,10.1,.4))
    if T>10.7:f=big(f,'开封地下',W/2,150,150,T,10.75);f=big(f,'为什么叠着六座古城？',W/2,310,104,T,11.25,col=CREAM)
    return note(f,'示意：高差已夸大',win(T,4.4,13.9,.4,.3)*(1 if T<6.3 or T>10.4 else 0))
def s_space(T):return ge(('E01'),lerp(330,0,ss(T,13.3,16.2)))
Z1=wob(ll([(76.5,36),(80,36.3),(84,36.7),(89,37.8),(94,38.8),(98,39.2),(101,37.6),(103,35.5),(103.6,33),(102.8,30.5),(101.3,28.6),(98.5,29),(92,29),(87,29.2),(82,31),(78.8,33)]),2,s=3)
Z2=wob(ll([(103.8,39.5),(106,41.2),(110.5,42),(115,41.6),(116.4,40.5),(114.6,39.5),(114,37.5),(113.4,35.6),(111.5,33.5),(111,31),(110,28.5),(108,26),(104.5,25),(102.9,26.8),(103.5,30.5),(104.3,33),(104,35.6),(102.4,37.8)]),2,s=4)
Z3=wob(ll([(117,39.9),(118.9,39),(118.1,38.2),(118.9,37.4),(120.3,36.2),(119.2,35),(120.5,32.8),(121.3,31),(120.6,29),(119,26.6),(116.8,24.4),(113.5,23.3),(110.8,24.8),(110.8,28.5),(111.8,31),(112.4,33.4),(114,35.5),(114.7,37.5),(115.3,39.2)]),2,s=5)
def s_steps(T):
    use('wide');C=cam_(T,[(16.1,104,33,8400,74,0),(19.6,103.5,33.5,6000,56,0),(22.8,108,36,3600,50,0)]);f=C.bg();o=1-ss(T,20.6,21.6)
    for Q,c,lf,t0,nm,el,p,w in((Z3,(120,200,110),10,18.2,'第三级','500 米以下',(116,31.3),560),(Z2,(240,190,80),38,17.7,'第二级','1000～2000 米',(107.6,35.2),560),(Z1,(255,140,60),80,17.1,'第一级','4000 米以上',(91,33.6),760)):
        a=ss(T,t0,t0+.4)*o
        if a>0:f=region(f,C,Q,c,a,lf*ss(T,t0,t0+.7)*o+.1,.55);f=lying(f,C,nm,p[0],p[1],w,(255,250,225),a,sp=14);f=lying(f,C,el,p[0],p[1]-3.0,w*1.05,GOLD,a,sp=4)
    u=ss(T,19.7,22.6)
    if u>0:f=river(f,C,1,0,int(10+u*near(110.45,37.0)),6)
    return f
def s_loess(T):
    use('main');C=cam_(T,[(22.8,108,36.3,3000,50,0),(25.5,109.9,36.9,760,40,5)]);f=C.bg();a=ss(T,23.7,24.3);f=river(f,C,1,0,near(110.45,37.0)+int(260*ss(T,22.8,24.5)))
    if a>0:f=region(f,C,LOE,(255,150,50),a,16*ss(T,23.7,24.5),.5);f=lying(f,C,'黄土高原',108.8,36.75,360,(255,236,120),a*(1-ss(T,25.0,25.5)))
    return f
_lc=None
def cloud(f,x,y,s,a):
    o=f.copy()
    for dx,dy,r in((-1.1,.15,.55),(-.5,-.25,.75),(.3,-.35,.85),(1.0,.05,.6),(0,.25,.8),(.6,.25,.6),(-.7,.3,.6)):cv2.circle(o,(int(x+dx*s),int(y+dy*s)),int(r*s),(205,200,196),-1,cv2.LINE_AA)
    o=cv2.GaussianBlur(o,(0,0),3) if 0 else o
    for dx,dy,r in((-.5,-.35,.5),(.3,-.5,.6),(-1.1,.0,.35),(.95,-.1,.4)):cv2.circle(o,(int(x+dx*s),int(y+dy*s)),int(r*s),(236,234,232),-1,cv2.LINE_AA)
    return mix(f,o,a)
_gr=None
def s_gully(T):
    global _lc,_gr
    m=use('loess')
    if _lc is None:
        k=cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(25,25));sm=cv2.resize(m.h,None,fx=.25,fy=.25,interpolation=cv2.INTER_AREA);c=cv2.morphologyEx(sm,cv2.MORPH_CLOSE,k);_lc=cv2.resize(cv2.GaussianBlur(c,(0,0),9),(m.h.shape[1],m.h.shape[0]))
    u=keys(T,[(28.6,0),(30.6,.38),(32.0,.72),(34.0,1)]);h=(_lc*(1-u)+m.h*u).astype(np.float32)
    C=cam_(T,[(25.5,110.17,37.02,30,28,0),(29,110.17,37.03,34,30,4),(32.2,110.17,37.05,46,36,12),(35.2,110.17,37.1,92,46,20)]);f=C.bg(h,.85)
    if u<1:b=cv2.resize(cv2.GaussianBlur(cv2.resize(f,(480,270),interpolation=cv2.INTER_AREA),(0,0),7),(W,H));g=cv2.cvtColor(f,cv2.COLOR_BGR2GRAY).astype(np.float32);b=np.clip(b*(.8+.2*(g/(cv2.GaussianBlur(cv2.resize(g,(480,270)),(0,0),7).mean()+1)))[...,None]*np.array([.9,1.02,1.12]),0,255).astype(np.uint8);f=mix(f,b,.85*(1-u))
    w=win(T,27.4,32.2,.5,.8)
    if w>0:
        f=dim(f,1-.28*w);f=rain(f,T,520,.5*w)
        for x,y,s,v in((330,80,120,14),(900,40,150,10),(1500,90,130,-12)):f=cloud(f,x+v*(T-27),y,s,w)
    a=win(T,25.6,28.2,.3,.4)
    if a>0:
        if _gr is None:
            r=np.random.RandomState(4);g=np.full((520,520,4),0,np.uint8);g[...,:3]=(66,104,140);P=r.rand(5200,2)*520
            for x,y in P:
                v=.7+.5*r.rand();cv2.ellipse(g,(int(x),int(y)),(int(4+r.rand()*6),int(3+r.rand()*4)),r.rand()*180,0,360,(int(110*v),int(168*v),int(206*v),255),-1,cv2.LINE_AA)
            M_=np.zeros((520,520),np.uint8);cv2.circle(M_,(260,260),240,255,-1,cv2.LINE_AA);cv2.circle(g,(260,260),242,(240,250,255,255),9,cv2.LINE_AA);g[...,3]=M_;_gr=g
        f=spr(f,_gr,1450,430,back(T,25.7,.4),a,anc=(.5,.5),rot=.1*(T-26));f=ctext(f,'黄土颗粒（放大示意）',1450,715,32,a,col=CREAM,fnt=SANS,stroke=5,sc=INK)
        f=line(f,np.array([[960.,760.],[1250.,560.]]),(255,246,226),3,a*.8)
    if T>32.2:f=big(f,'千沟万壑',W/2,210,170,T,33.0)
    return f
_hn=len(os.listdir('/home/claude/v2/huk'))
def s_hukou(T):
    f=cv2.imread('/home/claude/v2/huk/%03d.jpg'%min(_hn,int((T-35.15)*30)+11));b=(np.arange(256)/255.)**HG*HK*255;f=cv2.LUT(f,np.clip(b,0,255).astype(np.uint8));f=push(f,1.02+.03*(T-35),.5,.5);return over(f,text('黄河壶口瀑布 · 实拍',30,CREAM,SANS,stroke=4,sc=INK),50,46)
HG,HK=1.25,.95
def s_silt(T):
    use('main');C=cam_(T,[(37.7,110.9,36.4,1900,44,-6),(41.2,112.6,36.0,2300,50,0)]);f=C.bg();f=region(f,C,LOE,(255,150,50),1,14,.45);f=river(f,C);f=silt(f,C,T,1,230,near(111.1,40.0),1390,.22)
    a=ss(T,39.2,39.5)
    if a>0:f=ctext(f,'%d 亿吨'%round(16*ss(T,39.2,40.3)),1380,230,170,a,col=GOLD,fnt=SANS,stroke=10,sc=INK);f=ctext(f,'历史平均 · 每年',1380,370,50,a,col=CREAM,fnt=SANS,stroke=6,sc=INK)
    return f
_gl=None
def s_globe(T):
    global _gl
    if _gl is None:
        from tiles import mosaic
        cwd=os.getcwd();os.chdir('/home/claude/geo');im,_=mosaic('esri',3,0,0,8,8);os.chdir(cwd);_gl=np.array(im)[...,::-1].copy()
        r=np.random.RandomState(8);st=np.zeros((H,W,3),np.uint8);st[:]=(30,16,10)
        for _ in range(500):cv2.circle(st,(r.randint(W),r.randint(H)),1 if r.rand()<.85 else 2,(int(120+r.rand()*130),)*3,-1,cv2.LINE_AA)
        s_globe.st=st
    f=s_globe.st.copy();R0=lerp(380,420,ss(T,41.1,44.6));cx,cy=W/2,455;y,x=np.mgrid[0:H,0:W].astype(np.float32);X=(x-cx)/R0;Y=(y-cy)/R0;r2=X*X+Y*Y;Zz=np.sqrt(np.clip(1-r2,0,1));tl=math.radians(18);lat=np.arcsin(np.clip(-Y*math.cos(tl)+Zz*math.sin(tl),-1,1));lon=np.arctan2(X,Zz*math.cos(tl)+Y*math.sin(tl))+math.radians(95)+ (T-41)*.10
    n=_gl.shape[0];u=((lon/(2*np.pi)+.5)%1*n).astype(np.float32);v=((1-np.arcsinh(np.tan(np.clip(lat,-1.47,1.47)))/np.pi)/2*n).astype(np.float32);g=cv2.remap(_gl,u,v,cv2.INTER_LINEAR,borderMode=cv2.BORDER_WRAP).astype(np.float32)
    sh=np.clip(.25+1.0*(Zz*.75-X*.35-Y*.35),.12,1.35)[...,None];m=np.clip((1-np.sqrt(r2))*R0,0,1)[...,None];f=np.clip(f*(1-m)+np.clip((g/255)**.75*255*sh,0,255)*m,0,255);h=np.exp(-np.clip((np.sqrt(r2)-1)*R0,0,999)/26)*(r2>1)*.55;f=np.clip(f+h[...,None]*np.array([255,190,120]),0,255).astype(np.uint8)
    N=25*ss(T,42.9,44.3);th=np.linspace(0,2*np.pi*N,max(2,int(N*90)))
    if N>.05:
        o=f.copy();la=-.50+1.0*th/(2*np.pi*25);lo=th+2.4;r_=1.035
        px=r_*np.cos(la)*np.sin(lo);py=r_*np.sin(la);pz=r_*np.cos(la)*np.cos(lo);Y2=-(py*math.cos(tl)-pz*math.sin(tl)*-1*-1);yy=py*math.cos(tl)-pz*math.sin(tl);zz=py*math.sin(tl)+pz*math.cos(tl);S_=np.stack([cx+px*R0,cy-yy*R0],1);vis=(zz>0)|(px**2+yy**2>1)
        for k in range(len(S_)-1):
            if vis[k] and vis[k+1]:p,q=tuple(np.int32(S_[k]*8)),tuple(np.int32(S_[k+1]*8));cv2.line(o,p,q,(40,90,150),9,cv2.LINE_AA,3);cv2.line(o,p,q,(110,190,245),5,cv2.LINE_AA,3)
        f=o;f=ctext(f,'%d 圈'%int(round(N)),1560,300,150,ss(T,42.9,43.2),col=GOLD,fnt=SANS,stroke=10,sc=INK)
    a=win(T,41.2,43.2,.3,.3)
    if a>0:
        o=f.copy();x,y=1640,400;s=130
        P=lambda a_,b_,c_:(int(x+(a_-b_)*s*.5),int(y-c_*s*.9+(a_+b_)*s*.27))
        for k in range(4):
            q=.9*k-1.2
            for F_,c_ in(([P(q,0,1),P(q+.9,0,1),P(q+.9,1,1),P(q,1,1)],(140,205,245)),([P(q,1,1),P(q+.9,1,1),P(q+.9,1,0),P(q,1,0)],(84,146,196)),([P(q+.9,0,1),P(q+.9,1,1),P(q+.9,1,0),P(q+.9,0,0)],(64,118,166))):cv2.fillConvexPoly(o,np.int32(F_),c_,cv2.LINE_AA);cv2.polylines(o,[np.int32(F_)],True,(40,70,100),2,cv2.LINE_AA)
        f=mix(f,o,a);f=ctext(f,'高 1 米 · 宽 1 米',1640,590,44,a,col=CREAM,fnt=SANS,stroke=6,sc=INK)
    return f
def flow(f,C,Q,T,a=1.,n=26,sp=.25,col=(255,255,255)):
    if a<=0:return f
    S_=C.L(Q,3);o=f.copy();L=len(S_)
    for k in range(n):
        p=((k/n+T*sp/ n*6)%1)*(L-4);i=int(p);cv2.line(o,tuple(np.int32(S_[i]*8)),tuple(np.int32(S_[i+2]*8)),col[::-1],5,cv2.LINE_AA,3)
    return mix(f,o,a)
def s_gorge(T):
    use('main');C=cam_(T,[(44.6,110.55,37.6,620,30,0),(47.0,110.45,35.9,620,30,8),(48.9,111.9,34.95,640,34,24),(51.05,113.35,35.0,420,32,20)]);f=C.bg();f=river(f,C,1,0,1400,7);f=flow(f,C,HH[near(110.9,39.2):near(113.9,35)],T,1,60,.9)
    f=tag(f,C,'晋陕峡谷',110.5,36.9,win(T,44.8,47.6,.3,.4),T,star=False);f=tag(f,C,'桃花峪',113.53,34.96,ss(T,49.0,49.4),T);return f
TW=ll([(112.3,34.3),(113.2,34.45),(113.42,34.8),(113.46,35.05),(113.15,35.3),(113.4,35.62),(112.3,35.65)]);TE=ll([(113.50,34.5),(114.9,34.3),(114.95,35.65),(113.95,35.65),(113.6,35.35),(113.5,35.05)])
def s_thy(T):
    use('tao');C=cam_(T,[(51.05,113.42,35.0,230,27,0),(53.7,113.45,35.0,250,27,0),(54.9,113.0,35.0,260,24,-48),(56.3,113.0,35.02,260,24,-50),(57.6,113.95,35.0,280,24,50),(58.4,113.9,35.0,290,26,46),(59.6,113.5,35.0,430,42,0),(62.6,113.55,35.0,450,40,4)]);f=C.bg()
    a=win(T,58.3,63,.5,.5);b=win(T,60.2,63,.5,.5)
    if a>0:f=region(f,C,smooth(np.vstack([TW,TW[:1]]),6),(240,180,70),a,9*ss(T,58.3,59.1),.42);f=lying(f,C,'第二级台阶',112.85,35.12,100,(255,246,215),a,sp=6)
    if b>0:f=region(f,C,smooth(np.vstack([TE,TE[:1]]),6),(110,205,120),b,.5,.36);f=lying(f,C,'第三级台阶',114.2,35.12,100,(255,246,215),b,sp=6)
    f=river(f,C,.85,near(112.2,34.9),near(115.1,35.4),6);f=tag(f,C,'桃花峪',113.53,34.96,1,T)
    f=lying(f,C,'山地 丘陵',112.75,35.05,80,CREAM,win(T,54.5,56.9,.3,.3),rot=-48,sp=8);f=lying(f,C,'一马平川',114.35,35.06,80,CREAM,win(T,57.2,58.6,.3,.3),rot=50,sp=8);return f
_sp=[]
for k,(g,w) in enumerate(((-.20,.10),(-.10,.16),(.02,.2),(.13,.12),(.24,.15))):
    _u=np.linspace(0,1,70);_sp.append(np.stack([113.5+1.35*_u,34.95+.02+g*_u**.8*1.6+.028*np.sin(_u*16+k*1.9)*(_u>.05)],1))
_sp=[np.array([xy(*q) for q in s]) for s in _sp]
def s_spread(T):
    use('tao');C=cam_(T,[(62.6,113.35,34.97,240,26,35),(65.2,113.55,34.98,250,26,40),(67.7,114.0,35.0,330,36,30)]);f=C.bg();f=river(f,C,1,near(112.0,34.9),near(113.5,34.93)+2,10)
    u=ss(T,65.0,66.9)
    for k,s in enumerate(_sp):f=line(f,C.L(s[:max(2,int(70*(u if k!=2 else max(u,ss(T,62.6,64.6)))))],1),(255,165+k*8,60),6 if k!=2 else 9,1 if k==2 else min(1,u*3))
    f=tag(f,C,'桃花峪',113.53,34.96,1,T);return f
def parch(k=1.):
    g=np.linspace(0,1,H)[:,None,None];return np.repeat((np.array([212,226,232])*(1-g)+np.array([186,212,228])*g)*k,W,1).astype(np.float32)
_st=None
def strata(f,topy,sh=1.,off=0):
    "sand texture below per-column top"
    global _st
    if _st is None:s=cv2.resize(cv2.imread(I+'D01_sand.png')[...,:3],(W,1080)).astype(np.float32);_st=np.vstack([s,s[::-1]])
    yy=np.arange(H)[:,None];m=np.clip(yy-topy[None]+.5,0,1)[...,None];f=f*(1-m)+_st[:H]*sh*m;e=np.clip(3-np.abs(yy-topy[None]),0,1)[...,None]*.75;return f*(1-e)+np.array([40,60,80])*e
def s_slope(T):
    u=ss(T,67.7,68.6);z=ss(T,71.0,72.0);xs=np.arange(W,dtype=np.float32);y0=560;dr=26*ss(T,69.2,71.2);top=y0+dr*np.clip((xs-250)/1420,0,1);f=parch();f=strata(f,top);f=np.clip(f,0,255).astype(np.uint8)
    f=water(f,y0-34,T,a=.0) if 0 else f
    o=f.copy();P=np.array([[x,t-20] for x,t in zip(xs[::20],top[::20])]);cv2.fillPoly(o,[np.int32(np.vstack([P,(P+[0,24])[::-1]]))],(74,136,180),cv2.LINE_AA);f=mix(f,o,.95)
    for k in range(14):
        x=(k*150+T*70)%W;y=float(np.interp(x,xs,top))-10;cv2.line(f,(int(x),int(y)),(int(x+46),int(y+.8)),(190,225,240),3,cv2.LINE_AA)
    b=BT[0];x=250+((T-67)*60)%1500;f=spr(f,b,x,float(np.interp(x,xs,top))-10,.20,rot=.02*math.sin(T*3))
    a=ss(T,69.0,69.4)
    if a>0:
        o=f.copy();x1=250+1420*ss(T,69.0,70.2);cv2.arrowedLine(o,(250,400),(int(x1),400),(60,60,210),7,cv2.LINE_AA,tipLength=.02)
        for x in(250,1670):cv2.line(o,(x,370),(x,620),(60,60,210),4,cv2.LINE_AA)
        f=mix(f,o,a);f=ctext(f,'1 公里',W/2,330,92,a,col=GOLD,fnt=SANS,stroke=8,sc=INK)
        f=ctext(f,'↓ %d 厘米'%round(14*ss(T,70.3,71.3)),1500,300,76,ss(T,70.2,70.5),col=CREAM,fnt=SANS,stroke=8,sc=INK)
    if z>0:
        o=f.copy();x,y=560,820;L=620;n=14/18*L
        cv2.rectangle(o,(x,y-22),(x+L-70,y+22),(60,190,245),-1,cv2.LINE_AA);cv2.rectangle(o,(x,y-8),(x+L-70,y+8),(90,214,255),-1);cv2.fillPoly(o,[np.int32([(x+L-70,y-22),(x+L,y),(x+L-70,y+22)])],(176,214,238),cv2.LINE_AA);cv2.fillPoly(o,[np.int32([(x+L-22,y-7),(x+L,y),(x+L-22,y+7)])],(40,40,44),cv2.LINE_AA);cv2.rectangle(o,(x-44,y-22),(x,y+22),(110,110,232),-1,cv2.LINE_AA);cv2.rectangle(o,(x-12,y-22),(x+2,y+22),(190,196,200),-1)
        cv2.polylines(o,[np.int32([(x-44,y-22),(x+L-70,y-22),(x+L,y),(x+L-70,y+22),(x-44,y+22)])],True,(40,44,60),3,cv2.LINE_AA);xe=int(x-44+n*z);cv2.rectangle(o,(x-44,y-92),(xe,y-56),(60,60,210),-1,cv2.LINE_AA);f=mix(f,o,z);f=ctext(f,'14 厘米',x-44+n/2,y-130,50,z,col=CREAM,fnt=SANS,stroke=6,sc=INK);f=ctext(f,'一支铅笔',x+L+130,y,46,z,col=CREAM,fnt=SANS,stroke=6,sc=INK)
    return note(f,'示意：坡度已夸大',u)
# ------- section engine
class TX:L=None
def sect(T,cx,cy,z,topf,lev=None,pools=(),dark=0.):
    "generic cut-away. topf: fn(worldX)->worldY; lev: list of (x0,xa,xb,x1,ytop,ybase); pools:(x0,x1,y)"
    if TX.L is None:
        s=cv2.imread(I+'D01_sand.png')[...,:3];a=np.concatenate([s,s[:,::-1]],1);TX.L=[np.concatenate([a,a[::-1]],0)]
        for _ in range(3):TX.L.append(cv2.resize(TX.L[-1],None,fx=.5,fy=.5,interpolation=cv2.INTER_AREA))
    X=(np.arange(W)-W/2)/z+cx;Y=(np.arange(H)-H/2)/z+cy;tp=topf(X);tp=tp+5*np.sin(X*.013)+3*np.sin(X*.041);f=parch()
    sd=cam(TX.L,cx,cy,z,border=cv2.BORDER_WRAP).astype(np.float32);ty=(tp-cy)*z+H/2;yy=np.arange(H)[:,None];m=np.clip(yy-ty[None]+.5,0,1)[...,None];dp=np.clip((Y[:,None]-1330)/1300,0,1)[...,None];f=f*(1-m)+sd*(1-.4*dp)*m
    if lev:
        for x0,xa,xb,x1,yt,yb in lev:
            lo=np.interp(X,[x0,xa,xb,x1],[yb,yt,yt,yb],left=1e6,right=1e6);M_=(Y[:,None]>=np.maximum(lo,-1e6)[None])&(Y[:,None]<yb);M_=M_.astype(np.float32);M_=cv2.GaussianBlur(M_,(0,0),.8)[...,None];c=np.array([84,124,172],np.float32)*(1+.10*np.sin(Y[:,None]*.24+np.sin(X[None]*.01)))[...,None];c=c+(sd.mean(2,keepdims=True)-150)*.2;f=f*(1-M_)+c*M_
            e=np.clip(2.5-np.abs(yy-((lo-cy)*z+H/2)[None]),0,1)[...,None]*.7*(lo<1e5)[None,:,None]*(lo[None,:,None]<yb-2);f=f*(1-e)+np.array([40,50,66])*e
    e=np.clip(3-np.abs(yy-ty[None]),0,1)[...,None]*.6;f=f*(1-e)+np.array([40,55,75])*e;f=np.clip(f,0,255).astype(np.uint8)
    sx=lambda x:(x-cx)*z+W/2;sy=lambda y:(y-cy)*z+H/2
    for x0,x1,y in pools:
        g=f.copy();g=water(g,sy(y),T,0,W,H,a=.94,amp=6*z,flow=80);t2=tp.copy()
        M_=((X[None]>x0)&(X[None]<x1)&(Y[:,None]<tp[None]))
        for l0,la_,lb,l1,yt,yb in (lev or ()):
            q_=np.interp(X,[l0,la_,lb,l1],[yb,yt,yt,yb],left=1e6,right=1e6);M_=M_&~((Y[:,None]>=q_[None])&(Y[:,None]<yb))
        M_=M_.astype(np.float32);M_=cv2.GaussianBlur(M_,(0,0),.9)[...,None];f=(f*(1-M_)+g*M_).astype(np.uint8)
    return f,sx,sy
PL=P_('F03_plants')
_cs=None
def citystrip(f,sx,sy,z,T,x0=2700,n=2,gy=1330,ppl=True,sc=.60):
    global _cs
    if _cs is None:
        s=cv2.imread(I+'A04_ming.png',-1);ys=np.where((s[...,3]>40).any(1))[0];_cs=s[ys[0]:ys[-1]+1]
    w=_cs.shape[1]*sc
    for k in range(n):f=spr(f,_cs,sx(x0+w*k),sy(gy)+4*z,sc*z,anc=(0,1))
    if ppl:crowd(f,T,8,sy(gy)+6*z,x0=sx(x0-40),x1=sx(x0+w*n),h=74*z,seed=4,roles=('man','woman','porter','scholar'),dy=10*z)
    return f
def s_avul(T):
    XK=(1100,1950,2800,3550);S0=(73.8,78.6,82.0,83.3);G=1330
    act=max(k for k in range(4) if T>=S0[k]-.001);amp=[]
    for k in range(4):
        d=(4.2,2.6,1.3,.9)[k];amp.append(ss(T,S0[k]+(1.9 if k==0 else .9 if k==1 else .2),S0[k]+(1.9 if k==0 else .9 if k==1 else .2)+d))
    def top(X):
        y=np.full_like(X,G,dtype=np.float64)
        for k,x in enumerate(XK):
            y-=190*amp[k]*np.exp(-((X-x)/270)**2)
            dipw=95;y+=(95-60*amp[k])*np.exp(-((X-x)/dipw)**4) if T>=S0[k]-.001 or k==0 else 0
        return y
    z=keys(T,[(73.8,1.15),(77.2,1.0),(79.5,.80),(84.4,.58)]);cx=keys(T,[(73.8,1100),(77.2,1150),(79.6,1600),(82,2150),(84.4,2450)]);cy=keys(T,[(73.8,1300),(77.2,1260),(84.4,1200)])
    x=XK[act];wl=float(top(np.array([x*1.]))[0])-62
    f,sx,sy=sect(T,cx,cy,z,top,pools=[(x-175,x+175,wl)])
    if act>0:
        a=1-ss(T,S0[act]+.5,S0[act]+1.1)
        if a>0:
            X=np.linspace(XK[act-1]+60,x-40,40);Yy=top(X)-10;P=np.stack([sx(X),sy(Yy)],1);u=ss(T,S0[act],S0[act]+.6);P=P[:max(2,int(40*u))];o=f.copy();cv2.polylines(o,[np.int32(P)],False,(74,136,180),int(34*z)+6,cv2.LINE_AA);cv2.polylines(o,[np.int32(P+[0,-5])],False,(180,218,236),5,cv2.LINE_AA);f=mix(f,o,a)
    f=spr(f,BT[1],sx(x),sy(wl)+6,.34*z,rot=.03*math.sin(T*3)) if T-S0[act]>.5 else f
    r=np.random.RandomState(3);o=f.copy()
    for k in range(70):
        p=(T*.55+k*.618)%1;px=x+(r.rand()-.5)*260;yb=float(top(np.array([px]))[0]);py=wl+12+(yb-wl-12)*p
        if yb>wl+14:cv2.circle(o,(int(sx(px)),int(sy(py))),max(2,int(5*z)),(30,70,120),-1,cv2.LINE_AA)
    f=o
    for k,X_ in enumerate((560,1560,2380,3180,3980)):f=spr(f,PL[k%2],sx(X_),sy(float(top(np.array([X_*1.]))[0]))+6*z,.40*z)
    f=big(f,'沙停',sx(1100),sy(1060),90,T,74.9,t1=76.9);f=big(f,'河道垫高 ↑',sx(1100),sy(1000),96,T,77.4,t1=78.8);f=big(f,'水往低处跑 →',sx(1900),sy(950),96,T,79.5,t1=81.3);f=big(f,'再换一条路 →',sx(2750),sy(930),96,T,83.3)
    return vig(f,.22)
# ------- rivers
def olds(f,C,T,t0,st,a=1.,idx=range(7),w=5,d=.9):
    for n,k in enumerate(idx):
        u=ss(T,t0+n*st,t0+n*st+d)
        if u>0 and a>0:f=line(f,C.L(cut(OLD[k],u),2),OC[k],w,a)
    return f
def s_swing(T):
    use('main');C=cam_(T,[(84.3,114.9,35.3,1500,44,0),(87.4,115.5,35.8,1700,48,0),(89.0,115.8,37.0,1500,46,0),(91.2,116.2,34.2,1500,46,0),(93,115.7,35.5,1950,54,4),(95.4,115.8,35.6,2050,60,0)]);f=C.bg();f=river(f,C)
    if T<87.4:
        k=int((T-84.9)/.36)
        if k>=0:
            for j in range(max(0,k-2),k+1):f=line(f,C.L(OLD[(j*3+1)%7],2),OC[(j*3+1)%7],5,[1,.45,.2][k-j])
    else:f=olds(f,C,T,87.4,.25,1,(0,2,3,1));f=olds(f,C,T,89.3,.25,1,(4,5,6))
    f=tag(f,C,'天津',117.2,39.05,ss(T,88.0,88.3),T);f=lying(f,C,'江 淮',118.0,33.35,230,CREAM,win(T,90.0,92.4,.3,.4))
    a=ss(T,92.5,92.8)
    if a>0:f=ctext(f,str(int(ss(T,92.6,94.9)*26)),330,250,190,a,col=GOLD,fnt=SANS,stroke=10,sc=INK);over(f,text('次大改道',54,CREAM,SANS,stroke=7,sc=INK),235,350,a)
    return note(f,'河道走向为示意',ss(T,87.4,88))
def s_fan(T):
    use('main');C=cam_(T,[(95.4,115.8,35.6,2050,62,0),(99.2,115.2,35.4,1700,60,0),(102,114.6,35.2,1300,50,0),(104.8,115.5,35.4,1750,56,0),(106.9,115.7,34.85,1950,56,0),(109.3,115.6,34.95,1800,54,0),(112,115.4,35.3,1350,38,-6),(118.3,115.3,35.2,1250,30,-16),(121.05,114.5,35.05,760,34,0)]);f=C.bg();ap=xy(113.5,34.95)
    lay=ss(T,112.3,112.8)*(1-ss(T,118.2,118.9));g=ss(T,97.1,98.9)
    f=olds(f,C,T,95.3,.2,1-.75*ss(T,98.5,99.3)-.25*ss(T,111.5,112.4),w=4);f=river(f,C,1-.5*lay)
    if lay>0:
        if T<114.2:f=region(f,C,FAN,(250,200,70),1-ss(T,113.5,114.2),.2,.5)
        for k in range(5):
            u=ss(T,112.6+k*1.05,113.6+k*1.05)
            if u>0:Q=ap+(FAN-ap)*(.5+.5*u)*(1-.085*k);f=region(f,C,Q,[(214,150,70),(250,200,90),(226,166,84),(255,214,110),(240,186,90)][k],lay*min(1,u*2),(8+13*k)*u+.5,.72,side=[(150,96,44),(190,130,60)][k%2])
    elif g>0:f=region(f,C,ap+(FAN-ap)*max(.03,g),(250,200,70),1,10*ss(T,109.3,110.2)*(1-ss(T,111.6,112.3))+.2,.5)
    f=tag(f,C,'扇柄 · 山口',113.45,34.98,win(T,99.1,104.4,.3,.3),T)
    a=win(T,102.6,109.3,.3,.3)
    if a>0:
        q=ap+(xy(116.8,34.98)-ap)*ss(T,102.7,104.0);p0,p1=C.P(*ap)[0],C.P(*q)[0];f=arrow(f,p0,p1,(255,255,255),7,a);f=ctext(f,'约 300 公里',(p0[0]+p1[0])/2,(p0[1]+p1[1])/2+56,58,a*ss(T,103.3,103.7),col=CREAM,fnt=SANS,stroke=7,sc=INK)
    for n,lo,la,t0 in(('德州',116.3,37.43,104.9),('济南',117.0,36.66,105.8),('蒙城',116.55,33.27,107.9)):f=tag(f,C,n,lo,la,win(T,t0,111.6,.3,.4),T)
    f=lying(f,C,'冲积扇',115.35,35.15,420,(255,250,220),win(T,110.1,112.3,.3,.4),sp=30)
    if lay>0:f=big(f,'一层 · 一层 · 一层',W/2,170,110,T,115.6,t1=118.2)
    if T>118.4:f=sticker(f,C,CITY[1],114.35,34.66,170,1,back(T,118.7,.5));f=tag(f,C,'开封',114.35,34.66,ss(T,119.0,119.4),T,dy=-190,star=False)
    return f
# ------- block
_b=None
def s_cut(T):
    global _b
    if _b is None:
        sys.path.insert(0,'/home/claude/geo');cwd=os.getcwd();os.chdir('/home/claude/geo')
        src=open('block.py').read().split("if __name__")[0]
        a=src.index("im=cv2.imread('seq/E05");b=src.index("SX,SY=");src=src[:a]+src[b:]
        src=src.replace("@njit(parallel=True,fastmath=True)\ndef render(","@njit(parallel=True,fastmath=True)\ndef render(Y0,").replace("lo=(0.,0.,-D)[k]","lo=(0.,Y0,-D)[k]").replace("if x<0 or y<0 or","if x<0 or y<Y0 or").replace("bg=(222-46*v,216-38*v,206-30*v)","bg=(74-30*v,46-16*v,28-8*v)").replace("def shot(cam,tgt,fov,W=1920,H=1080,sc=2)","def shot(cam,tgt,fov,Y0=0.,W=1920,H=1080,sc=1)").replace("o=render(W*sc","o=render(Y0,W*sc")
        src=src.replace("iy=min(ny-1,max(0,int(y/SY*ny)))\n            if z<hz[iy,ix]:hit=2","iy=min(ny-1,max(0,int(y/SY*ny)))\n            if z<hz[iy,ix]:hit=2")
        src=src.replace("LO0,LO1,LA0,LA1=112.55,116.45,34.80,36.08","LO0,LO1,LA0,LA1=112.55,116.45,33.70,36.08").replace("def dem(NX=1400,NY=560)","def dem(NX=1400,NY=1000)")
        src=src.replace("SX,SY=","tex=None\nSX,SY=",1)
        src=src.replace('D=46.','D=62.').replace('z*1.7','z*.5').replace('x*.5+','x*.13+').replace('.2+9.5*ss_','.2+13.*ss_').replace('.3+19*ss_','.3+24*ss_');ns={'__name__':'blk'};exec(compile(src,'blk','exec'),ns);_b=ns
        m=use('main');p0=xy(ns['LO0'],ns['LA0']);p1=xy(ns['LO1'],ns['LA1']);n=2800,2000;mx,my=np.meshgrid(np.linspace(p0[0],p1[0],n[0])*2,np.linspace(p0[1],p1[1],n[1])*2);ns['tex']=cv2.remap(np.ascontiguousarray(m.T[0]),mx.astype(np.float32),my.astype(np.float32),cv2.INTER_LINEAR).astype(np.float32);os.chdir(cwd)
    B=_b;SX,SY=B['SX'],B['SY'];Yk=(34.80-B['LA0'])*111;c=ss(T,121.9,123.3);Y0=Yk*c;u=ss(T,123.3,133.4)
    cam0=np.array([SX*.46,-250+40*c,lerp(230,92,ss(T,121.5,123.8))]);cam0+=np.array([-60*u,Yk*c*.95+10*u,-6*u]);tg=np.array([SX*.48,lerp(SY*.42,Yk+10,ss(T,121.2,123.6)),-16.])
    z=.66-.08*ss(T,123.3,128)-.12*ss(T,131.5,133.4);f,P=B['shot'](cam0,tg,z,float(Y0))
    for s,x,zz,t0 in(('黄河泥沙',.80,-5.5,125.1),('更早的河流、湖泊沉积',.56,-24,127.8),('基岩',.20,-26,131.6)):
        a=ss(T,t0,t0+.25)
        if a>0:q=P((SX*x,Y0,zz));f=ctext(f,s,q[0],q[1],52,a,scale=1+.3*(1-a),col=CREAM,stroke=7,sc=INK)
    hs=lambda lo,la:B['hz'][int(np.clip((la-B['LA0'])/(B['LA1']-B['LA0'])*999,0,999)),int((lo-B['LO0'])/(B['LO1']-B['LO0'])*1399)]
    a=ss(T,122.9,123.3)
    for n,lo,la in(('开封',114.35,34.815),('郑州',113.65,34.815)):
        q=P(((lo-B['LO0'])*91,(la-B['LA0'])*111,hs(lo,la)))
        if a>0:o=f.copy();cv2.line(o,(int(q[0]),int(q[1])),(int(q[0]),int(q[1]-110)),(255,255,255),3,cv2.LINE_AA);cv2.circle(o,(int(q[0]),int(q[1])),8,(60,80,235),-1,cv2.LINE_AA);f=mix(f,o,a);f=ctext(f,n,q[0],q[1]-140,48,a,col=CREAM,stroke=6,sc=INK)
    return note(f,'地表为真实影像与高程（垂直放大 11 倍）；地层为示意，厚度未按比例',ss(T,123.3,123.8))
def s_six(T):
    b=[x for x in(0,980,1760,2540,3480,4300,5200)];o=-290
    cy=keys(T,[(133.4,3000),(137.5,3000),(138.5,b[1]+o),(139.9,b[1]+o),(140.8,b[2]+o),(142.1,b[2]+o),(143.0,b[3]+o),(144.7,b[3]+o),(145.7,b[4]+o),(151.9,b[4]+o),(153.1,b[5]+o),(154.9,b[5]+o),(156.6,b[6]+o),(161.5,b[6]+o+20)]);z=math.exp(keys(T,[(133.4,math.log(.235)),(135.0,math.log(.165)),(137.5,math.log(.165)),(138.5,math.log(.86)),(161.5,math.log(.9))]))
    L=[1]*7
    if T>138:
        k=[0,137.6,140,142.3,144.8,151.5,155.4,999];c=max(i for i in range(7) if T>=k[i]);L=[.22+.78*ss(T,k[i],k[i]+.6)*(1-ss(T,k[i+1],k[i+1]+.6)) if i>=1 else .25 for i in range(7)]
    f=world(cy,z,T,L,hud=ss(T,134.2,135),dash=ss(T,135.5,136) if T<138 else ss(T,157.0,157.8))
    if T>159.3:f=big(f,'至今没有找到',W/2,210,110,T,159.5,col=CREAM)
    return vig(f,.28)
_fs=None
def s_foss(T):
    global _fs
    if _fs is None:
        g=np.zeros((H,W,3),np.float32);yy=np.arange(H)[:,None];xs=np.arange(W)[None]
        w=18*np.sin(xs*.006)+9*np.sin(xs*.017);y=yy+w;k=(y//92).astype(int);cs=np.array([(112,128,140),(138,152,160),(98,112,126),(150,160,166),(120,138,152)],np.float32);g=cs[k%5]*(1+.05*np.sin(y*.5))[...,None];r=np.random.RandomState(2);g+=cv2.GaussianBlur(r.randn(H,W).astype(np.float32),(0,0),1.5)[...,None]*16;g[np.abs(y%92)<3]*=.6;g=np.clip(g,0,255).astype(np.uint8)
        def amm(cx,cy,R,rot):
            th=np.linspace(0,6*np.pi,260);rr=R*np.exp(.13*(th-6*np.pi));P=np.stack([cx+rr*np.cos(th+rot),cy+rr*np.sin(th+rot)],1)
            for i in range(len(P)-1):cv2.line(g,tuple(np.int32(P[i])),tuple(np.int32(P[i+1])),(70,82,96),max(3,int(rr[i]*.42)),cv2.LINE_AA)
            for i in range(len(P)-1):cv2.line(g,tuple(np.int32(P[i])),tuple(np.int32(P[i+1])),(178,200,214),max(2,int(rr[i]*.32)),cv2.LINE_AA)
            for i in range(0,len(P),5):
                v=np.array([math.cos(th[i]+rot),math.sin(th[i]+rot)])*rr[i]*.15;cv2.line(g,tuple(np.int32(P[i]-v)),tuple(np.int32(P[i]+v)),(112,132,148),2,cv2.LINE_AA)
        def fish(cx,cy,s):
            cv2.line(g,(cx-s,cy),(cx+s,cy),(190,208,220),5,cv2.LINE_AA)
            for i in range(11):x=int(cx-s*.75+i*s*.15);h=int(s*.30*math.sin((i+2)/13*math.pi));cv2.line(g,(x,cy),(x-12,cy-h),(190,208,220),3,cv2.LINE_AA);cv2.line(g,(x,cy),(x-12,cy+h),(190,208,220),3,cv2.LINE_AA)
            cv2.ellipse(g,(cx+s+14,cy),(36,26),0,0,360,(178,200,214),-1,cv2.LINE_AA);cv2.circle(g,(cx+s+24,cy-6),5,(60,70,84),-1,cv2.LINE_AA);cv2.fillPoly(g,[np.int32([(cx-s,cy),(cx-s-50,cy-36),(cx-s-34,cy),(cx-s-50,cy+36)])],(178,200,214),cv2.LINE_AA)
        amm(300,330,120,.4);amm(700,640,90,2);amm(210,800,70,1);fish(560,430,150);amm(1180,350,100,1);fish(1500,700,170)
        for cx,cy in((440,800),(820,300),(1300,800)):
            p=np.int32([(cx+(50+20*r.rand())*math.cos(a),cy+(34+14*r.rand())*math.sin(a)) for a in np.linspace(0,2*np.pi,9)[:-1]]);cv2.fillPoly(g,[p],(92,104,116),cv2.LINE_AA);cv2.polylines(g,[p],True,(60,70,82),3,cv2.LINE_AA)
        _fs=g
    u=ss(T,164.3,165.1);f=push(_fs,1.02+.02*(T-161.4),.4,.5)
    if u>0:
        g=world(3480-250,.66,T,[.6,.7,.8,.9,1,.8,.6],hud=0);x=int(lerp(W,W*.0,u))
        f[:,x:]=g[:,x:] if x>0 else g;cv2.rectangle(f,(x-5,0),(x+5,H),(245,250,255),-1)
    f=big(f,'别处：石头 · 化石',W/2,170,104,T,162.5,t1=164.3,col=CREAM);f=big(f,'开封：城市',W/2,170,130,T,166.0);return vig(f,.3)
KR=resamp(smooth(ll([(113.85+(a-928)/868*1.3,35.28-(b-712)/700*.86) for a,b in((935,1022),(1010,995),(1085,968),(1130,1003),(1200,1010),(1260,1015),(1320,1015),(1345,1003),(1375,1020),(1410,1003),(1450,1018),(1490,1012),(1530,1030),(1545,1015),(1525,975),(1570,955),(1575,900),(1610,865),(1605,800),(1640,770),(1655,735),(1690,715))])),160)
KC=(114.35,34.79);KN=(114.35,34.895)
def kcity(f,C,T,w=17,a=1.,k=1):return sticker(f,C,CITY[k],*KC,w,a,1)
def s_far(T):
    use('kf');C=cam_(T,[(167.1,114.4,34.86,120,42,0),(171.7,114.38,34.85,92,34,-6)]);f=C.bg();f=line(f,C.L(KR,.3),(255,165,60),8,.9);f=kcity(f,C,T);f=tag(f,C,'开封',*KC,1,T,dy=-235 if 0 else -int(C.P(*xy(*KC))[1]*6.6)-12,star=False)
    u=ss(T,168.4,169.3);a=ss(T,168.3,168.6)
    if a>0:p,q=C.P(*xy(114.40,34.90))[0],C.P(*xy(114.40,34.80))[0];x=C.P(*xy(114.49,34.85))[0][0];d=x-p[0];p=p+[d,0];q=q+[d,0];f=arrow(f,(p+q)/2,p+(1-u)*(q-p)/2,(255,255,255),8,a);f=arrow(f,(p+q)/2,q+(1-u)*(p-q)/2,(255,255,255),8,a);f=ctext(f,'约 10 公里',p[0]+210,(p[1]+q[1])/2,72,a,col=GOLD,fnt=SANS,stroke=8,sc=INK)
    f=lying(f,C,'黄 河',114.53,34.97,18,GOLD,1,rot=-4)
    if T>169.8:f=big(f,'？',W/2,190,230,T,170.0)
    return f
TR=resamp(np.vstack([HH[:near(113.55,34.93)],ll([(113.55,34.95),(114.2,35.25),(114.55,35.58),(115.0,35.78)])]),900);NB=np.vstack([TR,OLD[2]])
HUA=resamp(ll([(114.55,35.58),(115.1,35.3),(115.9,35.35),(116.35,35.05),(116.7,34.75),(117.2,34.28),(117.9,34.0),(118.5,33.85),(119.0,33.6),(119.4,33.8),(120.2,34.3)]),120)
L2=resamp(ll([(113.95,35.02),(114.4,35.08),(114.8,35.02),(115.5,34.75),(116.35,34.5),(117.2,34.28)]),90)
def s_song(T):
    use('main');C=cam_(T,[(171.6,114.6,35.3,1000,42,0),(175.3,115.0,35.8,1400,46,0),(177.6,115.9,36.9,1900,52,0),(180.2,115.7,36.6,1800,50,0),(181.6,114.8,35.5,700,36,0),(184.3,114.9,35.4,800,38,0),(187.0,116.8,34.35,1650,50,4),(189.65,114.7,34.95,620,34,0)]);f=C.bg()
    a=1-ss(T,172.9,174.6);f=river(f,C,a) if a>0 else river(f,C,1,0,near(113.55,34.93))
    nb=ss(T,175.9,178.9);d=1-.85*ss(T,184.3,185.4)
    if T>174.4:f=line(f,C.L(TR,2),(255,165,60),7,ss(T,174.4,175.4)) if 0 else f
    if nb>0:
        n0=near(113.55,34.93);Q=NB[int(len(TR)*.55):];f=line(f,C.L(cut(Q,nb),2),(255,165,60),7,d)
    f=tag(f,C,'天津',117.2,39.05,win(T,178.4,181.0,.3,.3),T);f=lying(f,C,'北宋 · 黄河北流',116.75,36.9,420,GOLD,win(T,177.0,180.9,.4,.4),rot=-52,sp=8)
    if T>180.4:
        f=year(f,'1128年',T,180.5,184.0);b=C.P(*xy(114.55,35.58))[0]
        if T<185:
            p=ss(T,182.6,183.0);f=tag(f,C,'滑县决口',114.55,35.58,win(T,181.4,185.2,.3,.3),T,star=True)
            if p>0:
                r=(T*1.6)%1;o=f.copy();cv2.circle(o,tuple(np.int32(b)),int(20+110*r),(60,70,235),6,cv2.LINE_AA);f=mix(f,o,(1-r)*.9)
        u=ss(T,184.4,187.0)
        if u>0:f=line(f,C.L(cut(HUA,u),2),(90,215,255),7,1-.7*ss(T,187.6,188.2))
        f=lying(f,C,'淮 河',117.5,33.0,260,CREAM,win(T,185.9,188.3,.3,.3))
        for Q,t0,t1 in((L2,187.6,188.6),(HH[near(113.55,34.93):near(114.82,34.95)],188.5,1e9)):
            u=ss(T,t0,t0+.7)
            if u>0:f=line(f,C.L(cut(Q,u),2),(90,215,255) if t1<1e8 else (255,120,60),8,1-.7*ss(T,t1,t1+.5))
    f=tag(f,C,'开封',*KF,1,T);return note(f,'河道走向为示意',ss(T,176,176.5))
def s_photo(T):return over(ph('R08_02.jpg',(.55,.55,1.05),(.62,.6,1.2),gam=.85)((T-189.6),2.7,T),text('开封柳园口 · 黄河岸边 · 实拍',30,CREAM,SANS,stroke=4,sc=INK),50,46)
def s_line(T):
    use('kf');C=cam_(T,[(192.2,114.36,34.86,80,40,0),(195.9,114.36,34.85,62,24,50)]);f=C.bg();f=line(f,C.L(KR,.3),(255,165,60),9,.9);a,b=xy(114.35,34.925),xy(114.35,34.775);u=ss(T,193.2,195.0);Q=np.array([a+(b-a)*k for k in np.linspace(0,1,40)])
    B=C.L(Q);Tp=C.L(Q,5*ss(T,192.8,193.6));n=max(2,int(40*u));o=f.copy();cv2.fillPoly(o,[np.int32(np.vstack([B[:n],Tp[:n][::-1]]))],(60,60,235),cv2.LINE_AA);f=mix(f,o,.45*ss(T,192.9,193.3));f=line(f,Tp[:n],(255,90,80),6,ss(T,192.9,193.2));f=kcity(f,C,T,14)
    f=tag(f,C,'黄河边',114.35,34.925,ss(T,192.6,192.9),T,dy=-150,star=False);return tag(f,C,'开封城',114.35,34.775,ss(T,194.3,194.6),T,dy=-int(C.P(*xy(*KC))[1]*5.4)-14,star=False)
def perched(T,g,lv,cx,cy,z,note_=True,boats=True,fl=None):
    "g: 0 natural low bed .. 1 full; lv: levee growth"
    G=1330;RB=lerp(1400,1010,g);LT=lerp(G-5,lerp(1180,800,g),lv)
    def top(X):return np.interp(X,[0,250,620,760,900,1980,2120,2260,2640,1e5],[G,G,LT,LT,RB,RB,LT,LT,G,G])
    WL=min(RB-105,G-25) if lv<.5 else RB-105
    WL=lerp(G-22,RB-105,lv)
    lev=[(250,620,760,1000,LT,G),(1880,2120,2260,2640,LT,G)] if lv>.02 else None
    f,sx,sy=sect(T,cx,cy,z,top,lev,[(640,2240,WL)])
    for X_,s_ in((690,.42),(2190,.42)):f=spr(f,PL[0],sx(X_),sy(LT)+8*z,s_*z*ss(lv,.5,1)) if lv>.5 else f
    f=citystrip(f,sx,sy,z,T)
    if boats:
        for b,x0,v,sc in((0,1150,6,.34),(1,1750,-7,.34)):f=spr(f,BT[b],sx(x0+v*(T%20)),sy(WL+16+3*math.sin(T*2+b)),sc*z,rot=.012*math.sin(T*1.7+b))
    return f,sx,sy,RB,WL,LT
def dash(f,x0,x1,y,col=(60,60,225),a=1.,w=4):
    o=f.copy()
    for x in range(int(x0),int(x1),26):cv2.line(o,(x,int(y)),(x+14,int(y)),col,w,cv2.LINE_AA)
    return mix(f,o,a)
def s_rev(T):
    if T<198.1:
        f,sx,sy,RB,WL,LT=perched(T,1,1,2250,1180,keys(T,[(195.8,.52),(198.1,.44)]));f=big(f,'反着的',W/2,180,170,T,196.8);return vig(note(f,'示意图，高差已夸大'),.22)
    if T<202.25:
        def top(X):return 1330-330*(1-np.exp(-((X-2200)/820)**2))+0*X
        z=keys(T,[(198.1,.52),(202.3,.46)]);f,sx,sy=sect(T,2200,1180,z,top,pools=[(1700,2700,1262)])
        for X_,k,s in((700,0,.42),(3700,1,.42),(1300,1,.34),(3250,0,.36)):f=spr(f,PL[k],sx(X_),sy(float(top(np.array([X_*1.]))[0]))+8*z,s*z)
        f=citystrip(f,sx,sy,z,T,3300,1,1046,False,.5) if 0 else f;f=spr(f,BT[0],sx(2200+8*(T-198)),sy(1278),.34*z)
        a=ss(T,200.5,200.9)
        for s in(-1,1):
            for k in range(3):
                q=((T*.55+k/3)%1);X_=2200+s*(1250-760*q);y=float(top(np.array([X_]))[0])-26;X2=X_-s*120;y2=float(top(np.array([X2]))[0])-26;f=arrow(f,(sx(X_),sy(y)),(sx(X2),sy(y2)),(120,200,250),9,a*min(1,4*q*(1-q)+.2))
        f=big(f,'最低处',sx(2200),sy(1120),84,T,199.2,col=CREAM);return vig(big(f,'正常的河',W/2,150,120,T,198.3),.22)
    g=keys(T,[(206.3,0),(211.9,.96),(213.4,1)]);lv=ss(T,204.3,205.9);z=keys(T,[(202.3,.62),(206,.58),(212,.46),(216.5,.42),(217.9,.44),(219.9,.52)]);cx=keys(T,[(202.3,1450),(206,1450),(212,2150),(217.9,2250),(219.9,2450)]);cy=keys(T,[(202.3,1250),(212,1180),(219.9,1130)])
    f,sx,sy,RB,WL,LT=perched(T,g,lv,cx,cy,z)
    f=big(f,'大堤',sx(690),sy(LT-210),72,T,204.9,t1=206.6,col=CREAM);f=big(f,'大堤',sx(2190),sy(LT-210),72,T,204.9,t1=206.6,col=CREAM)
    if 206<T<211.9:f=big(f,'河床 ↑',sx(1440),sy(RB+80),84,T,208.3);f=big(f,'大堤 ↑',sx(2190),sy(LT-210),72,T,209.8,col=CREAM)
    a=ss(T,212.3,212.8)
    if a>0:
        f=dash(f,sx(1450),sx(2960),sy(RB),a=a);f=dash(f,sx(2560),sx(3000),sy(1330),a=a);x=sx(2870)
        b=ss(T,214.9,215.3)
        if T<214.9:f=big(f,'河比城高',W/2,150,130,T,212.4)
        else:f=arrow(f,(x,sy(1170)),(x,sy(RB)+4),(225,60,60),6,b);f=arrow(f,(x,sy(1170)),(x,sy(1330)-4),(225,60,60),6,b);f=ctext(f,'4～6 米' if T<218.9 else '还要更高',x+30,sy(880),110 if T<218.9 else 120,ss(T,215.9,216.2) if T<218.9 else ss(T,218.9,219.1),col=GOLD,fnt=SANS,stroke=9,sc=INK);f=ctext(f,'黄河下游普遍' if T<218.9 else '开封段',x+30,sy(880)-100,46,ss(T,215.5,215.8),col=CREAM,fnt=SANS,stroke=6,sc=INK)
    return vig(note(f,'示意图，高差已夸大'),.22)
LOWQ=resamp(HH[near(113.5,34.93):near(118.3,37.5)],110)
def s_hang(T):
    use('main');C=cam_(T,[(219.8,114.5,35.25,600,30,-10),(223,114.6,35.35,820,32,8)]);f=C.bg();f=river(f,C);f,Tp=raised(f,C,FULLQ,46*ss(T,219.7,220.5),1);f=boatson(f,C,FULLQ,Tp,T,((.28,0,58,0),(.62,1,40,1)),1);f=sticker(f,C,CITY[1],114.35,34.45,135,1,1);return note(big(f,'地上悬河',W/2,190,200,T,220.2),'示意：高差已夸大')
HAI=wob(ll([(113.6,35.6),(114.9,35.85),(116.2,36.65),(117.6,37.7),(118.1,38.6),(117.6,39.6),(116.3,40.4),(114.8,39.9),(114.2,38.2),(113.9,36.6)]),1.2,s=8);HUI=wob(ll([(113.3,34.3),(114.4,34.65),(115.2,34.85),(116.5,35.6),(117.6,35.9),(119.2,34.9),(120.2,33.6),(119.4,32.7),(117.2,32.5),(115.2,32.1),(113.6,32.7)]),1.2,s=9)
def s_rain(T):
    use('main');C=cam_(T,[(223,114.9,35.6,1300,40,4),(226,115.8,36.0,1900,46,0),(232.35,115.9,35.7,2000,44,-6)]);f=C.bg()
    a=ss(T,225.2,225.8);b=ss(T,227.2,227.8)
    if a>0:f=region(f,C,HAI,(80,160,255),a,.3,.42);f=lying(f,C,'海河流域',115.6,38.0,320,CREAM,a*(1-ss(T,230.2,230.6)),sp=8)
    if b>0:f=region(f,C,HUI,(70,215,160),b,.3,.42);f=lying(f,C,'淮河流域',117.2,34.5,330,CREAM,b,sp=8)
    o=.9*ss(T,225.3,225.9)
    for al,L_ in((a,((114.9,36.1,115.3,37.6),(116.2,37.0,116.6,38.5),(117.1,37.6,117.3,38.7))),(b,((114.6,34.5,115.2,33.1),(115.7,34.9,116.6,33.2),(116.9,35.5,118.4,33.7)))):
        if al>0:
            for k,(x0,y0,x1,y1) in enumerate(L_):
                q=(T*.5+k*.3)%1;A_,B_=C.P(*xy(x0,y0))[0],C.P(*xy(x1,y1))[0];f=arrow(f,A_+(B_-A_)*q*.45,A_+(B_-A_)*(.45+q*.5),(255,255,255),8,al*min(1,5*q*(1-q)))
    f=river(f,C);f,Tp=raised(f,C,LOWQ,34*ss(T,223,224.2)+10*ss(T,229.4,230.6),1,pw=.3);f=boatson(f,C,LOWQ,Tp,T,((.3,0,70,0),),1)
    w=win(T,223,227.3,.3,.8);f=rain(f,T,420,.5*w) if w>0 else f
    for x,y,s,v in((420,90,110,12),(1480,70,130,-10)):f=cloud(f,x+v*(T-223),y,s,w) if w>0 else f
    f=big(f,'流不进黄河',W/2,170,120,T,224.3,t1=225.6,col=CREAM);return note(big(f,'一道分水的山梁',W/2,170,130,T,230.6),'示意：高差已夸大',1 if T>227.5 else 0)
SQ=resamp(OLD[4],110)
def s_1855(T):
    use('main');C=cam_(T,[(232.35,116.4,35.0,1900,48,0),(234.6,115.0,34.95,620,34,0),(236.6,115.0,35.0,600,34,0),(238.6,116.6,36.0,1700,50,0),(240.6,116.8,34.6,1500,46,0),(243.6,116.2,34.5,900,34,0),(247.45,116.5,34.45,760,28,8)]);f=C.bg();n0=near(114.82,34.95);f=river(f,C,1,0,n0);dry=ss(T,239.6,241.4);up=ss(T,243.0,244.9)
    if dry<1:f=line(f,np.vstack([C.L(HH[n0-3:n0],2),C.L(SQ,2)]),(255,165,60),7,1-dry)
    if dry>0:f,_=raised(f,C,SQ,.8+34*up,dry,GREYC,False,pw=.35)
    u=ss(T,236.8,238.5)
    if u>0:f=river(f,C,1,n0,n0+int((1399-n0)*u),8,(255,120,60))
    f=year(f,'1855年',T,234.1,238.9);f=tag(f,C,'兰考决口',114.86,34.93,win(T,235.2,239.2,.3,.4),T)
    if 235.8<T<238:
        b=C.P(*xy(114.86,34.93))[0];r=(T*1.6)%1;o=f.copy();cv2.circle(o,tuple(np.int32(b)),int(20+110*r),(60,70,235),6,cv2.LINE_AA);f=mix(f,o,(1-r)*.9)
    f=lying(f,C,'今天的黄河',116.55,36.95,330,GOLD,win(T,237.9,240.3,.3,.4),rot=-38,sp=8);f=tag(f,C,'废黄河',116.3,34.5,ss(T,241.0,241.4),T,dy=-60 if T<243 else -150,star=False)
    if T>244.6:
        p,k=C.P(*SQ[46]);q=C.P(SQ[46][0],SQ[46][1],ST.hz_(*SQ[46])+34*up)[0];p=p+[40,0];q=q+[40,0];f=arrow(f,(p+q)/2,q,(255,80,70),7);f=arrow(f,(p+q)/2,p,(255,80,70),7);f=big(f,'高出地面 4～8 米',W/2,200,130,T,245.1)
    return note(f,'示意：高差已夸大',ss(T,243.2,243.7))
def s_old(T):
    if T<255.6:f=OLDS.split(0,1,np.interp(T,[247.4,248.3,250.2,253.5,255.6],[139.5,140.9,142.1,145.15,147.49]))
    else:f=OLDS.sand(0,1,float(np.interp(T,[255.6,256.6,261.15],[147.5,149.5,154.0])))
    return f
def s_1642(T):
    if T<265.5:
        use('kf');C=cam_(T,[(261.1,114.37,34.86,95,38,0),(265.5,114.36,34.83,62,32,8)]);f=C.bg();f=dim(f,.8);f=line(f,C.L(KR,.3),(255,165,60),9,.9);u=ss(T,262.6,265.3);b0=xy(114.35,34.90);c0=xy(114.35,34.765)
        if u>0:
            P=[];n=40
            for k in range(n+1):q=k/n*u;P.append((b0+(c0-b0)*q,(.5+9*q**.8)*(1+.12*math.sin(k*1.7+T*3))))
            tip=[(c[0]+P[-1][1]*math.cos(a),c[1]+P[-1][1]*.75*math.sin(a)) for c in[P[-1][0]] for a in np.linspace(0,np.pi,12)];Q=np.array([(c[0]+w,c[1]) for c,w in P]+tip+[(c[0]-w,c[1]) for c,w in P[::-1]]);S_=C.L(Q,.1);g=f.copy();cv2.fillPoly(g,[np.int32(S_)],(78,140,186),cv2.LINE_AA);n_=f.copy();n_=water(n_,-30,T,a=1,flow=200);M_=np.zeros((H,W),np.float32);cv2.fillPoly(M_,[np.int32(S_)],.92);M_=cv2.GaussianBlur(M_,(0,0),2)[...,None];f=(f*(1-M_)+n_*M_).astype(np.uint8);f=line(f,S_,(230,240,245),3,.5)
        f=kcity(f,C,T,15);f=tag(f,C,'掘堤',114.35,34.90,win(T,262.0,266,.3,.3),T);f=rain(f,T,300,.3);return year(f,'1642年',T,261.2)
    if T<269.2:f=OLDS.vig(push(mud('D3',keys(T,[(265.5,95),(268.6,340),(269.2,350)])),1.18+.02*(T-265.5),.5,.5),.3);return big(f,'城墙像一只碗',W/2,150,120,T,265.9)
    if T<271.5:return over(ph('R06_01.jpg',(.55,.45,1.05),(.55,.5,1.25),gam=.85)(T-269.2,2.3,T),text('明代永宁王府出土建筑构件 · 河南博物院 · 实拍',30,CREAM,SANS,stroke=4,sc=INK),50,46)
    f=parch();xs=np.arange(W);u=ss(T,271.5,272.9);f=np.clip(f,0,255).astype(np.uint8);f=spr(f,_wang(),W/2,900,1.55,anc=(.5,1.));top=900-430*u+9*np.sin(xs*.007)+4*np.sin(xs*.021);f=np.clip(strata(f.astype(np.float32),top.astype(np.float32)),0,255).astype(np.uint8);o=f.copy();x=1560
    cv2.line(o,(x,900),(x,int(900-430*u)),(60,60,225),7,cv2.LINE_AA);cv2.line(o,(x-28,900),(x+28,900),(60,60,225),7,cv2.LINE_AA);cv2.line(o,(x-28,int(900-430*u)),(x+28,int(900-430*u)),(60,60,225),7,cv2.LINE_AA);f=o;f=spr(f,person('man',4,0),x-110,905,430/3*1.7/245*1.05);return vig(big(f,'3 米淤泥',1060,690,150,T,272.0),.25)
def mud(k,i):
    f=bl(k,i);h=cv2.cvtColor(f,cv2.COLOR_BGR2HSV);m=((h[...,0]>34)&(h[...,0]<110)&(h[...,1]>12)&(h[...,2]>70)).astype(np.float32);m=cv2.GaussianBlur(cv2.morphologyEx(m,cv2.MORPH_OPEN,np.ones((5,5))),(0,0),1.6)[...,None];v=h[...,2:3].astype(np.float32)/255;return np.clip(f*(1-m)+np.array([104,158,196])*(.25+.95*v)*m,0,255).astype(np.uint8)
def _wang():
    s=cv2.imread(I+'A04_ming.png',-1);ys=np.where((s[...,3]>40).any(1))[0];return s[ys[0]:ys[-1]+1]
def s_1841(T):
    if T<279.9:
        use('kf');C=cam_(T,[(273.7,114.36,34.84,70,36,0),(277.5,114.35,34.80,40,38,-8),(279.9,114.35,34.795,34,40,-10)]);f=dim(C.bg(),.85);f=line(f,C.L(KR,.3),(255,165,60),9,.9);c=xy(*KC);u=ss(T,274.9,276.6);ring=lambda r,e=1.:np.array([c+[r*math.cos(a)*(1+.05*math.sin(a*5+1)),r*e*math.sin(a)*(1+.06*math.cos(a*4))] for a in np.linspace(0,2*np.pi,80)])
        if u>0:
            M_=np.zeros((H,W),np.float32);A_=np.vstack([[xy(114.345,34.90)],[xy(114.33,34.83)]]);cv2.fillPoly(M_,[np.int32(C.L(ring(6+9*u,.8)))],1.);s=C.L(np.array([xy(114.33,34.90),xy(114.37,34.90),xy(114.40,34.81),xy(114.30,34.81)]));cv2.fillPoly(M_,[np.int32(s)],min(1,u*2));M_=cv2.GaussianBlur(M_,(0,0),3)[...,None]*.92;g=water(f.copy(),-30,T,a=1,flow=120);f=(f*(1-M_)+g*M_).astype(np.uint8)
        f=_wall(f,C,c,1);f=sticker(f,C,CITY[0],114.35,34.784,9.2,1,1);f=year(f,'1841年',T,273.75);f=big(f,'围城 8 个月',W/2,170,120,T,276.4,t1=278.1,col=CREAM);return big(f,'城墙挡住了水',W/2,170,120,T,278.5)
    return vig(grade(kb(OLDS.img('C06_village_sand'),(T-279.9)/1.7,(.5,.55,1.05),(.5,.62,1.2)),1.05,.9),.3)
def _wall(f,C,c,a):
    d=6.2;P=[c+np.array(v)*d*np.array([1,.62]) for v in((-1,-1),(1,-1),(1,1),(-1,1))];F_=[];hgt=1.9
    G=C.L(np.array(P),0);U=C.L(np.array(P),hgt);o=f.copy();cv2.fillPoly(o,[np.int32(G)],(120,176,206),cv2.LINE_AA)
    for i,j in((0,1),(1,2),(3,0),(2,3)):
        q=np.int32([G[i],G[j],U[j],U[i]]);cv2.fillPoly(o,[q],(104,124,140) if (i,j)!=(2,3) else (128,148,162),cv2.LINE_AA);cv2.polylines(o,[q],True,(50,60,74),3,cv2.LINE_AA)
    return o
def s_gate(T):
    if T<285.0:
        use('kf');C=cam_(T,[(281.5,114.34,34.80,36,46,0),(285.05,114.327,34.795,13,50,6)]);f=C.bg();f=tag(f,C,'顺天门遗址',114.3265,34.7945,ss(T,281.9,282.3),T);return f
    return OLDS.soil(0,1,float(np.interp(T,[285.0,286.2,287.6,288.9,291.45,291.55,292.65,293.7],[335.4,336.0,338.5,339.2,343.85,344.3,345.4,346.4])))
def s_why(T):
    f=grade(kb(OLDS.img('C04_mudplain'),(T-293.6)/3.9,(.5,.5,1.05),(.5,.5,1.15)),1.05,.92);crowd(f,T,22,720,h=150,seed=12,roles=('man','woman','porter','scholar','farmer'),dy=170);return vig(big(f,'为什么不搬走？',W/2,230,150,T,294.3,t1=295.6) if T<295.9 else big(f,'地 理',W/2,230,210,T,296.25),.3)
AN=P_('F01_animals');AN=[outline(a,8) for a in AN];WH=[outline(PL[min(3,len(PL)-1)],7)]
BH=resamp(smooth(ll([(119.45,32.25),(119.4,32.55),(119.15,33.2),(118.5,33.02),(117.9,33.48),(117.0,33.65),(116.4,33.93),(115.65,34.4),(115.05,34.47),(114.78,34.55),(114.35,34.78)])),260)
def s_plain(T):
    use('main');C=cam_(T,[(297.4,115.4,35.0,1000,32,-6),(301.5,115.6,35.1,1150,34,2),(303.6,116.6,34.0,1500,44,0),(307.3,116.2,34.1,1400,42,0),(311.5,114.9,34.7,1000,38,0)]);f=C.bg();f=river(f,C,1-.6*ss(T,301.5,302.5))
    a=win(T,299.6,302.2,.3,.5)
    if a>0:
        for k,(lo,la) in enumerate(((114.6,35.4),(115.1,34.5),(115.9,35.1),(116.3,34.4),(115.4,35.75),(114.2,34.3),(116.6,35.5),(115.3,34.95))):f=sticker(f,C,WH[0],lo,la,58,a,back(T,299.7+k*.07,.4),rot=.05*math.sin(T*2+k))
    a=win(T,300.5,304,.3,.5)
    if a>0:
        for k,(i,lo,la,v) in enumerate(((0,114.5,34.2,.10),(1,115.8,34.75,.13),(2,114.9,35.1,.09))):f=sticker(f,C,AN[i%len(AN)],lo+(T-300)*v,la,92,a,back(T,300.6+k*.15,.4))
    u=ss(T,302.3,304.0);b=win(T,302.3,308.6,.1,.6)
    if u>0:
        f=line(f,C.L(cut(BH[::-1],u),2),(90,205,255),7,b if T<306 else max(b,.35));f=lying(f,C,'汴 河',116.0,33.72,240,(190,240,255),win(T,303.4,308.4,.3,.4),rot=26);f=tag(f,C,'江南',119.45,32.25,win(T,304.2,308.4,.3,.4),T)
        for k in range(6):
            p=(T*.075+k/6)%1;q=BH[int(p*258)];(x,y),kk=C.P(*q);f=spr(f,BT[k%2],x,y+4,88*kk/BT[k%2].shape[1],ss(T,304.4,304.9)*(1-ss(T,308,308.6)),rot=.03*math.sin(T*3+k))
    g=1-ss(T,307.6,308.2);f=sticker(f,C,CITY[3],114.35,34.66,170,1,1) if T<307.6 else (sink(f,C,CITY[3],114.35,34.66,170,ss(T,307.6,308.3),1,T) if T<308.3 else f)
    u=ss(T,308.3,309.1)
    if u>0:
        for lo,la in((113.65,34.75),(115.1,36.6),(116.6,35.4),(116.9,33.9),(114.0,33.0),(112.45,34.65)):P=C.L(np.array([KX+(xy(lo,la)-KX)*k*u for k in np.linspace(0,1,14)]),1);o=f.copy();cv2.polylines(o,[np.int32(P*8)],False,(40,60,90),15,cv2.LINE_AA,3);cv2.polylines(o,[np.int32(P*8)],False,(150,206,240),8,cv2.LINE_AA,3);f=o
    if T>310.0:
        for k in range(18):
            q=[(113.65,34.75),(115.1,36.6),(116.6,35.4),(116.9,33.9),(114.0,33.0),(112.45,34.65)][k%6];p=clamp(1-((T-310.0)*.33+k*.03));c=xy(*q);w=KX+(c-KX)*p*.75;(x,y),kk=C.P(*w);f=spr(f,person(['man','woman','porter','scholar','farmer'][k%5],k,int(T*12+k)%12),x+(k%3-1)*9,y,46*kk/245,ss(T,310,310.3),flip=c[0]>KX[0],anc=(.5,.95))
    return f
def s_re(T):
    use('main');C=cam_(T,[(311.4,114.5,35.0,760,34,0),(315.5,114.5,35.0,620,30,8)]);f=C.bg();f=river(f,C);seq=((311.4,312.7,4),(312.7,313.9,3),(313.9,315.6,0));lv=0
    for k,(a,b,i) in enumerate(seq):
        if T>=b:lv=k+1
    for k in range(lv+1):f=region(f,C,KX+np.array([0,6])+np.array([(86*math.cos(a),44*math.sin(a)) for a in np.linspace(0,2*np.pi,40)]),(230,180,90),1,3+7*k,.75,side=(150,100,50))
    a,b,i=seq[min(lv,2)];c=KX+np.array([0,10]);(x,y),kk=C.P(c[0],c[1],ST.hz_(*c)+3+7*min(lv,2));s=CITY[i];u=ss(T,b-.55,b-.02) if lv<2 else 0;r=back(T,a+.05,.4);n=int(s.shape[0]*(1-u));f=spr(f,s[:max(n,4)],x,y+4,140*kk/s.shape[1]*max(r,.01),min(1,r*2)) if r>0 else f
    if u>0:
        q=np.random.RandomState(int(T*15));o=f.copy()
        for _ in range(40):cv2.circle(o,(int(x+q.randn()*140*kk*.28),int(y-abs(q.randn())*20)),int(5+q.rand()*13),(96,156,204),-1,cv2.LINE_AA)
        f=mix(f,o,.55)
    return big(f,'再盖一座城',W/2,180,140,T,314.5)
def s_axis(T):
    if T<317.5:return (ge('E11',lerp(200,330,(T-315.4)/2.1))*np.array([.80,.97,1.05])).clip(0,255).astype(np.uint8)
    cy=keys(T,[(317.5,-280),(317.9,-280),(319.3,3190),(322.2,3210)]);L=[.35]*7;L[0]=1-.6*ss(T,318,319);L[4]=ss(T,318.3,319.3);f=world(cy,.86,T,L,hud=1,axis=ss(T,319.6,321.2) if T>319.5 else 0)
    f=big(f,'今天 · 中山路',W/2,150,90,T,317.5,t1=318.3);return vig(big(f,'北宋御街',W/2,170,120,T,319.0,col=CREAM),.28)
def s_now(T):return ge2('E04',T-322.1,3.9,60,170)
def s_green(T):
    use('main');C=cam_(T,[(325.9,108.9,36.9,1900,44,0),(331,110.6,36.6,2100,46,4)]);f=C.bg();u=ss(T,326.1,327.9);c=tuple(int(a+(b-a)*u) for a,b in zip((255,150,50),(80,200,70)));f=region(f,C,LOE,c,1,14,.45+.1*u);f=river(f,C);f=silt(f,C,T,1,int(lerp(230,40,ss(T,327.9,330.0))),near(111.1,40.0),1390,.2)
    if u>.2:
        for k,(lo,la) in enumerate(((106.2,36.2),(107.9,37.2),(109.4,38.2),(109.2,36.0),(111.6,38.2),(112.2,36.6),(104.6,36.0),(110.9,39.4),(107.9,35.2))):f=sticker(f,C,PLO[k%2],lo,la,78,1,back(T,326.5+k*.12,.4),rot=.03*math.sin(T*2+k))
    a=ss(T,329.2,329.5)
    if a>0:f=ctext(f,'↓ %d%% 以上'%round(80*ss(T,329.2,330.2)),1380,210,150,a,col=GOLD,fnt=SANS,stroke=10,sc=INK);f=ctext(f,'流进黄河的泥沙',1380,330,50,a,col=CREAM,fnt=SANS,stroke=6,sc=INK)
    return f
PLO=[outline(PL[0],8),outline(PL[1],8)]
def s_flush(T):
    if T<334.3:return ge2('E12',T-330.9,3.4,0,301)
    f,sx,sy,RB,WL,LT=perched(T,1-.10*ss(T,335.0,336.4),1,1450,1040,keys(T,[(334.3,.72),(336.9,.78)]));a=ss(T,334.7,335.1);f=dash(f,sx(920),sx(1960),sy(1010),(250,250,250),a);f=dash(f,sx(920),sx(1960),sy(RB),(60,60,225),a)
    if T>335.5:
        for x in(1100,1450,1800):f=arrow(f,(sx(x),sy(1012)),(sx(x),sy(RB)+2),(225,60,60),6)
    return vig(big(f,'降低约 3 米',sx(1450),sy(1180),120,T,335.9),.22)
def s_down(T):
    use('main');C=cam_(T,[(336.8,114.5,35.25,620,32,6),(340.5,114.7,35.3,760,34,-4)]);f=C.bg();f=river(f,C);f,Tp=raised(f,C,FULLQ,48-16*ss(T,338.9,340.2),1);f=boatson(f,C,FULLQ,Tp,T,((.28,0,58,0),(.62,1,40,1)),1);f=sticker(f,C,CITY[1],114.35,34.45,135,1,1);return note(big(f,'↓',W/2,210,230,T,339.0),'示意：高差已夸大')
def s_out(T):return ge2('E14',T-340.4,2.7,60,273)
def s_top(T):
    use('main');C=cam_(T,[(343.05,115.4,35.5,1500,66,0),(345.6,115.3,35.6,1900,62,0),(348.2,114.9,35.9,2400,58,0),(349.6,114.9,35.7,1700,46,0),(350.75,114.5,35.5,950,40,0)]);f=C.bg();a=ss(T,346.6,347.1)*(1-ss(T,349.6,350.3))
    if a>0:f=region(f,C,LOE,(255,150,50),a,10,.4);f=region(f,C,FAN,(250,200,70),a,8,.45)
    b=ss(T,348.1,348.3)*(1-.6*ss(T,349.5,350));f=olds(f,C,T,348.2,.08,b,w=5,d=.5);f=river(f,C,ss(T,345.6,346.4));f=silt(f,C,T,a,170,near(111.1,40.0),1390,.3)
    return stack(f,C,T,349.35,.1,1,lab=False) if T>349.3 else f
def s_end(T):
    use('wide');C=cam_(T,[(350.75,114.8,35.4,1500,46,0),(356.3,110.5,35.8,4200,62,0)]);k=ss(T,350.7,353.4);f=dim(C.bg(),1-.62*k);u=ss(T,351.6,355.2);f=river(f,C,1,0,int(20+u*1379),7);f=big(f,'大地，是一条河写出来的',W/2,200,118,T,354.0);return f
SRC=['刘国纬 论文：黄河下游冲积扇三期范围　　袁广阔，《中国社会科学》2021：河道变徙','《第四纪研究》2018：黄河入淮与废黄河　　《科学报告》2020：1642 年黄河洪水考古证据','水利部、黄河水利委员会、新华社、人民日报：输沙量、悬河与调水调沙数据','新华网、中新网、开封党史方志网：城摞城、顺天门遗址考古报道','卫星影像：Esri World Imagery（Maxar 等）　　高程：Mapzen Terrain Tiles　　河流线：Natural Earth','三维影像：Google Earth / Airbus / Maxar / CNES / Landsat Copernicus','图片视频（维基共享，CC BY-SA）：Windmemories、漢氏、A Chinese ID　　故宫博物院藏《清明上河图》']
def s_src(T):
    f=dim(kb(OLDS.img('D01_sand'),0,(.5,.5,1.),(.5,.5,1.)),.30);f=ctext(f,'资料来源',W/2,190,76,col=GOLD)
    for i,s in enumerate(SRC):f=ctext(f,s,W/2,320+i*88,32,a=ss(T,356.4+i*.08,356.8+i*.08),col=(236,230,216),fnt=SANS)
    return f
TL=[(0,s_hook),(13.35,s_space),(16.1,s_steps),(22.75,s_loess),(25.5,s_gully),(35.15,s_hukou),(37.7,s_silt),(41.1,s_globe),(44.6,s_gorge),(51.05,s_thy),(62.6,s_spread),(67.7,s_slope),(73.8,s_avul),(84.35,s_swing),(95.4,s_fan),(121.1,s_cut),(133.45,s_six),(147.75,qm('R15_02.jpg',(.24,.50,.66),(.44,.50,.66))),(151.3,s_six),(161.5,s_foss),(167.1,s_far),(171.6,s_song),(189.65,s_photo),(192.2,s_line),(195.85,s_rev),(219.8,s_hang),(223.0,s_rain),(232.35,s_1855),(247.45,s_old),(261.1,s_1642),(273.7,s_1841),(281.5,s_gate),(293.65,s_why),(297.45,s_plain),(311.5,s_re),(315.45,s_axis),(322.15,s_now),(325.9,s_green),(330.9,s_flush),(336.85,s_down),(340.45,s_out),(343.05,s_top),(350.75,s_end),(356.3,s_src)]
END=361.
SUB=json.load(open('/home/claude/v2/subs.json'))
GEF={s_space,s_now,s_out}
def credit(f):return over(f,text('Google Earth · Airbus / Maxar / CNES / Landsat Copernicus',22,(235,235,230),SANS,stroke=2,sc=(20,20,20)),24,H-46,.85)
XF={22.75:.4,51.05:.35,62.6:.35,95.4:.0,121.1:.4,171.6:.4,219.8:.3,343.05:.45,350.75:.45,356.3:.4,25.5:.3,16.1:.35,44.6:.0}
def raw(T,k):
    a,fn=TL[k];b=TL[k+1][0] if k+1<len(TL) else END;f=fn(T-a,b-a,T) if fn.__code__.co_argcount==3 else fn(T)
    f=f if f.dtype==np.uint8 else np.clip(f,0,255).astype(np.uint8)
    return credit(f) if fn in GEF or (fn is s_axis and T<317.5) or (fn is s_flush and T<334.3) else f
def frame(i):
    T=i/30.;k=max(j for j,(a,_) in enumerate(TL) if a<=T+1e-6);f=raw(T,k);d=XF.get(TL[k][0],0)
    if k and d and T-TL[k][0]<d:f=mix(raw(T,k-1),f,ss(T,TL[k][0],TL[k][0]+d))
    if f.shape[:2]!=(H,W):raise ValueError
    for s,e,z,en,_ in SUB:
        if s<=T<e:
            q=ss(T,s,s+.1);A=text(z,54,(255,255,255),SANS,stroke=5,sc=(16,12,8));B=text(en,30,(240,236,224),SANS,stroke=3,sc=(16,12,8));over(f,A,W/2-A.shape[1]/2,926,q);over(f,B,W/2-B.shape[1]/2,1002,q);break
    return f
