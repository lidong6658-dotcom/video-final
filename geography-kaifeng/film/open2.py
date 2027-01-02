from world import *
import subprocess,sys
CW,CH=4600,2300;GY=1330;RB=1010;WL=905;LT=800
def canvas():
    sand=tile(cv2.imread(I+'D01_sand.png')[:,:,:3],CW,CH).astype(np.float32);cul=tile(cv2.imread(I+'D02_culture.png')[:,:,:3],CW,CH).astype(np.float32)
    yy=np.arange(CH)[:,None].astype(np.float32);xs=np.arange(CW)[None].astype(np.float32)
    g=np.clip(yy/GY,0,1)[...,None];sky=(np.array([205,222,228],np.float32)*(1-g)+np.array([188,216,232],np.float32)*g)
    sky=sky+(sand.mean(2,keepdims=True)-sand.mean())*.10
    # terrain: left plain | levee | river bed | levee | city plain
    px=[0,250,620,760,900,1980,2120,2260,2640,CW];py=[GY,GY,LT,LT,RB,RB,LT,LT,GY,GY]
    top=np.interp(xs[0],px,py)+5*np.sin(xs[0]*.013)+3*np.sin(xs[0]*.041);top=cv2.GaussianBlur(top.astype(np.float32)[None],(0,0),9)[0]
    G=yy>=top[None];dep=np.clip((yy-np.minimum(top,GY-0)[None]*0-GY)/1000,0,1)[...,None]
    out=np.where(G[...,None],sand*(1-.35*dep),sky)
    # rammed-earth levees, darker with tamping lines
    base=np.interp(xs[0],[0,250,620,2640,2641,CW],[GY,GY,GY,GY,GY,GY]);lev=np.interp(xs[0],[250,620,760,900,1000,1880,1980,2120,2260,2640],[GY,LT,LT,RB,GY,GY,RB,LT,LT,GY])
    L=(yy>=np.maximum(top,lev)[None])&(yy<GY)&(((xs>250)&(xs<1000))|((xs>1880)&(xs<2640)))
    c=np.array([84,124,172],np.float32)*(1+.10*np.sin(yy*.24+np.sin(xs*.01)))[...,None]+(sand.mean(2,keepdims=True)-sand.mean())*.3
    out=np.where(L[...,None],c,out)
    # culture layers under the city
    for y0,h in((GY+120,70),(GY+300,70),(GY+470,75),(GY+660,75),(GY+850,80)):
        w=14*np.sin(xs*.004+y0)+6*np.sin(xs*.013);m=(1/(1+np.exp(np.clip(-(yy-y0-w)/4,-60,60))))*(1/(1+np.exp(np.clip((yy-y0-h-w)/4,-60,60))))*np.clip((xs-2450)/260,0,1);out=out*(1-m[...,None])+cul*m[...,None]
    for k in range(-4,5):
        r=np.clip(top+k,0,CH-1).astype(int);out[r,np.arange(CW)]*=.35
    out=np.clip(out,0,255).astype(np.uint8)
    s=cv2.imread(I+'A04_ming.png',-1);ys=np.where((s[...,3]>40).any(1))[0];s=s[ys[0]:ys[-1]+1];s=cv2.resize(s,None,fx=.60,fy=.60,interpolation=cv2.INTER_AREA);print(s.shape)
    x=2700
    while x<CW:over(out,s,x,GY-s.shape[0]+6);x+=s.shape[1]
    P=P_('F03_plants')
    for i,(X,Y,q,z) in enumerate(((690,LT,0,.42),(2190,LT,0,.42),(2560,GY-60,3,.25),(330,GY-70,2,.25),(2420,1060,4,.24),(60,GY,1,.5),(2700,GY,0,.4),(480,985,4,.24))):spr(out,P[min(q,len(P)-1)],X,Y+8,z)
    return out
B=canvas();LV=[B]
for _ in range(3):LV.append(cv2.resize(LV[-1],None,fx=.5,fy=.5,interpolation=cv2.INTER_AREA))
BT=P_('F04_boats');print([b.shape for b in BT])
FULL=B
SUB=[(0,2.6,'开封地下，叠着六座古城','Six ancient cities lie stacked beneath Kaifeng'),(2.8,5.9,'埋掉它们的，是一条比城市还高的河','What buried them is a river that runs higher than the city'),(6.1,8.3,'这条河造出了脚下的平原','This river built the plain beneath our feet'),(8.3,10.6,'又把城市一次次埋进平原','and buried the city in it, again and again'),(10.9,13.4,'河，是怎么跑到城市头顶上的？','How did a river end up above a city?')]
def s1(t):
    u=ss(t,.3,3.1);z=math.exp(lerp(math.log(.95),math.log(.165),u));cy=lerp(-260,3000,u)
    return world(cy,z,t,[1]*7,hud=ss(t,1.8,2.6),dash=ss(t,1.8,2.6))
def s2(t):
    K=lambda a:keys(t,a)
    z=K([(3,1.05),(5.6,.80),(8.2,.445),(14,.42)]);cx=K([(3,3420),(5.6,1900),(8.2,2250),(14,2300)]);cy=K([(3,1130),(5.6,900),(8.2,1290),(14,1270)])
    # animate water + boats at native canvas scale in a screen-space pass
    f=cam(LV,cx,cy,z,border=cv2.BORDER_REFLECT)[...,:3].copy();sx=lambda x:(x-cx)*z+W/2;sy=lambda y:(y-cy)*z+H/2
    crowd(f,t,9,sy(GY)+4*z,x0=sx(2650),x1=sx(4600),h=74*z,seed=4,roles=('man','woman','porter','scholar'),dy=10*z)
    for b,x0,v,sc in((0,1150,6,.34),(1,1800,-12,.34)):
        q=BT[b];spr(f,q,sx(x0+v*(t-3)),sy(WL+18+3*math.sin(t*2+b)),sc*z,rot=.012*math.sin(t*1.7+b),flip=False)
    g=f.copy();water(g,sy(WL),t,0,W,min(H,sy(RB+30)),a=.93,amp=6*z,flow=80)
    X=(np.arange(W)-W/2)/z+cx;Y=(np.arange(H)-H/2)/z+cy
    l=np.interp(Y,[LT,RB],[760,900]);r=np.interp(Y,[LT,RB],[2120,1980]);m=((X[None]>l[:,None])&(X[None]<r[:,None])&(Y[:,None]<RB)).astype(np.float32);m=cv2.GaussianBlur(m,(0,0),1)[...,None]
    f=(f*(1-m)+g*m).astype(np.uint8)
    a=ss(t,7.6,8.4)
    if a>0:
        o=f.copy();y1,y2=int(sy(RB)),int(sy(GY));xa,xb=int(sx(1500)),int(sx(3300))
        for y,p,q in((y1,sx(1450),sx(2960)),(y2,sx(2560),sx(3000))):
            for x in range(int(p),int(q),26):cv2.line(o,(x,y),(x+14,y),(60,60,225),4,cv2.LINE_AA)
        xx=int(sx(2870));cv2.arrowedLine(o,(xx,(y1+y2)//2),(xx,y1+4),(60,60,225),5,cv2.LINE_AA,tipLength=.28);cv2.arrowedLine(o,(xx,(y1+y2)//2),(xx,y2-4),(60,60,225),5,cv2.LINE_AA,tipLength=.28)
        f=mix(f,o,a);ctext(f,'河床',sx(1450),sy(RB+75),54,a,col=CREAM,stroke=6,sc=INK);ctext(f,'开封城',sx(3500),sy(870),58,a,col=CREAM,stroke=6,sc=INK);ctext(f,'大堤',sx(2190),sy(1110),44,a,col=CREAM,stroke=6,sc=INK)
        over(f,text('示意图，高差已夸大',26,(240,240,235),SANS,stroke=4,sc=INK),40,30,a)
    return f
def frame(t):
    if t<3.1:f=s1(t)
    elif t<3.7:f=mix(s1(t),s2(t),ss(t,3.1,3.7))
    else:f=s2(t)
    f=vig(f,.25)
    for a,b,z,e in SUB:
        if a<=t<b:
            ctext(f,z,W/2,975,56,fnt=SANS,stroke=6,sc=(20,14,8));ctext(f,e,W/2,1034,28,fnt=SANS,stroke=4,sc=(20,14,8))
    return f
if __name__=='__main__':
    if sys.argv[1]=='p':
        T=[.2,1.6,2.9,4,5.2,6.4,7.6,9,12];A=[cv2.resize(frame(t),(960,540),interpolation=cv2.INTER_AREA) for t in T];cv2.imwrite('/tmp/o.jpg',np.vstack([np.hstack(A[i:i+3]) for i in (0,3,6)]))
    else:
        p=subprocess.Popen('ffmpeg -y -loglevel error -f rawvideo -pix_fmt bgr24 -s 1920x1080 -r 30 -i - -c:v libx264 -crf 17 -pix_fmt yuv420p -movflags +faststart /home/claude/kaifeng_opening_sample.mp4'.split(),stdin=subprocess.PIPE)
        for i in range(405):p.stdin.write(frame(i/30).tobytes())
        p.stdin.close();p.wait()
