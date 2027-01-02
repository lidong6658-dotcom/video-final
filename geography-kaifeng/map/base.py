import sys,os,numpy as np,cv2,math
sys.path[:0]=['/home/claude/geo'];os.chdir('/home/claude/geo')
from tiles import many,ll2t
Z=9;LO0,LO1,LA0,LA1=97,123.5,29.5,42.5
x0,y0=ll2t(LA1,LO0,Z);x1,y1=ll2t(LA0,LO1,Z);X0,Y0,X1,Y1=int(x0),int(y0),int(x1),int(y1)
def grid(src,s):
    X0_,Y0_,X1_,Y1_=X0>>s,Y0>>s,X1>>s,Y1>>s;L=[(Z-s,x,y) for y in range(Y0_,Y1_+1) for x in range(X0_,X1_+1)];T=many(src,L)
    M=np.zeros(((Y1_-Y0_+1)*256,(X1_-X0_+1)*256,3),np.uint8);miss=0
    for (z,x,y),t in zip(L,T):
        if t is None:miss+=1;continue
        M[(y-Y0_)*256:(y-Y0_+1)*256,(x-X0_)*256:(x-X0_+1)*256]=t
    print(src,len(L),'miss',miss);f=2**s;ox,oy=(X0-X0_*f)*256//f,(Y0-Y0_*f)*256//f;return M[oy:oy+(Y1-Y0+1)*256//f,ox:ox+(X1-X0+1)*256//f]
d=grid('dem',1).astype(np.float32);h=d[...,0]*256+d[...,1]+d[...,2]/256-32768;h=np.maximum(cv2.GaussianBlur(h,(0,0),1.2),0)
t=grid('esri',int(sys.argv[1]))[...,::-1];np.save('../map/t%s.npy'%sys.argv[1],t);cv2.imwrite('/tmp/b%s.jpg'%sys.argv[1],cv2.resize(t,(1500,923),interpolation=cv2.INTER_AREA))
