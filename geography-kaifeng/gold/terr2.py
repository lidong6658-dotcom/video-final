import sys,os,numpy as np,cv2,math
sys.path[:0]=['/home/claude/geo'];os.chdir('/home/claude/geo')
from tiles import many,ll2t
#        lo0 lo1 la0 la1 z  log  k   shade min_sea
S={'gwide':(66,142,9,56,7,2500,.030,1.0,9000),'gmid':(107.2,116.7,33.5,40.2,10,180,.040,.75,0),'ggul':(109.72,110.62,36.78,37.45,12,1e5,.0052,.62,0)}
def lerpc(v,X,C):
    o=np.empty(v.shape+(3,),np.float32)
    for a in range(0,v.shape[0],256):
        for k in range(3):o[a:a+256,:,k]=np.interp(v[a:a+256],X,[c[k] for c in C])
    return o
for n in (sys.argv[1:] or S):
    lo0,lo1,la0,la1,z,lg,kk,sg,ms=S[n];O=f'/home/claude/gold/{n}_';x0,y0=ll2t(la1,lo0,z);x1,y1=ll2t(la0,lo1,z);X0,Y0,X1,Y1=int(x0),int(y0),int(x1),int(y1)
    if not os.path.exists(O+'raw.npy'):
        L=[(z,x,y) for y in range(Y0,Y1+1) for x in range(X0,X1+1)];M=np.zeros(((Y1-Y0+1)*256,(X1-X0+1)*256),np.float32);miss=0
        for k in range(0,len(L),200):
            for (_,x,y),t in zip(L[k:k+200],many('dem',L[k:k+200])):
                if t is None:miss+=1;continue
                t=t.astype(np.float32);M[(y-Y0)*256:(y-Y0+1)*256,(x-X0)*256:(x-X0+1)*256]=t[...,0]*256+t[...,1]+t[...,2]/256-32768
        a=int((x0-X0)*256),int((y0-Y0)*256),int((x1-X0)*256),int((y1-Y0)*256);print(n,len(L),'miss',miss);np.save(O+'raw.npy',M[a[1]:a[3],a[0]:a[2]])
    d=np.load(O+'raw.npy');H,W=d.shape;sc=2.**(z-8);np.save(O+'m.npy',np.array([x0*256/sc-393*128,y0*256/sc-189*128,sc,sc]));print(n,d.shape,d.min(),d.max())
    sea=np.zeros((H,W),bool)
    if ms:
        s=cv2.medianBlur(d,5);N,lab,st,_=cv2.connectedComponentsWithStats((s<=0.3).astype(np.uint8),connectivity=4)
        for i in range(1,N):
            if st[i,4]>ms:sea|=lab==i
        la=np.linspace(0,1,H) # drop low-lying inland patches
        mm=np.zeros((H,W),np.uint8)
        def px(lo,l):x,y=ll2t(l,lo,z);return (x-x0)*256,(y-y0)*256
        for bx in((119.0,120.45,32.9,34.2),(84,92,40.5,44)):
            a=px(bx[0],bx[3]);b=px(bx[1],bx[2]);mm[int(a[1]):int(b[1]),int(a[0]):int(b[0])]=1
        sea&=mm==0;sea=cv2.morphologyEx(sea.astype(np.uint8),cv2.MORPH_OPEN,np.ones((3,3)))>0
    h=np.maximum(d,0);h[sea]=0;h=cv2.GaussianBlur(h,(0,0),.9);del d
    if n=='ggul':q=(h-h.min())/(h.max()-h.min());C=lerpc(q,[0,.2,.45,.7,1],[(84,92,62),(140,112,66),(186,146,86),(214,176,110),(240,214,154)])
    else:C=lerpc(h,[0,15,60,150,500,1100,1800,3200,4600,5600],[(52,112,98),(62,122,102),(84,136,102),(112,142,96),(146,146,92),(184,158,98),(206,174,112),(226,204,150),(236,222,184),(250,246,232)])
    e=40*np.log1p(h/40) if n!='ggul' else h*.16;f=sg*2.**((z-9)*.75)
    gy,gx=np.gradient(e);k1=np.tanh(-(gx*.8+gy*.9)*.34*f);e2=cv2.GaussianBlur(e,(0,0),5);gy,gx=np.gradient(e2);k2=np.tanh(-(gx*.8+gy*.9)*.8*f);ao=np.clip((e-cv2.GaussianBlur(e,(0,0),14))/14*f,-1,1);del e,e2,gx,gy
    r=np.random.RandomState(1);nz=sum(cv2.resize(r.randn(H//q+2,W//q+2).astype(np.float32),(W,H),interpolation=cv2.INTER_CUBIC)*a for q,a in((1,.030),(3,.030),(14,.022),(90,.045)))
    L=1-k1*.52-k2*.34+ao*.26+nz;del k1,k2,ao
    C*=np.clip(L,.22,1.75)[...,None]*np.float32(.80);T=C;del C,L
    if sea.any():
        dd=np.full((H,W),9e3,np.float32);ds=cv2.distanceTransform(sea.astype(np.uint8),cv2.DIST_L2,5);dl=cv2.distanceTransform((~sea).astype(np.uint8),cv2.DIST_L2,5)
        W_=lerpc(ds,[0,20,70,220,700],[(34,118,120),(22,92,104),(14,62,86),(9,38,66),(6,24,48)])*(1+nz*1.6)[...,None]
        for k in range(4):W_+=np.exp(-((ds-(9+k*11))/1.2)**2)[...,None]*np.array([96,170,150],np.float32)*(.42*(1-k/4.5))
        T=np.where(sea[...,None],W_,T);T=T+np.exp(-(dl/9)**1.2)[...,None]*(~sea)[...,None]*np.array([70,54,14],np.float32)*.9+np.exp(-(ds/7)**1.2)[...,None]*sea[...,None]*np.array([70,62,24],np.float32)*.8
        c=np.exp(-((ds+dl-1)/1.2)**2)[...,None];T=T*(1-.9*c)+np.array([250,214,128],np.float32)*.9*c
    np.clip(T,0,255,out=T);T=np.ascontiguousarray(T.astype(np.uint8)[...,::-1])
    zz=h-(h.min() if n=='ggul' else 0);zz=(lg*np.log1p(zz/lg)*kk).astype(np.float32);np.save(O+'h.npy',cv2.GaussianBlur(zz,(0,0),1.2));print('zmax',zz.max())
    for k in range(5):np.save(O+f'mip{k}.npy',T);T=np.ascontiguousarray(cv2.resize(T,None,fx=.5,fy=.5,interpolation=cv2.INTER_AREA))
    cv2.imwrite(f'/tmp/{n}.jpg',cv2.resize(np.load(O+'mip1.npy'),(900,int(900*H/W)),interpolation=cv2.INTER_AREA))
