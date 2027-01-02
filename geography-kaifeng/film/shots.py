from lib import *
from world import world,C as CIT
from relief import wall as rwall
def recol(f,warm=True):
    h=cv2.cvtColor(f,cv2.COLOR_BGR2HSV);m=((h[...,0]>76)&(h[...,0]<99)&(h[...,1]>40)&(h[...,2]>95)).astype(np.float32);m=cv2.GaussianBlur(m,(0,0),1.6)[...,None]
    v=h[...,2:3].astype(np.float32)/255;s=np.clip(h[...,1:2].astype(np.float32)/150,0,1.0);c=np.array([112,156,184],np.float32)*(.42+.80*v);c=c*(.55+.45*s)+np.array([200,225,240],np.float32)*(1-(.55+.45*s))*v
    o=f*(1-m)+np.clip(c,0,255)*m
    if warm:o=o*np.array([.86,.95,1.0],np.float32)
    return np.clip(o,0,255).astype(np.uint8)
def bl(k,i):return recol(seqf(k,i,S))
def push(f,z,cx=.5,cy=.5):
    if abs(z-1)<.002:return f
    M=np.float32([[z,0,W*cx*(1-z)],[0,z,H*cy*(1-z)]]);return cv2.warpAffine(f,M,(W,H),flags=cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE)
def pop(t,t0,d=.28):
    x=clamp((t-t0)/d);return x,1+.35*(1-x)**2 if x<1 else 1.
def big(f,s,cx,cy,size,t,t0,col=GOLD,t1=1e9,**k):
    if t<t0 or t>t1+.25:return f
    a,z=pop(t,t0);a*=1-clamp((t-t1)/.25);return ctext(f,s,cx,cy,size,a=a,scale=z,col=col,stroke=k.pop('stroke',7),sc=INK,shadow=12,**k)
def chip(f,s,t,a=1.):
    a*=ss(t,0,.35);T=text(s,44,CREAM,SERIF);w=T.shape[1]+36;x=W-w-60;y=54;r=f[y:y+76,x:x+w];r[:]=(r*(1-.78*a)+np.array([40,48,150])*.78*a).astype(np.uint8);cv2.rectangle(f,(x,y),(x+w,y+76),(150,200,240),2,cv2.LINE_AA) if a>.6 else None;return over(f,T,x+18,y+38-T.shape[0]/2,a)
from lib import _ls
def ge2(k,t,d,i0,i1):return ge(k,lerp(i0,min(i1,len(_ls(k,G))-1),clamp(t/d)))
def img(n,ext='.png'):return I+n+ext
# ------------ hook
def h1(t,d,T):
    f=bl('D1',20+t*62);f=push(f,1.12,.5,.45);f=vig(f,.45)
    f=big(f,'开封地下',W/2,330,170,t,.15);f=big(f,'为什么叠着六座古城？',W/2,540,118,t,.75,col=CREAM);return f
def h2(t,d,T):return vig(push(bl('D3',95+t*95),1.18+.05*t,.5,.5),.4)
def h3(t,d,T):
    f=kb(img('C04_mudplain'),t/d,(.5,.5,1.05),(.5,.5,1.12));u=ss(t,0,d*.75);s=pyr(img('A05_qing'))[0][232:766];y=700
    q=cv2.resize(s,(W+40,int(534*(W+40)/1672)));hh=q.shape[0];v=int(hh*u)
    if v>4:over(f,q[:v],-20,y-v+10)
    sd=pyr(img('C04_mudplain'));g=kb(img('C04_mudplain'),t/d,(.5,.5,1.05),(.5,.5,1.12));f[y+8:]=g[y+8:]
    crowd(f,t+3,46,y+90,h=120,seed=9,dirn=1,dy=150,speed=1.6,roles=('man','woman','porter','farmer','porter'));return vig(f)
def h4(t,d,T):
    f=world(5200-330,.86+.03*t,T,[0,0,0,0,0,0,1],dash=ss(t,0,.5),hud=0);f=vig(f,.5);return f
# ------------ 1984
def a1(t,d,T):return ge2('E01',t,d,0,330)
def a2(t,d,T):
    f=ge2('E08',t,d,150,361);return chip(f,'1984年 · 开封中山路',t)
def ph(n,a,b,rot=0,sat=1.05,gam=.88,v=.35):
    p=R+n
    def g(t,d,T):return vig(grade(kb(p,t/d,a,b),sat,gam),v)
    return g
def nightscene(t,T,pan=0,boats=True,near=True,ppl=True):
    f=kb(img('B01_far'),t/14,(.5,.42,1.08),(.5,.40,1.14))
    m=pyr(img('B02_mid'));z=1.18+.012*t;g=cam(m,836-6*t,560,z*W/1672,bv=(0,0,0,0));over(f,g,0,0)
    rs=random.Random(4)
    for i in range(26):
        x=rs.random()*W;y=560+rs.random()*380;fl=.5+.5*math.sin(T*3+i*1.7);cv2.circle(f,(int(x),int(y)),1,(150,215,255),-1) if fl>.5 else None
    if boats:
        B=P_('F04_boats')
        for k,(bi,x0,v,y,sc) in enumerate([(1,760,26,760,.30),(2,1180,-20,850,.40),(0,620,34,1010,.42)]):
            x=x0+v*t;spr(f,B[bi],x,y+4*math.sin(T*1.6+k),sc,flip=v<0,rot=.012*math.sin(T*1.3+k))
    if ppl:
        crowd(f,t+5,26,852,x0=-60,x1=520,h=92,seed=31,dy=60,tint=.92);crowd(f,t+5,26,852,x0=1420,x1=W+60,h=92,seed=32,dy=60,tint=.92)
    if near:
        n=pyr(img('B03_near'));zz=(1.06+.03*t)*W/1672;over(f,cam(n,836,470,zz,bv=(0,0,0,0)),0,0)
    hot=np.clip((f[...,2].astype(np.float32)-f[...,0]-70)/90,0,1)[...,None];hot=cv2.GaussianBlur(hot,(0,0),3)[...,None];k=.62+.42*hot;f=np.clip(f*k*np.array([1.12,.98,.95],np.float32),0,255).astype(np.uint8)
    r=cv2.GaussianBlur(cv2.resize(f,(480,270)),(0,0),8);f=cv2.addWeighted(f,1.0,cv2.resize(r,(W,H)),.30,0);return f
def a5(t,d,T):return vig(nightscene(t,T),.4)
def a6(t,d,T):
    return vig(grade(kb(R+'R01_04.jpg',t/d,(.55,.30,1.25),(.55,.78,1.35)),1.05,.8),.35)
# ------------ cross-section
LITK=lambda t,ks:[clamp(min((t-a)/.6,(b-t)/.7)) for a,b in ks]
def b1(t,d,T):
    K=[(36.9,-300),(39.3,-300),(40.6,700),(42.9,720),(44.0,1480),(45.1,1500),(46.2,2270),(47.6,2290),(48.7,3190),(51.0,3210)]
    cy=keys(T,K);L=LITK(T,[(30,40.9),(40.1,44.2),(43.4,46.6),(45.4,49),(47.7,60),(99,100),(99,100)])
    f=world(cy,.86,T,L,hud=ss(T,38.2,39.4))
    if T<39:
        u=ss(T,37.3,38.3);o=f.copy();y=int(-20+u*(H+60));cv2.line(o,(W//2,-10),(W//2,y),(255,255,255),6,cv2.LINE_AA);gl=cv2.GaussianBlur(cv2.subtract(o,f),(0,0),12);f=cv2.addWeighted(o,1,gl,2,0) if T<38.5 else f
        if T>=38.5:f=cv2.addWeighted(f,1,np.full_like(f,255),max(0,.5-(T-38.5)*2),0)
    return vig(f)
def qm(n,a,b):
    def g(t,d,T):
        L=pyr(R+n);h,w=L[0].shape[:2];z=lerp(a[2],b[2],t/d);x=lerp(a[0],b[0],t/d)*w;y=lerp(a[1],b[1],t/d)*h;f=cam(L,x,y,z)[...,:3].copy();return vig(grade(f,1.15,.86),.3)
    return g
def c1(t,d,T):  # canal boats daytime strip
    f=np.empty((H,W,3),np.uint8);g=np.linspace(0,1,H)[:,None];f[:]=(np.array([205,224,236])*(g)+np.array([222,206,176])*(1-g))[:,None].astype(np.uint8)
    s=pyr(img('A03_song'));z=1.35;cx=600+42*t
    for k in(-1,0,1):
        x=(836+1672*k-cx)*z+W/2
        if -1200<x<W+1200:over(f,cam(s,cx-1672*k,560,z,bv=(0,0,0,0)),0,-80)
    y=H/2-80+(690-560)*z
    crowd(f,T,40,y-52,h=96,seed=55,dy=26)
    water(f,y+36,T,col=(98,150,150),a=.93,amp=4,flow=40)
    B=P_('F04_boats')
    for k,(bi,x0,v,yy,sc) in enumerate([(2,-300,70,y+130,.62),(0,-1100,120,y+235,.62),(1,300,55,y+110,.42),(0,900,88,y+250,.5)]):
        x=x0+v*t+(200 if k==3 else 0);spr(f,B[bi],x,yy+5*math.sin(T*1.7+k*2),sc,rot=.01*math.sin(T*1.4+k))
    q=f[int(y+40):];water(f,y+262,T+3,col=(90,140,142),a=.8,amp=5,flow=70)
    BB=P_('F02_birds_sheep')
    for i in range(6):
        ph=int(T*6+i)%2;spr(f,BB[3+ph],W-((t*150+i*140)%(W+700)),150+40*math.sin(i*2)+i*18,.22,flip=True)
    return vig(f)
def c2(t,d,T):
    K=[(66.9,3180),(70.6,3190),(72.6,560),(73.4,560)];z=keys(T,[(66.9,.86),(70.6,.9),(72.0,.23)])
    if T<70.9:f=world(3190,.86+.02*t,T,[0,0,0,0,1,0,0])
    else:
        u=ss(T,70.9,72.0);z=lerp(.94,.265,u);cy=lerp(3190,1700,u);f=world(cy,z,T,[1,.5*u,.5*u,.5*u,1,.2*u,.1*u],hud=0)
        y0=(0-cy)*z+H/2;y1=(3480-cy)*z+H/2;a=ss(T,71.7,72.2);x=1480
        o=f.copy();cv2.line(o,(x,int(y0)),(x,int(lerp(y0,y1,ss(T,71.7,72.6)))),(96,206,255),6,cv2.LINE_AA)
        for y in(y0,y1):cv2.line(o,(x-24,int(y)),(x+24,int(y)),(96,206,255),6,cv2.LINE_AA)
        f=mix(f,o,a);f=big(f,'三层楼',1660,(y0+y1)/2,92,T,72.0)
    return vig(f)
def c3(t,d,T):
    cy=keys(T,[(73.2,3180),(74.4,4010),(76.9,4020),(78.3,4870),(84,4880),(94.6,4900)]);L=LITK(T,[(0,1),(0,1),(0,1),(0,1),(60,74.4),(73.6,78.0),(77.2,200)])
    f=world(cy,.86,T,L,dash=ss(T,78.8,80.2));f=big(f,'？',W/2+30,560,260,T,84.2,t1=86.2);return vig(f,.45)
def c4(t,d,T):  # five found
    f=world(2900,.155,T,[.9*ss(T,86.2,86.4)]+[1. if T>86.3+.32*k else .1 for k in range(5)]+[.12],hud=0,ppl=0)
    for k in range(1,6):
        t0=86.3+.32*(k-1)
        if T>t0:
            y=(CIT[k][1]-250-2900)*.155+H/2;a,z=pop(T,t0,.2);ctext(f,CIT[k][3],430,y,54,a=a,scale=z,col=CREAM,stroke=6,sc=INK);ctext(f,'✓' if 0 else '已找到',1520,y,54,a=a,scale=z,col=GOLD,stroke=6,sc=INK)
    if T>88.6:
        y=(5200-250-2900)*.155+H/2;a,z=pop(T,88.6,.2);ctext(f,'大梁',430,y,54,a=a,scale=z,col=CREAM,stroke=6,sc=INK);ctext(f,'至今未见',1520,y,54,a=a,scale=z,col=(255,120,90),stroke=6,sc=INK)
    return vig(f,.3)
def c5(t,d,T):
    f=world(4900,.86+.02*t,T,[0,0,0,0,0,0,1],dash=1)
    # drill cores
    for i,x in enumerate((620,1010,1390)):
        u=ss(T,91.2+i*.35,92.4+i*.35);y=int(-20+u*(760+20*i))
        if u>0:cv2.rectangle(f,(x-9,-5),(x+9,y),(96,108,120),-1,cv2.LINE_AA);cv2.rectangle(f,(x-9,-5),(x-3,y),(170,184,196),-1);cv2.fillPoly(f,[np.array([[x-13,y],[x+13,y],[x,y+30]])],(70,80,92),cv2.LINE_AA)
    return vig(f,.45)
def d1(t,d,T):
    f=kb(img('C01_daliang'),t/d,(.5,.5,1.03),(.5,.46,1.16));f=grade(f,.95,.95)
    u=ss(T,101.8,105.4)
    if T>101.5:
        y=lerp(1090,655,u);water(f,y,T,a=.93*ss(T,101.5,102.4),amp=6)
    if T<103.6:
        a=1-ss(T,102.8,103.5);g=f.copy();crowd(g,t+4,60,900,h=105,seed=71,dirn=1,dy=130,roles=('soldier',),speed=.8);crowd(g,t+2,40,800,h=80,seed=72,dirn=1,dy=60,roles=('soldier',),speed=.8);f=mix(f,g,a)
    if T>105.2:f=dim(f,1-.45*ss(T,105.2,106.5))
    f=chip(f,'公元前225年 · 大梁',t);
    if T>103.6:f=big(f,'三个月',W/2,300,150,T,103.9,t1=105.6)
    return vig(f,.45)
def d2(t,d,T):
    f=kb(img('C01_daliang'),0,(.5,.46,1.16),(.5,.46,1.16));f=dim(grade(f,.7),.5);water(f,lerp(655,250,ss(t,0,d)),T,a=.97,amp=9,flow=90);return vig(f,.5)
def d3(t,d,T):
    f=bl('D1',lerp(150,300,ss(t,0,d)));return vig(push(f,1.1,.5,.5),.3)
def e1(t,d,T):
    f=ge2('E02',t,d,60,361);
    return big(f,'城北 10 公里',W/2,250,110,T,116.6)
def e2(t,d,T):return ge2('E03',t,d,8,88)
def e2h(t,d,T):
    return vig(grade(seqf('H',30+t*30,S),1.1,.95),.25)
def e3(t,d,T):
    f=bl('D2',lerp(0,235,clamp(t/d)));return vig(push(f,1.06,.45,.6),.3)
def e4(t,d,T):
    f=bl('D2',lerp(235,418,clamp(t/d)));f=push(f,1.06,.45,.6)
    f=big(f,'高出 7～8 米',1180,200,120,T,134.6);return vig(f,.3)
def e5(t,d,T):
    f=ge2('E04',t,d,0,130)
    return big(f,'头顶上的河',W/2,300,130,T,137.4)
def split(t,d,T):
    s=pyr(img('A05_qing'));f=np.full((H,W,3),(206,222,232),np.uint8);g=np.linspace(1.,.86,H)[:,None,None];f=(f*g).astype(np.uint8)
    z=.66;L=cam(s,836,500,z,bv=(0,0,0,0));over(f,L[:,W//2-480:W//2+476],0,170);over(f,L[:,W//2-476:W//2+480],W//2+4,170)
    gy=int(H/2+(766-500)*z+170);f[gy:]=(104,142,170);
    sd=pyr(img('D01_sand'))[0][:H-gy,:];f[gy:]=np.concatenate([sd,sd[:,::-1]],1)[:,:W,:3] if sd.shape[1]*2>=W else f[gy:]
    crowd(f,T,8,gy+6,x0=0,x1=930,h=70,seed=5,dy=8);
    if T>=142.2:water(f,lerp(gy+20,gy-150,ss(T,142.4,145.4)),T,x0=0,x1=W//2-4,a=.86,amp=4,flow=20)
    if T<145:crowd(f,T,8,gy+6,x0=1000,x1=W,h=70,seed=6,dy=8)
    x=W//2+4;u=ss(T,145.2,146.0)
    if u>0:water(f,lerp(gy+30,gy-330,ss(T,145.7,147.6)),T,x0=x+190,x1=W,a=.92,amp=12,flow=260)
    ov=f.copy();cv2.fillPoly(ov,[np.array([[x,H],[x,250],[x+190,250],[x+300,H]])],(70,104,138),cv2.LINE_AA);f=ov
    for yy in range(284,H,34):cv2.line(f,(x,yy),(x+188+int(110*(yy-250)/(H-250)),yy),(52,80,110),2,cv2.LINE_AA)
    water(f,262,T,x0=x,x1=x+150,y1=330,a=1,amp=3)
    if u>0:
        P=[];n=26
        for i in range(n+1):
            q=i/n*u;P.append((x+140+q*340,266+(gy-262)*q*q))
        up=np.array(P);lo=up+[[-60,44]];cv2.fillPoly(f,[np.int32(np.vstack([up,lo[::-1]]))],(84,146,190),cv2.LINE_AA)
        for k in range(5):
            a=up*(1-k/5)+lo*k/5;ph=(T*9+k*.7)%2
            for j in range(int(ph),len(a)-1,3):cv2.line(f,tuple(np.int32(a[j])),tuple(np.int32(a[j+1])),(190,222,240),2,cv2.LINE_AA)
    cv2.rectangle(f,(W//2-4,0),(W//2+4,H),(250,250,250),-1)
    f=big(f,'别处的水',480,130,84,T,140.9,col=CREAM);f=big(f,'开封的水',1440,130,84,T,140.9,col=GOLD);return vig(f,.25)
def sand(t,d,T):
    s=pyr(img('A05_qing'));f=np.full((H,W,3),(196,216,228),np.uint8);z=1.2;over(f,cam(s,836,560,z,bv=(0,0,0,0)),0,60);gy=int(H/2+(766-560)*z+60)
    lv=lerp(0,360,ss(T,149.6,153.4));top=gy-lv
    if T<149.6:water(f,lerp(gy-420,gy+30,ss(T,147.5,149.4)),T,a=.9)
    tx=pyr(img('D01_sand'))[0][...,:3];tx=cv2.resize(tx,(W,1080));xs=np.arange(W);tp=top+10*np.sin(xs*.006)+5*np.sin(xs*.019);yy=np.arange(H)[:,None];m=np.clip(yy-tp[None],0,1)[...,None];f=(f*(1-m)+np.roll(tx,int(top)%1080,0)*m).astype(np.uint8)
    if T>151.2:
        x=1500;a=ss(T,151.2,151.6);o=f.copy();cv2.line(o,(x,gy),(x,int(top)),(96,206,255),7,cv2.LINE_AA)
        for y in(gy,int(top)):cv2.line(o,(x-26,y),(x+26,y),(96,206,255),7,cv2.LINE_AA)
        f=mix(f,o,a);spr(f,person('man',1,0),x-90,gy,.98*1.0*(360/3*1.7)/245*1.05,a=a);f=big(f,'几米厚',x+170,(gy+top)/2,100,T,152.4)
    return vig(f,.3)
LL=lambda la,lo:(960+(lo-114.55)*91*4.9,540-(la-35.18)*111*5.25)
def rivmap(t,d,T):
    base=grade(cv2.imread(G+'E05/f-000020.jpg'),.75,.9);z=lerp(1.0,1.06,t/d);f=dim(base,.72)
    old=smooth([LL(*p) for p in[(34.86,112.9),(34.93,113.4),(35.12,113.95),(35.45,114.4),(35.72,115.0),(36.0,115.25),(36.4,115.3)]])
    br=[p for p in[(34.86,112.9),(34.93,113.4),(35.12,113.95),(35.45,114.4)]]
    new=smooth([LL(*p) for p in br+[(35.32,114.9),(35.30,115.5),(35.35,116.1),(35.25,116.8)]])
    n2=smooth([LL(*p) for p in[(34.86,112.9),(34.93,113.4),(35.0,113.9),(34.99,114.4),(34.85,115.0),(34.6,115.7),(34.4,116.5)]])
    now=smooth([LL(*p) for p in[(34.86,112.9),(34.91,113.5),(34.89,114.0),(34.90,114.35),(34.80,114.75),(34.62,115.3),(34.42,116.4)]])
    if T<160.6:f=glow(f,cut(old,ss(T,156.0,157.8)),(120,200,235),10)
    else:f=poly(f,old,(120,200,235),6,.35)
    kx,ky=LL(34.80,114.35);hx,hy=LL(35.45,114.4)
    if T>161.0:
        a,zz=pop(T,161.0);cv2.circle(f,(int(hx),int(hy)),int(16+10*abs(math.sin(T*5))),(48,70,230),4,cv2.LINE_AA)
        f=glow(f,cut(new,ss(T,162.0,163.7)*1.0),(236,170,84),11,1. if T<164.2 else .4)
        f=ctext(f,'1128年 掘堤',hx+190,hy-40,58,a=a,scale=zz,col=(255,140,110),stroke=6,sc=INK)
    if T>164.2:f=glow(f,cut(n2,ss(T,164.2,165.1)),(236,170,84),11,1. if T<165.3 else .4)
    if T>165.3:f=glow(f,cut(now,ss(T,165.3,166.1)),(255,196,96),13)
    cv2.circle(f,(int(kx),int(ky)),13,(60,80,235),-1,cv2.LINE_AA);cv2.circle(f,(int(kx),int(ky)),13,(255,255,255),3,cv2.LINE_AA);f=ctext(f,'开封',kx,ky+52,60,col=CREAM,stroke=6,sc=INK)
    if 156.4<T<160.8:f=ctext(f,'北宋黄河：往北流',LL(35.95,114.55)[0]-40,LL(35.95,114.6)[1],64,a=ss(T,156.4,156.9)*(1-ss(T,160.4,160.8)),col=(170,226,250),stroke=6,sc=INK)
    f=push(f,z,kx/W,ky/H);f=over(f,text('河道为示意',28,(230,230,220),SANS,stroke=3,sc=INK),60,60,.8);return vig(f,.3)
E6R=smooth([((x-900)*2.133,y*2.133) for x,y in[(900,190),(940,203),(985,210),(1020,197),(1060,215),(1100,200),(1140,213),(1180,205),(1225,195),(1275,215),(1320,197),(1370,215),(1425,203),(1480,225),(1520,228),(1540,205),(1520,175),(1500,165),(1560,150),(1580,125),(1545,100),(1600,80),(1580,50),(1550,30),(1600,18)]],8)
def breaks(t,d,T):
    f=dim(grade(cv2.imread(G+'E06/f-000020.jpg'),.85,.88),.8);r=np.random.RandomState(8);n=338;u=clamp((T-168.2)/3.2);k=int(n*(u**.8));o=f.copy()
    for i in range(k):
        p=E6R[r.randint(len(E6R))];x=p[0]+r.randn()*26;y=p[1]+abs(r.randn())*36*(1 if r.rand()<.7 else -1);age=(u-(i/n)**1.25)*3.2;rad=5+18*max(0,1-age*3);cv2.circle(o,(int(x),int(y)),int(rad),(52,72,236),-1,cv2.LINE_AA)
    f=mix(f,o,.82)
    if T<171.75:
        if T>168.2:f=ctext(f,str(max(1,k)),W/2,700,230,col=GOLD,stroke=9,sc=INK,shadow=14);f=ctext(f,'次决口',W/2+330,745,80,col=CREAM,stroke=7,sc=INK)
    else:
        f=big(f,'338 次决口',430,700,90,T,171.75,col=CREAM);f=big(f,'15 次围城',960,700,110,T,172.9);f=big(f,'4 次灭顶',1500,700,130,T,174.4,col=(255,120,90))
    return vig(f,.3)
# ------------ 1642
def banner(f,T,x,y,h,col,s=None):
    cv2.line(f,(int(x),int(y)),(int(x),int(y-h)),(40,52,70),4,cv2.LINE_AA);xs=np.linspace(0,h*.55,14);up=[(x+a,y-h+4*math.sin(T*5+a*.09+x)) for a in xs];lo=[(x+a,y-h*.58+4*math.sin(T*5+a*.09+x+.5)) for a in xs[::-1]];P=np.int32(up+lo);cv2.fillPoly(f,[P],col[::-1],cv2.LINE_AA);cv2.polylines(f,[P],True,(30,40,60),2,cv2.LINE_AA)
def wallfront(z=1.25,sky=(150,168,180),cy=560,cx=836):
    f=np.empty((H,W,3),np.uint8);g=np.linspace(0,1,H)[:,None];f[:]=(np.array(sky)*(1-g*.0)+np.array([40,36,26])*g)[:,None].clip(0,255).astype(np.uint8);gy=int(H/2+(796-cy)*z)
    m=pyr(img('C04_mudplain'))[0][420:,:,:3];q=cv2.resize(m,(W,H-gy+10));f[gy-6:]=q[:H-gy+6];w=pyr(img('C02_wall_front'))
    for k in(0,-1,1):over(f,cam(w,cx-1668*k,cy,z,bv=(0,0,0,0)),0,0)
    return f,gy
def f1(t,d,T):
    f,gy=wallfront(1.2+.01*t,sky=(128,150,166));f=grade(f,.9,1.0)
    crowd(f,T*.3,70,gy+60,h=100,seed=81,dy=90,roles=('soldier',),speed=.35);
    for i in range(9):banner(f,T,120+i*215,gy+90+(i%3)*22,250,(150,44,34) if i%2 else (186,140,60))
    crowd(f,T*.3,80,gy+180,h=130,seed=82,dy=110,roles=('soldier','farmer','soldier'),speed=.35)
    f=dim(f,.86);return vig(chip(f,'1642年 · 开封',t),.5)
def f1b(t,d,T):
    f=kb(img('C03_city_inside'),t/d,(.5,.55,1.2),(.5,.5,1.5));f=dim(grade(f,.45,1.1),.75);return vig(chip(f,'1642年 · 开封',9),.55)
def f2(t,d,T):
    f=qm('R17_01.jpg',(.62,.5,.62),(.40,.5,.62))(t,d,T);
    if T>186.0:
        x,y=W*.5,H*.47;a,z=pop(T,186.0);cv2.circle(f,(int(x),int(y)),int(120*z),(48,60,220),8,cv2.LINE_AA)
    f=big(f,'掘堤',W/2,250,130,T,185.6,col=(255,110,84),t1=187.0)
    if T>187.4:f=big(f,'谁先动的手？',W/2,250,110,T,187.5,col=CREAM)
    return vig(f,.35)
def f3(t,d,T):
    f,gy=wallfront(1.2+.03*t,sky=(96,104,112),cy=600);f=dim(grade(f,.7,1.05),.72)
    u=ss(T,193.6,196.6);water(f,lerp(gy+170,gy-330,u),T,a=.95,amp=lerp(5,17,u),flow=lerp(60,320,u));f=rain(f,T,520,.42);return vig(f,.55)
def f4(t,d,T):
    f=bl('D3',lerp(20,250,clamp(t/d)));f=push(f,1.12,.5,.5);f=rain(f,T,200,.15);return vig(f,.4)
def f5(t,d,T):
    f=kb(img('C04_mudplain'),t/d,(.5,.45,1.05),(.5,.5,1.18));f=dim(grade(f,.55,1.05),.62);f=ctext(f,'近 30 万人',W/2,430,150,a=ss(T,204.4,205.3),col=CREAM,stroke=6,sc=INK,shadow=12);return vig(f,.55)
def f6(t,d,T):
    f=ph('R06_01.jpg',(.5,.55,1.1),(.52,.5,1.28))(t,d,T);T0=209.2;u=ss(T,T0,211.4)
    if T>T0:
        tx=cv2.resize(pyr(img('D01_sand'))[0][...,:3],(W,H));y=int(lerp(H+20,560,u));m=np.clip((np.arange(H)[:,None]-(y+8*np.sin(np.arange(W)*.008)[None]))/3,0,1)[...,None]*.93;f=(f*(1-m)+tx*m*.8).astype(np.uint8);x=1560;cv2.line(f,(x,H),(x,y),(96,206,255),7,cv2.LINE_AA);cv2.line(f,(x-26,y),(x+26,y),(96,206,255),7,cv2.LINE_AA);f=big(f,'3 米淤泥',1240,760,110,T,210.0)
    f=over(f,text('永宁王府遗址出土建筑饰件',32,(235,232,222),SANS,stroke=3,sc=INK),60,60,.9);return f
def f7(t,d,T):
    f=grade(kb(R+'R01_01.jpg',t/d,(.5,.45,1.05),(.5,.42,1.2)),1.05,.82);y=lerp(H+30,330,ss(t,.6,d));tx=cv2.resize(pyr(img('D01_sand'))[0][...,:3],(W,H));m=np.clip((np.arange(H)[:,None]-(y+12*np.sin(np.arange(W)*.007)[None]))/4,0,1)[...,None]*.95;f=(f*(1-m)+np.roll(tx,int(y),0)*m*.85).astype(np.uint8);return vig(f,.45)
def relief(n,a,b,dark=0.):
    p=R+n
    def g(t,d,T):
        f=grade(kb(p,t/d,a,b),1.05,.72);y,x=np.mgrid[0:H:4,0:W:4].astype(np.float32);cx=lerp(-300,W+300,clamp(t/d));l=np.exp(-((x-cx)/520)**2-((y-H*.45)/620)**2);l=cv2.resize(l,(W,H))[...,None];f=np.clip(f*(.30+dark+1.05*l)*np.array([.86,.97,1.06]),0,255).astype(np.uint8);return vig(f,.3)
    return g
def tag(f):return over(f,text('石壁浮雕还原示意',28,(230,230,220),SANS,stroke=3,sc=INK),60,60,.8)
def r1(t,d,T):return tag(vig(rwall(620+90*t,700,1.18,lerp(200,1700,t/d),220),.4))
def r2(t,d,T):return tag(vig(rwall(1900+70*t,390,1.45,lerp(1800,300,t/d),620),.4))
def f9(t,d,T):  # dark run
    f=rwall(900+430*t,690,.86,lerp(400,1500,t/d),300,1-.55*ss(t,d*.45,d),.12);return tag(vig(big(f,'近 400 年',W/2,300,130,T,223.0),.55))
def f10(t,d,T):
    f=grade(kb(R+'R02_02.jpg',t/d,(.5,.42,1.15),(.62,.33,2.0)),1.08,.74);u=ss(t,0,1.4);f=dim(f,.2+.85*u);return vig(chip(f,'2021年 · 州桥遗址',t),.3)
NUM=['上十七','士十八','由十八','山十六','坐十二','坐二十']
def f11(t,d,T):
    b=rwall(1500,650,.9,960,300,.8);b=cv2.GaussianBlur(b,(0,0),6);f=dim(b,.42);tex=rwall(2050,520,1.25,900,-500,.75,.30);bw,bh=430,210
    for i,s in enumerate(NUM):
        r,c=divmod(i,3);x1=300+c*(bw+14)+(0 if r==0 else 60);y1=250+r*(bh+14);t0=230.3+i*.34;u=ss(T,t0,t0+.7)
        if T<t0:continue
        x=lerp(x1+(random.Random(i).random()-.5)*900,x1,u);y=lerp(y1-420-60*i,y1,u);q=tex[180+r*(bh+14):180+r*(bh+14)+bh,250+c*(bw+14):250+c*(bw+14)+bw].copy();q=np.dstack([q,np.full((bh,bw),255,np.uint8)]);cv2.rectangle(q,(1,1),(bw-2,bh-2),(30,40,50,255),4);T_=text(s,58,(250,236,200),SERIF,stroke=4,sc=(40,30,22),sp=6);w=q[...,:3];over(w,T_,bw-T_.shape[1]-16,bh-T_.shape[0]-6,.95);q[...,:3]=w;spr(f,q,x+bw/2,y+bh/2,1.,rot=(1-u)*.5*(-1)**i,anc=(.5,.5))
    if T>234.8:f=big(f,'上士由山水，中人坐竹林',W/2,820,72,T,235.0,col=GOLD,t1=237.8)
    f=over(f,text('编号排列为示意',28,(230,230,220),SANS,stroke=3,sc=INK),60,60,.8);return vig(f,.3)
def g1(t,d,T):
    f=kb(img('C04_mudplain'),t/d,(.5,.42,1.02),(.5,.42,1.1));f=grade(f,.6,1.0);f=dim(f,.8);r=np.random.RandomState(2);BB=P_('F02_birds_sheep')
    for i in range(3):spr(f,BB[3+int(T*4+i)%2],300+i*170+t*110,260+i*36,.2)
    return vig(f,.5)
def g2(t,d,T):
    u=ss(T,244.8,248.2);f=kb(img('C04_mudplain'),t/d,(.5,.5,1.04),(.5,.5,1.12));y=720;s=pyr(img('A05_qing'))[0][232:766];q=cv2.resize(s,(W+60,int(534*(W+60)/1672)));hh=q.shape[0];v=int(hh*u);g=f.copy()
    if v>6:over(f,q[:v],-30,y-v)
    f[y:]=g[y:];crowd(f,T,int(60),y+70,h=118,seed=91,dirn=1,dy=230,speed=1.2,roles=('man','woman','porter','farmer','porter'));A=P_('F01_animals');x=-400+t*150;spr(f,A[0],x,y+255+3*math.sin(T*8),.42);spr(f,A[2],x-420,y+225+3*math.sin(T*9),.34)
    return vig(chip(f,'1662年 · 重建',t),.35)
def rig(name):
    q=P_(name)[0];return q
def seller(f,name,x,y,sc,T,oven=True,basket=True):
    P=P_(name);q=P[0];h,w=q.shape[:2];q2=q.copy()
    # split arms by columns
    cxm=int(w*.505);sy=int(h*.235);lx,rx=int(w*.335),int(w*.655)
    arms=[]
    for side in(0,1):
        m=np.zeros((h,w),np.uint8)
        if side==0:m[int(h*.13):int(h*.40),:lx]=1
        else:m[int(h*.13):int(h*.40),rx:]=1
        a=q.copy();a[...,3]=a[...,3]*m;q2[...,3]=q2[...,3]*(1-m);arms.append(a)
    k=math.sin(T*3.2);spr(f,arms[0],x+(lx+18-w*.5)*sc,y+(sy-h)*sc,sc,rot=-.95-.10*k,anc=((lx+18)/w,sy/h))
    spr(f,q2,x,y,sc);
    if oven:spr(f,P[1],x+330*sc,y+20*sc,sc*1.08)
    spr(f,arms[1],x+(rx-18-w*.5)*sc,y+(sy-h)*sc,sc,rot=.62+.16*k,anc=((rx-18)/w,sy/h))
    if basket:spr(f,P[2],x+760*sc,y+10*sc,sc*.72)
    # steam
    if oven:
        for i in range(5):
            u=(T*.45+i*.2)%1;o=f.copy();cv2.circle(o,(int(x+330*sc+math.sin(T*2+i)*14),int(y-560*sc-u*150)),int(12+u*34),(240,244,248),-1,cv2.LINE_AA);f[:]=mix(f,o,.20*(1-u))
def sellbg(strip,t,z=1.7,gy=880,dimk=1.):
    f=np.full((H,W,3),(196,216,228),np.uint8);s=pyr(img(strip));A={'A03_song':766,'A04_ming':760,'A05_qing':766,'A06_modern':795}[strip];over(f,cam(s,836+8*t,A-(gy-H/2)/z,z,bv=(0,0,0,0)),0,0);f=cv2.GaussianBlur(f,(0,0),2.2);m=cv2.resize(pyr(img('C04_mudplain'))[0][430:,:,:3],(W,H-gy+20));f[gy-14:]=m[:H-gy+14];return f
def g3(t,d,T):
    f=sellbg('A04_ming',t);crowd(f,T,14,850,h=130,seed=14,dy=20,tint=.85);seller(f,'E02_seller_ming',760,1000,.78,T)
    if T>250.4:
        water(f,lerp(1090,620,ss(T,250.4,251.9)),T,a=.93,amp=12,flow=240)
    return vig(chip(f,'明',9),.35)
def g4(t,d,T):
    f=kb(img('C04_mudplain'),t/3,(.5,.5,1.1),(.5,.5,1.14));f=dim(grade(f,.75),.9);water(f,lerp(560,1100,ss(T,251.9,253.2)),T,a=.9)
    if T>252.6:crowd(f,T,26,760,h=130,seed=33,dirn=1,dy=180,roles=('porter','man','woman','farmer'),speed=1.3)
    return vig(f,.4)
def g5(t,d,T):
    up=ss(T,257.4,259.2)*0;f=sellbg('A05_qing',t);crowd(f,T,14,850,h=130,seed=15,dy=20,tint=.85);seller(f,'E03_seller_qing',760,1000,.78,T);return vig(chip(f,'清',9),.35)
def g6(t,d,T):
    f=world(1480,.62,T,[0,1,1,0,0,0,0],hud=0);z=.62;y1=(980-1480)*z+H/2;y2=(1760-1480)*z+H/2;x=1530;o=f.copy();v=lerp(y2,y1,ss(T,257.9,258.9));cv2.arrowedLine(o,(x,int(y2)),(x,int(v)-1),(96,206,255),9,cv2.LINE_AA,tipLength=.08);f=mix(f,o,ss(T,257.8,258.1));spr(f,P_('E02_seller_ming')[0],1000,y2-46*z,.17);spr(f,P_('E03_seller_qing')[0],1000,y1-42*z,.17);f=big(f,'高了好几米',x+10,(y1+y2)/2-120,84,T,258.4);return vig(f,.35)
WALL=[((x)*2.133,(y-507)*2.133) for x,y in[(352,582),(405,577),(460,574),(540,577),(625,585),(618,660),(605,740),(607,775),(580,850),(560,945),(480,925),(400,905),(262,882),(268,820),(290,780),(320,700),(335,640)]]
def g7(t,d,T):
    f=grade(cv2.imread(G+'E13/f-000015.jpg'),1.,.8);m=np.zeros((H,W),np.uint8);cv2.fillPoly(m,[np.int32(WALL)],255,cv2.LINE_AA);yy=np.arange(H)[:,None];xs=np.arange(W)[None];fr=lerp(-120,1300,ss(T,260.3,262.9));w=np.clip((fr+26*np.sin(xs*.01+T)-yy)/30,0,1)*(1-m/255.)*.86
    from lib import _tex;b=np.zeros((H,W,3),np.uint8);b[:]=(84,146,186);b=water(b,-60,T,a=1,flow=40)
    f=(f*(1-w[...,None])+b*w[...,None]).astype(np.uint8);a=ss(T,263.4,264.2);f=glow(f,WALL,GOLD,8,.35+.65*a,True)
    if T>261.6:f=big(f,'围城 8 个月',W/2,240,110,T,262.2,t1=263.5)
    if T>263.8:f=big(f,'守住了',1010,520,150,T,264.6)
    return vig(push(f,1+.012*t,.5,.5),.3) if T>260 else f
def g7c(t,d,T):return chip(g7(t,d,T),'1841年 · 清',t)
def g8(t,d,T):
    f=kb(img('C06_village_sand'),t/d,(.5,.55,1.05),(.5,.6,1.2));y0=lerp(H+20,690,ss(t,.2,d*.9));tx=cv2.resize(pyr(img('D01_sand'))[0][...,:3],(W,H));m=np.clip((np.arange(H)[:,None]-(y0+26*np.sin(np.arange(W)*.004+1)[None]))/50,0,1)[...,None]*.92;f=(f*(1-m)+tx*m).astype(np.uint8);return vig(f,.35)
def g9(t,d,T):return ph('R04_01.png',(.25,.865,2.3),(.26,.86,2.6),sat=1.,gam=.85)(t,d,T)
def g10(t,d,T):
    f=kb(img('C05_courtyard'),t/d,(.5,.5,1.05),(.56,.68,1.75));fl=1+.04*math.sin(T*9)+.03*math.sin(T*23);f=cv2.convertScaleAbs(f,alpha=.95*fl);return vig(f,.5)
def g11(t,d,T):return qm('R17_03.jpg',(.5,.62,.8),(.5,.40,.8))(t,d,T)
def g12(t,d,T):
    L=pyr(R+'R17_02.jpg');f=dim(grade(kb(L,t/d,(.45,.5,1.1),(.52,.5,1.2)),.9,.9),.62);p=pyr(R+'R16_01.jpg')[0];h=860;q=cv2.resize(p[...,:3],(int(p.shape[1]*h/p.shape[0]),h),interpolation=cv2.INTER_AREA);x=int(lerp(120,170,t/d));y=90;cv2.rectangle(f,(x-12,y-12),(x+q.shape[1]+12,y+h+12),(200,222,236),-1);f[y:y+h,x:x+q.shape[1]]=q;f=big(f,'林则徐',1370,430,190,T,280.4,col=CREAM);f=big(f,'流放途中，奉命堵口',1370,610,72,T,281.2,col=GOLD);return vig(f,.3)
def h_1(t,d,T):return ge2('E07',t,d,250,400)
def hub(t,d,T):
    f=dim(grade(cv2.imread(G+'E05/f-000020.jpg'),.8,.88),.74);k=np.array(LL(34.80,114.35));r=random.Random(3)
    S_=[(34.75,113.65),(34.65,112.4),(35.3,113.9),(36.1,114.35),(35.7,115.0),(35.25,115.45),(34.4,115.65),(33.95,116.2),(34.0,113.85),(33.9,114.9),(34.3,116.9)]
    for i,s in enumerate(S_):
        p=np.array(LL(*s));m=(p+k)/2+np.array([p[1]-k[1],k[0]-p[0]])*.08*(-1)**i;P=smooth([p,m,k],20);u=ss(T,287.8+i*.16,289.6+i*.16);wat=i in(7,10,9)
        if u>0:f=glow(f,cut(P,u),(120,200,235) if wat else (250,206,130),6)
        if u>=1:
            for j in range(3):
                q=P[int(((T*.22+j/3+i*.13)%1)*(len(P)-1))];cv2.circle(f,(int(q[0]),int(q[1])),7,(255,255,255),-1,cv2.LINE_AA)
    kx,ky=k
    if T>293.3:
        a=ss(T,293.3,293.9)*(1-ss(T,295.9,296.6));o=f.copy();cv2.circle(o,(int(kx),int(ky)),60,(60,70,80),-1,cv2.LINE_AA);f=mix(f,o,a*.9)
    cv2.circle(f,(int(kx),int(ky)),15,(60,80,235),-1,cv2.LINE_AA);cv2.circle(f,(int(kx),int(ky)),15,(255,255,255),3,cv2.LINE_AA);f=ctext(f,'开封',kx,ky+58,70,col=CREAM,stroke=6,sc=INK)
    for s,t0,t1 in(('路',288.9,293.2),('船',290.4,293.2),('粮',291.7,293.2)):
        i='路船粮'.index(s);f=big(f,s,640+i*320,250,150,T,t0,t1=t1)
    f=big(f,'城没了，路还在',W/2,250,110,T,293.6,col=CREAM,t1=296.0);f=big(f,'人就会回来',W/2,250,120,T,296.1);return vig(push(f,1+.006*t,kx/W,ky/H),.3)
def h_2(t,d,T):return ge2('E11',t,d,0,140)
def road(t,d,T):
    cy=keys(T,[(299.8,-250),(301.0,-250),(302.2,730),(303.6,730),(304.7,1510),(305.3,1510),(306.4,3230),(308.6,3230),(309.8,1720),(313,1720)]);z=keys(T,[(299.8,.86),(308.6,.86),(309.8,.245)]);u=ss(T,308.6,309.8);L=LITK(T,[(200,302.4),(301.6,304.9),(304.0,306.3),(0,1),(305.6,400),(0,1),(0,1)]);L=[max(a,u*v) for a,v in zip(L,[1,1,1,.8,1,.3,.12])]
    f=world(cy,z,T,L,hud=1-u if u<.4 else 0,axis=1. if u>0 else ss(T,300,306.4))
    if u==0:f=ctext(f,'同一条中轴线',W/2,120,70,a=ss(T,302.4,303)*(1-ss(T,307.8,308.4)),col=GOLD,stroke=6,sc=INK)
    return vig(f,.35)
def tow1(t,d,T):
    f=grade(kb(R+'R07_01.jpg',t/d,(.5,.80,1.5),(.5,.45,1.02)),1.1,.86);return vig(big(f,'1049年',1500,420,150,T,316.6),.25)
def tow2(t,d,T):
    f=grade(kb(R+'R07_04.jpg',t/d,(.45,.5,1.05),(.55,.5,1.18)),1.05,.85);return vig(f,.3)
def tow3(t,d,T):return vig(grade(kb(R+'R07_05.jpg',t/d,(.5,.5,1.15),(.5,.5,1.35)),1.05,.82),.3)
def tow4(t,d,T):
    f=ge2('E09',t,d,20,300);
    if T>324.4:
        a=ss(T,324.4,325.2)*(1-ss(T,326.6,327.2))*.75;g=f.copy();water(g,420,T,a=.85,flow=120);f=mix(f,g,a)
    return f
def gate(t,d,T):
    f=grade(cv2.imread(G+'E13/f-000015.jpg'),1,.82);f=push(f,1+.05*t,.18,.62);x,y=W*.18,H*.62;f=big(f,'城西 · 顺天门遗址',W/2,240,100,T,332.2);return vig(f,.3)
def soil(t,d,T):
    sd=cv2.resize(pyr(img('D01_sand'))[0][...,:3],(W,1080));cu=cv2.resize(pyr(img('D02_culture'))[0][...,:3],(W,1080));mid=540;f=np.empty((H,W,3),np.uint8);o=int(20*math.sin(T*.4));xs=np.arange(W);b=mid+14*np.sin(xs*.006)+6*np.sin(xs*.021);yy=np.arange(H)[:,None];m=np.clip((yy-b[None])/6,0,1)[...,None];f=(sd*(1-m)+np.roll(cu,40,0)*m).astype(np.uint8)
    la=1. if T<338.6 or T>343.9 else .5;lb=1. if T>338.6 else .28
    g=np.where(yy<mid,la if T<338.6 else (1. if T>343.8 else .55),lb)[...,None];g=cv2.GaussianBlur(np.repeat(g.astype(np.float32),W,1),(0,0),12)[...,None];f=(f*g).astype(np.uint8)
    x=190;p=f.copy();cv2.line(p,(x,30),(x,1050),(240,246,255),5,cv2.LINE_AA)
    for y in(30,mid,1050):cv2.line(p,(x-24,y),(x+24,y),(240,246,255),5,cv2.LINE_AA)
    f=mix(f,p,ss(t,0,.6))
    if T<343.9:
        f=big(f,'4～5 米 · 黄河泥沙',W/2,270,110,T,336.0);f=big(f,'4～5 米 · 人的痕迹',W/2,720,110,T,339.2,col=CREAM)
    else:f=big(f,'一半是河',W/2,270,170,T,344.4);f=big(f,'一半是人',W/2,720,170,T,345.4,col=CREAM)
    return vig(f,.3)
def duel(t,d,T):
    if T<350.0:
        f=kb(img('C03_city_inside'),t/d,(.5,.5,1.05),(.5,.5,1.2));f=grade(f,.8);water(f,lerp(1120,140,ss(T,346.9,349.6)),T,a=.94,amp=14,flow=220);return vig(f,.45)
    return h3(T-350.0,2.9,T)
def flush(t,d,T):return ge2('E12',t,d,0,301)
def lower(t,d,T):
    f=bl('D2',lerp(400,150,ss(T,358.6,362.6)));f=push(f,1.06,.4,.6);
    # keep camera static region: use pre-push frames only
    return vig(big(f,'主河槽 ↓ 约 3 米' if 0 else '降低约 3 米',1250,200,120,T,361.4),.3)
def lower2(t,d,T):
    f=push(bl('D2',300),1.06+.01*t,.45,.6);u=ss(T,359.8,361.6);o=f.copy()
    for x in range(330,900,44):cv2.line(o,(x,512),(x+24,512),(250,250,250),4,cv2.LINE_AA)
    y=int(lerp(512,600,u))
    for x in range(330,900,44):cv2.line(o,(x,y),(x+24,y),(96,206,255),5,cv2.LINE_AA)
    if u>.15:
        for x in(480,620,760):cv2.arrowedLine(o,(x,514),(x,y-2),(96,206,255),7,cv2.LINE_AA,tipLength=.35)
    f=mix(f,o,ss(T,359.4,359.9));return vig(big(f,'降低约 3 米',1250,200,120,T,361.2),.3)
def hang(t,d,T):return ge2('E04',t,d,60,170)
def street(t,d,T):
    if T<369.5:return ge2('E11',T-367,2.5,250,330)
    cy=keys(T,[(369.5,-280),(370.4,-280),(372.2,3190),(374.4,3210)]);L=LITK(T,[(0,371.3),(0,1),(0,1),(0,1),(371.2,500),(0,1),(0,1)]);L[1:4]=[.25,.25,.25];f=world(cy,.86,T,L,hud=ss(T,370.3,370.8));return vig(f)
def end(t,d,T):
    f=ge2('E14',t,d,0,9999)
    if T>380.5:f=dim(f,1-.25*ss(T,380.5,381.5))
    f=big(f,'每一次，都回来了',W/2,450,140,T,381.4);return f
SRC=['《科学报告》2020：公元1642年黄河洪水毁灭开封的地质考古证据','新华网、中新网、人民网：开封州桥、顺天门、景龙门遗址考古报道','开封党史方志网：城摞城、魏国大梁城','水利部黄河水利委员会、人民日报：调水调沙成果','影像：Google Earth / Airbus / Maxar / CNES / Landsat Copernicus','图片（维基共享）：Windmemories、Yumeto、Gisling、漢氏（CC BY-SA）；A Chinese ID（壶口，CC BY-SA）','Masini 等，Remote Sensing 2017（CC BY）；美国国会图书馆藏黄河图；故宫藏《清明上河图》']
def src(t,d,T):
    f=dim(kb(img('D01_sand'),0,(.5,.5,1.),(.5,.5,1.)),.30);f=ctext(f,'资料来源',W/2,170,76,col=GOLD)
    for i,s in enumerate(SRC):f=ctext(f,s,W/2,310+i*92,36,a=ss(t,.1+i*.08,.5+i*.08),col=(236,230,216),fnt=SANS)
    return f
TL=[(0,h1),(2.85,h2),(4.62,h3),(6.6,h4),(9.55,a1),(14.0,a2),(17.0,ph('R01_03.jpg',(.45,.5,1.05),(.45,.45,1.3))),(19.6,ph('R01_01.jpg',(.5,.55,1.05),(.5,.42,1.3))),(22.2,ph('R01_02.jpg',(.5,.35,1.1),(.5,.6,1.25))),(25.5,a5),(33.05,a6),(36.85,b1),(50.9,qm('R15_02.jpg',(.24,.50,.66),(.36,.50,.66))),(53.85,qm('R15_02.jpg',(.70,.50,.72),(.80,.50,.72))),(56.15,c1),(63.9,a5),(66.95,c2),(73.2,c3),(86.2,c4),(90.0,c5),(94.5,d1),(107.3,d2),(110.95,d3),(114.45,e1),(119.65,e2),(122.35,e2h),(124.0,e3),(130.5,e4),(135.95,e5),(139.5,split),(147.5,sand),(154.1,rivmap),(166.45,breaks),(176.2,f1),(182.0,f1b),(183.4,f2),(191.35,f3),(196.75,f4),(202.75,f5),(206.9,f6),(212.65,f7),(215.4,r1),(218.9,r2),(221.6,f9),(224.6,f10),(229.4,f11),(238.25,g1),(242.9,g2),(248.6,g3),(251.9,g4),(254.0,g5),(256.8,g6),(259.7,g7c),(266.3,g8),(269.35,g9),(271.9,g10),(276.25,g11),(279.9,g12),(284.1,h_1),(287.65,hub),(297.15,h_2),(299.75,road),(312.45,tow1),(317.9,tow2),(320.0,tow3),(322.0,tow4),(331.3,gate),(335.35,soil),(346.5,duel),(352.8,flush),(358.6,lower2),(363.45,hang),(366.9,street),(374.25,end),(383.1,src)]
END=388.5
SUB=json.load(open('/home/claude/film/subs.json'))
FULLGE={a1,a2,e1,e2,e5,h_1,h_2,tow4,flush,hang,end}
def credit(f):return over(f,text('Google Earth · Airbus / Maxar / CNES / Landsat Copernicus',22,(235,235,230),SANS,stroke=2,sc=(20,20,20)),24,H-46,.85)
def frame(i):
    T=i/30.;k=max(j for j,(a,_) in enumerate(TL) if a<=T+1e-6);a,fn=TL[k];b=TL[k+1][0] if k+1<len(TL) else END
    f=fn(T-a,b-a,T)
    if f.dtype!=np.uint8:f=f.astype(np.uint8)
    if fn in FULLGE or fn in(rivmap,breaks,g7c,hub,gate) or (fn is street and T<369.5):f=credit(f)
    for s,e,z,en,_ in SUB:
        if s<=T<e:
            q=ss(T,s,s+.1);A=text(z,58,(255,255,255),SANS,stroke=5,sc=(16,12,8));B=text(en,32,(240,236,224),SANS,stroke=3,sc=(16,12,8));over(f,A,W/2-A.shape[1]/2,918,q);over(f,B,W/2-B.shape[1]/2,998,q);break
    return f
