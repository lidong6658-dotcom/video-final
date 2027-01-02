import sys,os,subprocess
sys.path[:0]=['/home/claude/gold','/home/claude/depth']
from gmap import *
import gmap as GM, film3d as F3
from film2 import _hn
os.chdir('/home/claude/depth')
W,H=1920,1080
for n,ly in(('gwide',0),('gmid',0),('ggul',0)):
    q=ST.MS();q.ox,q.oy,q.st,q.sh=[float(v) for v in np.load(G_+n+'_m.npy')];q.h=np.ascontiguousarray(np.load(G_+n+'_h.npy'));q.n='gold';q.T=[np.asarray(np.load(G_+f'{n}_mip{k}.npy',mmap_mode='r')) for k in range(5)];ST.SET[n]=q
CL='/home/claude/kaifeng_ai/got/fr/'
def clip(v,sec,rate=1.25):
    "sec = time since the shot began; clips are 24 fps, rate 1.25 shows one source frame per film frame"
    return cv2.imread(f'{CL}{v}/{min(240,max(1,int(round(sec*24*rate))+1)):03d}.jpg')
fly=F3.fly;ge=F3.ge
_yy,_xx=np.mgrid[0:H,0:W]
_V=1-.62*np.clip(np.hypot((_xx/W-.5)*1.05,(_yy/H-.5)*1.1)-.30,0,1)**1.25*1.5;_V=(_V*(1-.30*np.clip(1-_xx/(W*.42),0,1)*np.clip(1-_yy/(H*.42),0,1))*1.06)[...,None].astype(np.float32)
_V2=(1.02-.5*((_xx/W-.5)**2+(_yy/H-.5)**2))[...,None].astype(np.float32)
mapv=lambda f:(f*_V).clip(0,255).astype(np.uint8)
def chip_(f,s,a,x=92,y=78):
    "small gold serif caption with a cinnabar bar"
    if a<=0:return f
    T=memo(('cp',s),lambda:text(s,36,(250,232,190),SERIF,stroke=4,sc=(18,22,22),sp=4));o=f.copy();cv2.rectangle(o,(x,y+4),(x+7,y+T.shape[0]-6),CINN[::-1],-1);f=mix(f,o,a);return over(f,T,x+20,y,a)
def bignum(f,s,sub,T,t0,t1,x,y,z=170):
    a=win(T,t0,t1,.3,.3)
    if a<=0:return f
    B=memo(('bn',s,z),lambda:brush(s,z))
    def pl():
        m=np.zeros((H//8,W//8),np.float32);cv2.ellipse(m,(int(x/8),int((y+20)/8)),(int(B.shape[1]*.50/8),int(B.shape[0]*.62/8)),0,0,360,1.,-1);return cv2.resize(cv2.GaussianBlur(m,(0,0),10),(W,H))[...,None]
    f=(f*(1-.72*a*memo(('pl',s),pl))).astype(np.uint8);f=over(f,B,x-B.shape[1]/2,y-B.shape[0]/2,a)
    if sub:S=memo(('bs',sub),lambda:text(sub,36,(244,220,170),SERIF,stroke=4,sc=(20,28,26),sp=8));f=over(f,S,x-S.shape[1]/2,y+B.shape[0]/2-24,a)
    return f
def gregion(f,C,Q,a,k=.42,col=(236,176,84),edge=4):
    if a<=0:return f
    P=C.L(Q,0);m=np.zeros((H,W),np.float32);cv2.fillPoly(m,[np.int32(np.round(P*8))],1.,cv2.LINE_AA,3);inn=m*(k*.75+.5*cv2.GaussianBlur(1-m,(0,0),22))*a;lum=f.mean(2,keepdims=True)/255
    g=(.35+1.5*lum)*np.array(col[::-1]);f=np.clip(f*(1-inn[...,None])+g*inn[...,None],0,255).astype(np.uint8);return gline(f,np.vstack([P,P[:1]]),a,edge,.7)
def lay(f,C,s,lo,la,wpx,a,col=(255,238,196)):
    "serif words lying on the land"
    if a<=0:return f
    T=memo(('ly',s),lambda:text(s,150,col,SERIF,stroke=16,sc=(24,30,26),sp=26));th,tw=T.shape[:2];c=xy(lo,la);k=wpx/tw;z=ST.hz_(*c);src=np.float32([[0,0],[tw,0],[tw,th],[0,th]]);dst=np.float32([C.P(*(c+(p-[tw/2,th/2])*k*np.array([1,1.25])),z+2)[0] for p in src]);o=cv2.warpPerspective(T,cv2.getPerspectiveTransform(src,dst),(W,H),flags=cv2.INTER_AREA);return over(f,o,0,0,a)
# ---------------------------------------------------------------- shots
def s_hook(T):
    l=lambda a,b:min(1,max(0,(T-a)/(b-a)))
    def sc(k):
        if k==0:return ge('E01',lerp(0,345,ss(T,0,3.5)))
        if k==1:f=ge('E11',lerp(215,330,l(3.3,5.3)));z=1+1.6*l(4.6,5.4)**2.5;M=cv2.getRotationMatrix2D((W/2,H*.62),0,z);f=cv2.warpAffine(f,M,(W,H),flags=cv2.INTER_CUBIC,borderMode=cv2.BORDER_REFLECT).astype(np.float32)/255;f=f**.68*np.array([.84,.98,1.06]);return (np.clip(f,0,1)*255).astype(np.uint8)
        if k==2:return F3.dust(F3.soil(T,l(5.1,6.6)),T,.7)
        if k==3:return fly('G01_song_city',l(6.1,7.5),(0,0,0,0,-.03,1.08),(0,.03,.22,0,-.15,1.55))
        if k==4:return clip('V01',T-7.0+1.0)
        if k==5:return fly('G18_buried_roofs',l(8.1,10.5),(-.12,0,.02,0,-.01,1.10),(.08,.03,.28,0,-.04,1.18))
        if k==6:return clip('V08',(T-10.1)*1.25+3.55)
        return fly('G17_daliang',l(11.9,13.7),(.05,.06,.0,0,0,1.04),(-.03,-.02,.24,0,0,1.07))
    S=[(0,0),(3.3,.35),(5.1,.28),(6.2,.3),(7.2,.2),(8.15,.3),(10.1,.25),(11.95,.3)];k=max(i for i,(a,_) in enumerate(S) if T>=a);f=sc(k);a,d=S[k]
    if k and T<a+d:f=mix(sc(k-1),f,ss(T,a,a+d))
    f=(f*_V2).clip(0,255).astype(np.uint8)
    f=chip_(f,'今天的开封',win(T,3.7,5.0,.25,.2));f=chip_(f,'地下 · 北宋东京城（想象复原）',win(T,6.45,8.05,.25,.2))
    if T>12.0:
        B=memo('t1',lambda:brush('开封地下',190));u=ss(T,12.0,12.6);w=max(2,int(B.shape[1]*u));f=over(f,B[:,:w],W/2-B.shape[1]/2,26,1.)
        f=over(f,memo('t1s',lambda:seal('六城',34)),W/2+B.shape[1]/2-6,84,ss(T,12.6,12.8));S_=memo('t2',lambda:text('为什么叠着六座古城？',58,(250,232,196),SERIF,stroke=6,sc=(24,26,26),sp=8));f=over(f,S_,W/2-S_.shape[1]/2,268,ss(T,12.4,12.7))
    return f
def s_space(T):return (ge('E01',lerp(345,0,ss(T,13.25,16.3)))*_V2).clip(0,255).astype(np.uint8)
def s_steps(T):
    use('gwide');C=cam_(T,[(16.0,106,33.5,8200,72,0),(19.6,104.5,34.5,5900,52,0),(22.9,109,36.6,3100,48,0)]);f=C.bg();o=1-ss(T,20.6,21.5)
    for Q,k,c,t0,nm,el,p,w in((Z3,.26,(120,214,170),18.15,'第三级','500 米以下',(116,31.3),560),(Z2,.34,(240,182,84),17.65,'第二级','一两千米',(107.6,35.4),560),(Z1,.40,(255,222,160),17.05,'第一级','4000 米以上',(95,33.9),760)):
        a=ss(T,t0,t0+.45)*o
        if a>0:f=gregion(f,C,Q,a,k,c);f=lay(f,C,nm,p[0],p[1],w,a);f=lay(f,C,el,p[0],p[1]-3.0,w*1.05,a,(255,226,160))
    u=ss(T,19.6,22.6)
    if u>0:f=gline(f,C.L(HH[:max(3,int(10+u*near(110.45,37.4)))],1),1,6,1.,head=u<.99)
    f=mapv(f);f=head(f,T,16.2,22.5,'中国地势','三级台阶','地势');return over(f,CP,W-420,40,.92*(1-ss(T,22.4,22.8)))
def s_loess(T):
    use('gold');C=cam_(T,[(22.7,109.6,36.6,2500,52,0),(25.6,110.0,37.1,900,42,6)]);f=C.bg();n=near(110.45,37.0);f=gline(f,C.L(HH[120:n+int(330*ss(T,22.7,24.6))],1),1,6,1.,head=T<24.5);a=ss(T,23.5,24.1)
    f=gregion(f,C,LOE,a*(1-.5*ss(T,25,25.5)),.34,(250,186,92));f=lay(f,C,'黄土高原',109.2,37.35,330,a);return mapv(f)
def s_storm(T):return (clip('V07',T-25.45)*_V2).clip(0,255).astype(np.uint8)
def s_gully(T):
    m=use('ggul');C=cam_(T,[(31.7,110.13,37.06,36,30,-6),(33.0,110.14,37.08,52,36,4),(35.3,110.15,37.11,104,50,16)]);f=C.bg(lit=0.);f=mapv(f)
    return bignum(f,'千沟万壑','黄土高原 · 真实高程',T,33.0,36,W/2,250,190)
def s_hukou(T):
    f=cv2.imread('/home/claude/v2/huk/%03d.jpg'%min(_hn,int((T-35.1)*30)+11));b=(np.arange(256)/255.)**HG*HK*255;f=cv2.LUT(f,np.clip(b,0,255).astype(np.uint8));f=push(f,1.02+.03*(T-35),.5,.5);f=f if f.dtype==np.uint8 else np.clip(f,0,255).astype(np.uint8);return chip_(f,'黄河壶口瀑布 · 实拍',ss(T,35.2,35.5))
def s_silt(T):
    use('gold');C=cam_(T,[(37.6,110.9,36.5,1700,46,-6),(41.3,113.2,36.1,2100,52,2)]);f=C.bg();f=gregion(f,C,LOE,.8,.26,(250,186,92));Q=HH[near(109.9,40.2):];f=gline(f,C.L(Q,1),.95,7,.8);f=flowdots(f,C,Q,T*1.6,1,110);f=mapv(f)
    f=over(f,CP,W-420,40,.9);return bignum(f,'十六亿吨','历史上 · 平均每年的泥沙',T,39.1,42,1330,360,170)
def s_globe(T):
    import film2 as F2
    f=s_globe0(T);return f
def _mk():
    import inspect,film2 as F2
    s=inspect.getsource(F2.s_globe).replace('def s_globe','def s_globe0').replace('s_globe.st','s_globe0.st').replace('global _gl','global _gl2').replace('_gl ','_gl2 ').replace('_gl.','_gl2.').replace('_gl=','_gl2=').replace('_gl,','_gl2,')
    s=s.replace("(40,90,150),9","(24,70,120),8").replace("(110,190,245),5","(150,214,252),4")
    i=s.index("        f=o;f=ctext(f,'%d 圈'");j=s.index('\n',i);s=s[:i]+"        gl=cv2.GaussianBlur(cv2.absdiff(o,f),(0,0),9);f=cv2.add(o,gl);f=bignum(f,'二十多圈','绕地球',T,43.3,46,1640,330,120)"+s[j:]
    s=s.replace("f=ctext(f,'高 1 米 · 宽 1 米',1640,590,44,a,col=CREAM,fnt=SANS,stroke=6,sc=INK)","_S=memo('m1',lambda:text('高一米 · 宽一米',40,(250,232,190),SERIF,stroke=4,sc=(20,24,24),sp=6));f=over(f,_S,1640-_S.shape[1]/2,570,a)")
    return s
_gl2=None
exec(_mk())
def s_gorge(T):
    use('gmid');C=cam_(T,[(44.5,110.5,37.9,560,30,0),(46.9,110.5,36.2,560,30,6),(48.9,111.9,35.0,600,34,24),(51.1,113.3,35.02,430,34,14)]);f=C.bg();f=gline(f,C.L(HH[near(110.9,39.6):],1),1,7,.9);f=flowdots(f,C,HH[near(110.9,39.2):near(114.6,35)],T*3,1,70);f=mapv(f)
    f=lab(f,C,'晋陕峡谷',110.55,36.9,win(T,44.8,47.4,.3,.4),t=T,dot=False,z=46);return lab(f,C,'桃花峪',113.53,34.96,ss(T,49.0,49.4),t=T,z=46)
def s_exit(T):
    f=fly('G15_gorge_exit',min(1,max(0,(T-50.9)/3.2)),(0,-.02,0,.05,0,1.06),(.02,.05,.30,.06,-.05,1.20));return chip_((f*_V2).clip(0,255).astype(np.uint8),'桃花峪（情景图）',ss(T,51.3,51.6))
def s_thy(T):
    use('gmid');C=cam_(T,[(53.7,113.3,34.98,250,28,-20),(54.8,113.0,35.0,265,26,-46),(56.3,112.95,35.02,265,26,-48),(57.6,113.95,35.0,300,26,46),(58.4,113.9,35.0,310,28,42),(59.6,113.5,35.0,440,42,0),(62.9,113.55,34.97,460,40,4)]);f=C.bg()
    a=win(T,58.3,64,.5,.5);b=win(T,60.2,64,.5,.5);f=gregion(f,C,smooth(np.vstack([TW,TW[:1]]),6),a,.38,(246,190,96));f=gregion(f,C,smooth(np.vstack([TE,TE[:1]]),6),b,.30,(120,214,170));f=lay(f,C,'第二级台阶',112.85,35.2,104,a);f=lay(f,C,'第三级台阶',114.2,35.2,104,b)
    f=gline(f,C.L(HH[near(111.6,34.8):],1),1,8,.9);f=flowdots(f,C,HH[near(112.0,34.8):near(115.1,35.4)],T*4,1,30);f=mapv(f);f=lab(f,C,'桃花峪',113.53,34.96,1,t=T,z=44)
    return f
TL=[(0,s_hook),(13.3,s_space),(16.05,s_steps),(22.7,s_loess),(25.45,s_storm),(31.75,s_gully),(35.1,s_hukou),(37.65,s_silt),(41.1,s_globe),(44.55,s_gorge),(50.95,s_exit),(53.75,s_thy)]
XF={16.05:.4,22.7:.4,25.45:.3,31.75:.3,35.1:.15,37.65:.25,41.1:.3,44.55:.3,50.95:.35,53.75:.35}
GEF={s_space}
CR=text('Google Earth · Airbus / Maxar / CNES / Landsat Copernicus',20,(225,225,220),SANS,stroke=2,sc=(20,20,20));NT=text('地图为示意 · 高程数据真实，起伏有夸张',21,(214,206,180),SANS,stroke=3,sc=(18,24,24))
MAPF={s_steps,s_loess,s_gully,s_silt,s_gorge,s_thy}
def frame(T):
    k=max(j for j,(a,_) in enumerate(TL) if a<=T+1e-6);a,fn=TL[k];f=fn(T);d=XF.get(a,0)
    if k and d and T<a+d:f=mix(TL[k-1][1](T),f,ss(T,a,a+d))
    if (fn is s_hook and T<5.1) or fn in GEF:f=over(f,CR,24,H-34,.8)
    if fn in MAPF:f=over(f,NT,92,H-44,.75)
    for s,b,z,en,_ in SB:
        if s<=T<b:f=over(f,memo(('z',z),lambda:text(z,54,(255,255,255),SANS,stroke=5,sc=(16,12,8))),W/2-memo(('z',z),None).shape[1]/2,920);f=over(f,memo(('e',en),lambda:text(en,29,(244,240,230),SANS,stroke=3,sc=(16,12,8))),W/2-memo(('e',en),None).shape[1]/2,990);break
    return f
if __name__=='__main__':
    if sys.argv[1]=='p':
        A=[cv2.resize(frame(float(t)),(800,450),interpolation=cv2.INTER_AREA) for t in sys.argv[2:]];cv2.imwrite('/tmp/o.jpg',np.vstack([np.hstack(A[i:i+3]) for i in range(0,len(A)//3*3,3)]))
    else:
        a,b=int(sys.argv[2]),int(sys.argv[3]);p=subprocess.Popen(f'ffmpeg -y -loglevel error -f rawvideo -pix_fmt bgr24 -s 1920x1080 -r 30 -i - -c:v libx264 -preset fast -crf 17 -pix_fmt yuv420p /home/claude/v3/p{a:05d}.mp4'.split(),stdin=subprocess.PIPE)
        for i in range(a,b):p.stdin.write(frame(i/30).tobytes())
        p.stdin.close();p.wait()
