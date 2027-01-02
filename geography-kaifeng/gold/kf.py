import sys,os,numpy as np,cv2
sys.path[:0]=['/home/claude/geo'];os.chdir('/home/claude/geo')
from tiles import many,ll2t
O='/home/claude/gold/gkf_';lo0,lo1,la0,la1,z=113.5,116.9,34.0,35.75,11;x0,y0=ll2t(la1,lo0,z);x1,y1=ll2t(la0,lo1,z);X0,Y0,X1,Y1=int(x0),int(y0),int(x1),int(y1)
if not os.path.exists(O+'raw.npy'):
    L=[(z,x,y) for y in range(Y0,Y1+1) for x in range(X0,X1+1)];M=np.zeros(((Y1-Y0+1)*256,(X1-X0+1)*256),np.float32);miss=0
    for k in range(0,len(L),200):
        for (_,x,y),t in zip(L[k:k+200],many('dem',L[k:k+200])):
            if t is None:miss+=1;continue
            t=t.astype(np.float32);M[(y-Y0)*256:(y-Y0+1)*256,(x-X0)*256:(x-X0+1)*256]=t[...,0]*256+t[...,1]+t[...,2]/256-32768
    a=int((x0-X0)*256),int((y0-Y0)*256),int((x1-X0)*256),int((y1-Y0)*256);print(len(L),'miss',miss);np.save(O+'raw.npy',M[a[1]:a[3],a[0]:a[2]])
d=np.load(O+'raw.npy');H,W=d.shape;np.save(O+'m.npy',np.array([x0*256/8-393*128,y0*256/8-189*128,8.,8.]));print(d.shape,np.percentile(d,[1,10,50,90,99]))
h=np.clip(d,0,400);h=cv2.medianBlur(h,5);h=cv2.GaussianBlur(h,(0,0),4)
y,x=np.mgrid[0:H:8,0:W:8].astype(np.float32);s=h[::8,::8];ok=s<110
A=np.stack([x,y,x*x/1e3,np.ones_like(x)],-1);c=np.linalg.lstsq(A[ok],s[ok],rcond=None)[0]
for _ in range(4):q=s-A@c;k=ok&(abs(q)<9);c=np.linalg.lstsq(A[k],s[k],rcond=None)[0]
Y,X=np.mgrid[0:H,0:W].astype(np.float32);res=h-(c[0]*X+c[1]*Y+c[2]*X*X/1e3+c[3]);del X,Y
np.save(O+'res.npy',res);print('res',np.percentile(res,[1,10,50,90,99]))
def lerpc(v,XX,C):
    o=np.empty(v.shape+(3,),np.float32)
    for a in range(0,v.shape[0],256):
        for k in range(3):o[a:a+256,:,k]=np.interp(v[a:a+256],XX,[q[k] for q in C])
    return o
C=lerpc(res,[-9,-4,0,3,7,12,40,150],[(24,78,84),(38,100,92),(58,122,98),(104,138,92),(178,160,92),(232,196,118),(206,174,112),(226,204,150)])
e=res*3;gy,gx=np.gradient(e);k1=np.tanh(-(gx*.8+gy*.9)*.55);e2=cv2.GaussianBlur(e,(0,0),8);gy,gx=np.gradient(e2);k2=np.tanh(-(gx*.8+gy*.9)*.9)
r=np.random.RandomState(1);nz=sum(cv2.resize(r.randn(H//q+2,W//q+2).astype(np.float32),(W,H),interpolation=cv2.INTER_CUBIC)*a for q,a in((1,.030),(3,.030),(14,.022),(90,.045)))
L=np.clip(1-k1*.42-k2*.36+nz,.25,1.75);T=np.ascontiguousarray(np.clip(C*(L*.84)[...,None],0,255).astype(np.uint8)[...,::-1])
zz=np.where(res>20,20+30*np.log1p((res.clip(20)-20)/30),res)+10;np.save(O+'h.npy',(cv2.GaussianBlur(zz.clip(0),(0,0),3)*.16).astype(np.float32))
for k in range(5):np.save(O+f'mip{k}.npy',T);T=np.ascontiguousarray(cv2.resize(T,None,fx=.5,fy=.5,interpolation=cv2.INTER_AREA))
cv2.imwrite('/tmp/gkf.jpg',cv2.resize(np.load(O+'mip0.npy'),(1500,int(1500*H/W)),interpolation=cv2.INTER_AREA))
def at(lo,la):
    a,b=ll2t(la,lo,z);return h[int((b-y0)*256),int((a-x0)*256)]
print('profile lon114.35:',[(round(l,2),round(float(at(114.35,l)),1)) for l in np.arange(35.0,34.70,-.02)])
print('old course cross lon115.3:',[(round(l,2),round(float(at(115.3,l)),1)) for l in np.arange(34.95,34.5,-.03)])
