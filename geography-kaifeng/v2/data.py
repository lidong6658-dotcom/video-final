import sys,os,numpy as np,cv2,math
sys.path[:0]=['/home/claude/geo'];os.chdir('/home/claude/geo')
from tiles import many,ll2t
SETS={'wide':(68,142,8,57,7,6,.0),'loess':(109.72,110.62,36.78,37.45,13,12,.0),'tao':(112.1,115.1,34.15,35.75,11,10,1.),'kf':(113.85,115.15,34.42,35.28,13,10,3.)}
O='/home/claude/v2/maps/';os.makedirs(O,exist_ok=True)
def grid(src,z,b):
    lo0,lo1,la0,la1=b;x0,y0=ll2t(la1,lo0,z);x1,y1=ll2t(la0,lo1,z);X0,Y0,X1,Y1=int(x0),int(y0),int(x1),int(y1)
    L=[(z,x,y) for y in range(Y0,Y1+1) for x in range(X0,X1+1)];M=np.zeros(((Y1-Y0+1)*256,(X1-X0+1)*256,3),np.uint8);miss=0
    for k in range(0,len(L),400):
        for (zz,x,y),t in zip(L[k:k+400],many(src,L[k:k+400])):
            if t is None:miss+=1;continue
            M[(y-Y0)*256:(y-Y0+1)*256,(x-X0)*256:(x-X0+1)*256]=t
    print(src,z,len(L),'miss',miss,flush=True);a=int((x0-X0)*256),int((y0-Y0)*256),int((x1-X0)*256),int((y1-Y0)*256)
    return M[a[1]:a[3],a[0]:a[2]]
for k in (sys.argv[1:] or SETS):
    *b,zt,zd,sg=SETS[k];t=grid('esri',zt,b)[...,::-1];d=grid('dem',zd,b).astype(np.float32);h=d[...,0]*256+d[...,1]+d[...,2]/256-32768
    h=np.maximum(h,0);h=cv2.medianBlur(h,5) if sg else h;h=cv2.GaussianBlur(h,(0,0),max(sg,.8));np.save(O+k+'_t.npy',t);np.save(O+k+'_h.npy',h)
    x0,y0=ll2t(b[3],b[0],8);x1,_=ll2t(b[3],b[1],8);np.save(O+k+'_m.npy',np.array([x0*256-393*128,y0*256-189*128,t.shape[1]/((x1-x0)*256),h.shape[1]/((x1-x0)*256)]))
    print(k,t.shape,h.shape,h.min(),h.max());s=900/t.shape[1];cv2.imwrite('/tmp/m_'+k+'.jpg',cv2.resize(t,None,fx=s,fy=s,interpolation=cv2.INTER_AREA))
