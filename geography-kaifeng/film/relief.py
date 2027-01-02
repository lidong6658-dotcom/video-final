from lib import *
RW,RH=3600,1300
F2='/home/claude/film/relief.npy'
def add(hm,s,x,y,sc,flip=False,hgt=1.,rot=0):
    c=np.zeros((RH,RW,4),np.uint8);spr(c,s,x,y,sc,flip=flip,rot=rot,anc=(.5,.5));return c
def build():
    r=np.random.RandomState(4);H0=np.zeros((RH,RW),np.float32)
    def sprite(s,x,y,sc,flip=False,rot=0,hg=16):
        nonlocal H0
        w=int(s.shape[1]*sc);h=int(s.shape[0]*sc);q=cv2.resize(s,(w,h),interpolation=cv2.INTER_AREA if sc<1 else cv2.INTER_CUBIC);q=q[:,::-1] if flip else q
        if rot:
            M=cv2.getRotationMatrix2D((w/2,h/2),rot,1);q=cv2.warpAffine(q,M,(w,h),borderValue=(0,0,0,0))
        a=(q[...,3]>110).astype(np.uint8);d=cv2.distanceTransform(a,cv2.DIST_L2,5);b=hg*np.sqrt(np.clip(d/18,0,1));g=cv2.cvtColor(q[...,:3],cv2.COLOR_BGR2GRAY).astype(np.float32);g=cv2.GaussianBlur(g,(0,0),1.6);loc=cv2.GaussianBlur(g,(0,0),9);ln=np.clip((loc-g-9)/26,0,1);b=b-ln*8*(a>0)
        x0,y0=int(x-w/2),int(y-h/2);X0,Y0=max(0,x0),max(0,y0);X1,Y1=min(RW,x0+w),min(RH,y0+h);sub=H0[Y0:Y1,X0:X1];bb=b[Y0-y0:Y1-y0,X0-x0:X1-x0];aa=a[Y0-y0:Y1-y0,X0-x0:X1-x0];H0[Y0:Y1,X0:X1]=np.where(aa>0,np.maximum(bb,3),sub)
    # clouds
    cl=np.zeros((RH,RW),np.uint8)
    def spiral(x,y,R_,d,turn=1.7,wd=9):
        th=np.linspace(0,turn*2*math.pi,70);rr=R_*(1-th/th[-1]*.86);P=np.stack([x+d*rr*np.cos(th),y+rr*np.sin(th)*.82],1);cv2.polylines(cl,[np.int32(P*8)],False,255,wd,cv2.LINE_AA,3)
    for i in range(230):
        x,y=r.rand()*RW,r.rand()*RH;R_=26+r.rand()*40;d=r.choice([-1,1]);spiral(x,y,R_,d);spiral(x+d*R_*1.5,y+R_*.35,R_*.7,-d,1.5,8)
        th=np.linspace(0,1,40);P=np.stack([x-d*(R_+th*R_*4.2),y+R_*.5+10*np.sin(th*7)+th*14],1);cv2.polylines(cl,[np.int32(P*8)],False,255,8,cv2.LINE_AA,3)
    c=cv2.GaussianBlur(cl.astype(np.float32)/255,(0,0),2.2);H0=c*9
    hs=P_('F01_animals')[1];eg=P_('F02_birds_sheep')
    for k,x in enumerate((760,2000,3240)):
        sprite(hs,x,760,1.42,hg=24,rot=4)
        # antlers
        w,h=591*1.42,424*1.42;hx,hy=x+w*.40,760-h*.47
        t=np.zeros((RH,RW),np.uint8)
        for dx in(-6,16):
            for a,b in(((hx+dx,hy+34),(hx+dx-30,hy-52)),((hx+dx-30,hy-52),(hx+dx-62,hy-92)),((hx+dx-20,hy-22),(hx+dx+10,hy-70)),((hx+dx-34,hy-60),(hx+dx-26,hy-104))):cv2.line(t,tuple(np.int32(a)),tuple(np.int32(b)),255,11,cv2.LINE_AA)
        # wing flames behind legs
        for lx,ly in((-150,150),(110,170)):
            for j in range(5):
                th=np.linspace(0,1,30);P=np.stack([x+lx-th*(120-10*j),760+ly-j*13-th*th*(26+10*j)],1);cv2.polylines(t,[np.int32(P)],False,255,9,cv2.LINE_AA)
        tt=cv2.GaussianBlur(t.astype(np.float32)/255,(0,0),2);H0=np.where(tt>.25,np.maximum(H0,tt*20),H0)
        sprite(eg[3],x-430,330,1.05,hg=20);sprite(eg[4],x+330,250,1.0,hg=20)
    # masonry joints
    J=np.zeros((RH,RW),np.float32);y=0;k=0
    while y<RH:
        hh=int(86+r.rand()*26);cv2.line(J,(0,y),(RW,y),1,5);x=-int(r.rand()*260)
        while x<RW:x+=int(230+r.rand()*170);cv2.line(J,(x,y),(x,y+hh),1,5)
        y+=hh
    H0-=cv2.GaussianBlur(J,(0,0),1.6)*13
    n=r.rand(RH,RW).astype(np.float32);H0+=(cv2.GaussianBlur(n,(0,0),1.3)-.5)*5+(cv2.GaussianBlur(n,(0,0),7)-.5)*40
    gx=cv2.Sobel(H0,cv2.CV_32F,1,0,ksize=3)/8;gy=cv2.Sobel(H0,cv2.CV_32F,0,1,ksize=3)/8;st=cv2.GaussianBlur(r.rand(RH,RW).astype(np.float32),(0,0),30);st=(st-st.mean())/st.std()
    np.save(F2,np.dstack([gx,gy,1+.10*st+.012*np.clip(H0,-10,20)]).astype(np.float16))
if not os.path.exists(F2):build()
_N=None
def wall(cx,cy,z,lx,ly,lum=1.,amb=.2):
    "lit relief; (lx,ly) light position in frame px"
    global _N
    if _N is None:_N=np.load(F2).astype(np.float32)
    M=np.float32([[z,0,W/2-z*cx],[0,z,H/2-z*cy]]);n=cv2.warpAffine(_N,M,(W,H),borderMode=cv2.BORDER_REFLECT)
    y,x=np.mgrid[0:H,0:W].astype(np.float32);dx,dy=lx-x,ly-y;d=np.sqrt(dx*dx+dy*dy+260**2);L=(-n[...,0]*dx-n[...,1]*dy)*1.15/d+300/d;f=np.clip(L,0,1.25)*np.clip(900/d,0,1.15)
    v=(amb+f*1.05*lum)*n[...,2];b=np.array([150,164,172],np.float32);w=b*v[...,None]*(1+np.array([-.10,.0,.08],np.float32)*np.clip(f,0,1)[...,None]);return np.clip(w,0,255).astype(np.uint8)
if __name__=='__main__':
    a=wall(760,640,1.25,300,200);b=wall(2000,400,1.5,1500,300);cv2.imwrite('rw.jpg',cv2.resize(np.hstack([a,b]),None,fx=.5,fy=.5))
