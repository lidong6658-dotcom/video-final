import sys,os,numpy as np,cv2,math
sys.path[:0]=['/home/claude/geo'];os.chdir('/home/claude/geo')
from tiles import many,ll2t
O='/home/claude/gold/';lo0,lo1,la0,la1,z=102.0,123.5,30.2,41.6,9
x0,y0=ll2t(la1,lo0,z);x1,y1=ll2t(la0,lo1,z);X0,Y0,X1,Y1=int(x0),int(y0),int(x1),int(y1)
if not os.path.exists(O+'raw.npy'):
    L=[(z,x,y) for y in range(Y0,Y1+1) for x in range(X0,X1+1)];M=np.zeros(((Y1-Y0+1)*256,(X1-X0+1)*256),np.float32);miss=0
    for k in range(0,len(L),200):
        for (_,x,y),t in zip(L[k:k+200],many('dem',L[k:k+200])):
            if t is None:miss+=1;continue
            t=t.astype(np.float32);M[(y-Y0)*256:(y-Y0+1)*256,(x-X0)*256:(x-X0+1)*256]=t[...,0]*256+t[...,1]+t[...,2]/256-32768
    a=int((x0-X0)*256),int((y0-Y0)*256),int((x1-X0)*256),int((y1-Y0)*256);print(len(L),'miss',miss);np.save(O+'raw.npy',M[a[1]:a[3],a[0]:a[2]])
d=np.load(O+'raw.npy');H,W=d.shape;print(d.shape,d.min(),d.max())
np.save(O+'m.npy',np.array([x0*256/2-393*128,y0*256/2-189*128,2.,2.]))
s=cv2.medianBlur(d,5);n,lab,st,_=cv2.connectedComponentsWithStats((s<=0.3).astype(np.uint8),connectivity=4)
sea=np.zeros((H,W),bool)
for i in range(1,n):
    if st[i,4]>60000:sea|=lab==i
mm=np.zeros((H,W),np.uint8);cv2.fillPoly(mm,[(np.array([(1130,800),(1190,805),(1216,822),(1232,850),(1244,880),(1252,912),(1262,945),(1200,960),(1140,900)])*6189/1500+[1638.4,0]).astype(np.int32)],1);sea&=mm==0
sea=cv2.morphologyEx(sea.astype(np.uint8),cv2.MORPH_OPEN,np.ones((5,5)))>0;print('sea',sea.mean())
h=np.maximum(d,0);h[sea]=0;h=cv2.GaussianBlur(h,(0,0),.9)
def lerpc(v,X,C):
    o=np.empty(v.shape+(3,),np.float32)
    for a in range(0,v.shape[0],256):
        for k in range(3):o[a:a+256,:,k]=np.interp(v[a:a+256],X,[c[k] for c in C])
    return o
C=lerpc(h,[0,15,60,150,500,1100,1800,3200],[(52,112,98),(62,122,102),(84,136,102),(112,142,96),(146,146,92),(184,158,98),(206,174,112),(226,204,150)])
e=40*np.log1p(h/40);gy,gx=np.gradient(e);k1=np.tanh(-(gx*.8+gy*.9)*.34) # broad sun from upper left
e2=cv2.GaussianBlur(e,(0,0),5);gy,gx=np.gradient(e2);k2=np.tanh(-(gx*.8+gy*.9)*.8)
ao=np.clip((e-cv2.GaussianBlur(e,(0,0),14))/14,-1,1)
r=np.random.RandomState(1);nz=sum(cv2.resize(r.randn(H//q+2,W//q+2).astype(np.float32),(W,H),interpolation=cv2.INTER_CUBIC)*a for q,a in((1,.030),(3,.030),(14,.022),(90,.045)))
k1=-k1;k2=-k2
L=1-.0+(-k1)*-.52+(-k2)*-.34+ao*.26+nz
del k1,k2,e,e2,gx,gy,ao,lab,s,d
ds=cv2.distanceTransform(sea.astype(np.uint8),cv2.DIST_L2,5);dl=cv2.distanceTransform((~sea).astype(np.uint8),cv2.DIST_L2,5);F=lambda *a:np.array(a,np.float32);T=np.empty((H,W,3),np.uint8)
for a in range(0,H,256):
    q=slice(a,a+256);D=ds[q];E=dl[q];se=sea[q][...,None];land=C[q]*np.clip(L[q],.22,1.75)[...,None]*.80
    S=lerpc(D,[0,30,120,400,1200],[(34,118,120),(22,92,104),(14,62,86),(9,38,66),(6,24,48)])*(1+nz[q]*1.6)[...,None]
    for k in range(6):S+=np.exp(-((D-(14+k*17))/1.5)**2)[...,None]*F(96,170,150)*(.42*(1-k/6.5))
    t=np.where(se,S,land);t=t+np.exp(-(E/16)**1.2)[...,None]*(~se)*F(70,54,14)*.9+np.exp(-(D/12)**1.2)[...,None]*se*F(70,62,24)*.8
    c=np.exp(-((D+E-1)/1.7)**2)[...,None];t=t*(1-.9*c)+F(250,214,128)*.9*c;T[q]=np.clip(t,0,255).astype(np.uint8)[...,::-1]
del C,L,ds,dl,nz
zz=(28*np.log1p(h/28)*.145).astype(np.float32);np.save(O+'h.npy',cv2.GaussianBlur(zz,(0,0),1.2))
for k in range(5):np.save(O+f'mip{k}.npy',T);T=np.ascontiguousarray(cv2.resize(T,None,fx=.5,fy=.5,interpolation=cv2.INTER_AREA))
cv2.imwrite('/tmp/g.jpg',cv2.resize(np.load(O+'mip0.npy'),(1500,int(1500*H/W)),interpolation=cv2.INTER_AREA))
