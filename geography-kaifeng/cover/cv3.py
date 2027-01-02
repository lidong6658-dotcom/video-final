src=open('cv.py').read();exec(src[:src.index("def tall_():")])
def big(s,z,path=BR,fat=0,top=(255,255,255),bot=(255,255,255),sh=16,sp=0,ol=None,oc=(6,8,12)):
    F=ImageFont.truetype(path,z);w=int(sum(F.getlength(c)+sp for c in s))+160;h=int(z*1.35)+120;ol=ol or max(6,z//15)
    def lay(st):
        m=Image.new('L',(w,h));d=ImageDraw.Draw(m);x=80
        for c in s:d.text((x,50),c,255,font=F,stroke_width=st);x+=F.getlength(c)+sp
        return np.asarray(m,np.float32)/255
    A=lay(fat);O=lay(fat+ol);S=cv2.GaussianBlur(np.roll(O,(z//18,0),(0,1)),(0,0),sh);g=np.clip((np.arange(h)-50-z*.2)/(z*.8),0,1)[:,None,None];c=np.array(top[::-1])*(1-g)+np.array(bot[::-1])*g;c=c*np.ones((1,w,1));col=c*A[...,None]+np.array(oc)*(1-A[...,None]);o=np.zeros((h,w,4),np.uint8);o[...,:3]=col.clip(0,255);o[...,3]=np.clip(O+S*.9*(1-O),0,1)*255;return o
V=sys.argv[1];WT=dict(top=(255,255,255),bot=(255,255,255));YL=dict(top=(255,240,40),bot=(255,214,0));RD_=dict(top=(255,70,44),bot=(226,20,16),oc=(255,255,255))
L1,L2=(WT,YL) if V=='a' else (WT,RD_)
I2='/home/claude/kaifeng_film/in2/'
#      file, label, depth, centre row (fraction), zoom, x centre
LY=[(KFD+'G11_sand_outside_v2.png','清','地下 3 米',.47,1.0,.5),(KFD+'G10_city_bowl.png','明','地下 5～6 米',.50,1.0,.5),(KFD+'G03_jin_city.png','金','地下约 6 米',.40,1.0,.5),(I2+'F01_song_street_people.png','北宋','地下 8～10 米',.60,1.0,.5),(KFD+'G02_tang_city.png','唐','地下 10～12 米',.47,1.0,.5),(KFD+'G17_daliang.png','战国','地下 12～14 米',.51,1.0,.5)]
def sharp(a,k=.5):return cv2.addWeighted(a,1+k,cv2.GaussianBlur(a,(0,0),1.6),-k,0)
def grade(a,g=.82,s=1.28,m=1.12):
    a=(a.astype(np.float32).clip(0,255)/255);hs=cv2.cvtColor(a,cv2.COLOR_BGR2HSV);hs[...,1]=np.clip(hs[...,1]*s,0,1);a=cv2.cvtColor(hs,cv2.COLOR_HSV2BGR);return (a**g*m).clip(0,1)*255
def cover(W,H,hz,gap,first,rows=None,zs=None,lab=(96,34),lx=40,skyc=(.0,.36)):
    r=np.random.RandomState(12);y,x=np.mgrid[0:H,0:W].astype(np.float32)
    nz=lambda s,a:np.interp(np.arange(W),np.arange(0,W+s,s),r.randn(len(np.arange(0,W+s,s))))*a
    smoothc=lambda v:cv2.GaussianBlur(v.astype(np.float32)[None],(0,0),9)[0]
    E=beds(H-hz+80,37,(104,164,214),thin=(5,40),con=.42,w=W);f=np.zeros((H,W,3),np.float32)
    # surface: flood silt with roof ridges still showing
    g=sharp(cv2.imread(KFD+'G18_buried_roofs.png')[...,:3].astype(np.float32));sc=max(W/g.shape[1],(hz+60)/(g.shape[0]*.80));g=cv2.resize(g,None,fx=sc,fy=sc,interpolation=cv2.INTER_CUBIC);X=(g.shape[1]-W)//2;y0=max(0,int(g.shape[0]*.86)-(hz+60));g=g[y0:y0+hz+60,X:X+W];sk=cv2.imread(KFD+'G09_breach_v2.png')[...,:3].astype(np.float32);sk=sk[:int(sk.shape[0]*.155)];sk=cv2.resize(sk,(W,int(hz*.72)),interpolation=cv2.INTER_CUBIC);g=grade(g,1.05,1.25,.92)
    hl=.27*W*9/16*1.0 if 0 else None
    f[:hz+60]=g;q=np.zeros((hz+60,W),np.float32);h_=len(sk);q[:h_]=1;lum=cv2.GaussianBlur(g.mean(2),(0,0),2);skm=np.clip((lum-118)/40,0,1)*np.clip((hz*.66-y[:hz+60])/(hz*.18),0,1);S=np.zeros_like(g);S[:h_]=sk*.62;S[h_:]=sk[-1:]*.62;yy_=np.clip(y[:hz+60]/(hz*.62),0,1)[...,None];f[:hz+60]=cv2.GaussianBlur(g,(0,0),.8)*(.55+.45*yy_)*(np.array([1.04,.92,.84])*(1-yy_)+yy_)
    w0=smoothc(nz(60,7)+nz(240,10));m=np.clip((y-(hz+w0))/2,0,1)[...,None];f=f*(1-m);idx=np.clip(y-hz+30,0,len(E)-1).astype(int);f+=E[idx,x.astype(int)]*m*(.78-.34*np.clip((y-hz)/(H-hz),0,1))[...,None];f*=1-.55*(np.exp(-np.abs(y-hz-w0)/7)*(y>hz+w0))[...,None]
    hh=(H-hz-first-18)/6;cs=[]
    for k,(p,n,d,cy,z,cxx) in enumerate(LY):
        t=hz+first+k*hh;b=t+hh-gap;a=sharp(cv2.imread(p)[...,:3].astype(np.float32));sc=W/a.shape[1]*z;a=cv2.resize(a,None,fx=sc,fy=sc,interpolation=cv2.INTER_CUBIC);a=grade(a,.80 if k!=3 else .86);C=int(a.shape[0]*cy-(b-t)/2);X=int((a.shape[1]-W)*cxx);top=t+smoothc(nz(70,5)+nz(260,9));bot=b+smoothc(nz(60,4)+nz(220,7))
        if k==5:bot=np.maximum(bot,b)
        iy=np.clip(y-t+C,0,a.shape[0]-1).astype(int);pic=a[iy,np.clip(x+X,0,a.shape[1]-1).astype(int)]
        mk=np.clip((y-top)/2,0,1)*np.clip((bot-y)/2,0,1);ins=1-.72*np.exp(-np.clip(y-top,0,999)/16)-.18*np.exp(-np.clip(bot-y,0,999)/12);warm=np.array([.86,.98,1.08]);pic=pic*ins[...,None]*warm*(1.04-.02*k);f=f*(1-mk[...,None])+pic*mk[...,None]
        ln=np.exp(-((y-bot)/2.2)**2)+.8*np.exp(-((y-top)/1.6)**2);gl=np.exp(-np.abs(y-bot)/15)*.55+np.exp(-np.abs(y-top)/12)*.35;f=f+gl[...,None]*np.array([22,92,168])*.75;f=f*(1-.85*ln.clip(0,1)[...,None])+np.array([120,206,250])*.85*ln.clip(0,1)[...,None];cs.append((t,b))
    for k,(t,b) in enumerate(cs): # legible label area on the left
        f*=1-(.66*np.clip(1-(x-lx)/(lab[0]*4.3),0,1)**.8*np.clip((y-t)/20,0,1)*np.clip((b-y)/20,0,1))[...,None]
    v=1-.42*np.clip(np.hypot((x/W-.5)*1.15,(y/H-.5)*.95)-.36,0,1)*1.6;f=(f*v[...,None]).clip(0,255)
    for k,(t,b) in enumerate(cs):
        n,d=LY[k][1:3];B=big(n,lab[0],fat=2,sh=9);D=text(d,lab[1],(255,255,255),SANS,stroke=5,sc=(8,14,24));c=(t+b)/2;f=put(f,B,lx-80,c-lab[0]*.60-50-lab[1]*.25);f=put(f,D,lx+6,c+lab[0]*.34)
    return f.clip(0,255).astype(np.uint8)
def mid(f,T,y):return put(f,T,(f.shape[1]-T.shape[1])/2,y)
a=cover(1440,1920,640,34,30,lab=(92,33),lx=44)
d=np.linspace(0,1,640)[:,None,None];a[:640]=(a[:640]*(.50+.5*np.clip((d-.62)/.3,0,1))).astype(np.uint8)
a=mid(a,big('开封地下',246,fat=5,sp=4,**L1),-20);a=mid(a,big('叠着六座城',262,fat=7,**L2),236)
P=cover(1240,1080,150,22,14,lab=(70,26),lx=78)
E=beds(1100,37,(104,164,214),thin=(5,40),con=.42,w=1920)[:1080]*.40;y,x=np.mgrid[0:1080,0:1920].astype(np.float32);b=E.copy();wob=np.interp(np.arange(1080),np.arange(0,1200,60),np.random.RandomState(4).randn(20))*16;wob=cv2.GaussianBlur(wob.astype(np.float32)[None],(0,0),12)[0]
x0=680;m=np.clip((x-x0-26-wob[:,None])/3,0,1)[...,None];Q=np.zeros_like(b);Q[:,x0:]=P
sh=np.exp(-np.clip(x-x0-26-wob[:,None],0,999)/46)*.55;b=b*(1-m)+Q*(1-sh[...,None])*m;e=np.exp(-((x-x0-26-wob[:,None])/2.2)**2)[...,None];gl=np.exp(-np.abs(x-x0-26-wob[:,None])/22)[...,None];b=b+gl*np.array([22,92,168])*.6;b=b*(1-.85*e)+np.array([120,206,250])*.85*e
b=b*(1-.45*np.exp(-((x-330)/420)**2-((y-540)/480)**2))[...,None];b=b.clip(0,255).astype(np.uint8)
for T_,yy in((big('开封地下',156,fat=4,**L1),130),(big('叠着',256,fat=7,**L2),318),(big('六座城',204,fat=6,**L2),612)):b=put(b,T_,350-T_.shape[1]/2,yy)
O='/home/claude/cover/';cv2.imwrite(O+V+'_3x4.png',a);cv2.imwrite(O+V+'_16x9.png',b)
