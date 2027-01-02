import numpy as np,cv2,math,sys
from numba import njit,prange
from tiles import many,ll2t
sys.path.insert(0,'/home/claude/film')
LO0,LO1,LA0,LA1=112.55,116.45,34.80,36.08
Z=9
def dem(NX=1400,NY=560):
    x0,y0=ll2t(LA1,LO0,Z);x1,y1=ll2t(LA0,LO1,Z);X0,Y0,X1,Y1=int(x0),int(y0),int(x1),int(y1)
    L=[(Z,x,y) for y in range(Y0,Y1+1) for x in range(X0,X1+1)];T=many('dem',L);w=X1-X0+1
    M=np.zeros(((Y1-Y0+1)*256,w*256),np.float32)
    for (z,x,y),t in zip(L,T):
        t=t.astype(np.float32);M[(y-Y0)*256:(y-Y0+1)*256,(x-X0)*256:(x-X0+1)*256]=t[...,0]*256+t[...,1]+t[...,2]/256-32768
    lon=np.linspace(LO0,LO1,NX);lat=np.linspace(LA0,LA1,NY);px=np.array([(ll2t(35,l,Z)[0]-X0)*256 for l in lon],np.float32);py=np.array([(ll2t(a,113,Z)[1]-Y0)*256 for a in lat],np.float32)
    mx,my=np.meshgrid(px,py);return cv2.remap(cv2.GaussianBlur(M,(0,0),1.0),mx,my,cv2.INTER_LINEAR),lon,lat
h,lon,lat=dem()
im=cv2.imread('seq/E05/f-000020.jpg')
mx,my=np.meshgrid((960+(lon-114.55)*91*4.9).astype(np.float32),(540-(lat-35.18)*111*5.25).astype(np.float32))
lonH=np.linspace(LO0,LO1,2800);latH=np.linspace(LA0,LA1,1120)
mx,my=np.meshgrid((960+(lonH-114.55)*91*4.9).astype(np.float32),(540-(latH-35.18)*111*5.25).astype(np.float32))
tex=cv2.remap(im,mx,my,cv2.INTER_CUBIC).astype(np.float32)
tex=255*(tex/255)**.72
SX,SY=(LO1-LO0)*91,(LA1-LA0)*111;EX=11/1000.
hz=np.maximum(h,0)*EX
print('h',h.min(),h.max(),'kaifeng',h[2,int((114.35-LO0)/(LO1-LO0)*1400)])
gy,gx=np.gradient(hz,SY/hz.shape[0],SX/hz.shape[1])
D=46.
sand=cv2.imread('/home/claude/mat/i/D01_sand.png')[...,:3].astype(np.float32)
@njit(parallel=True,fastmath=True)
def render(W,H,cam,f,r,u,fov,hz,gx,gy,tex,sand,SX,SY,D,prof):
    out=np.zeros((H,W,3),np.float32);ny,nx=hz.shape;ty,tx=tex.shape[:2]
    for j in prange(H):
        for i in range(W):
            a=(i-W/2)/(W/2)*fov;b=-(j-H/2)/(W/2)*fov
            dx=f[0]+a*r[0]+b*u[0];dy=f[1]+a*r[1]+b*u[1];dz=f[2]+a*r[2]+b*u[2]
            t0=0.;t1=1e9;face=-1
            for k in range(3):
                o=cam[k];d=(dx,dy,dz)[k];lo=(0.,0.,-D)[k];hi=(SX,SY,45.)[k]
                if abs(d)<1e-9:continue
                p=(lo-o)/d;q=(hi-o)/d
                if p>q:p,q=q,p
                if p>t0:t0=p;face=k
                if q<t1:t1=q
            v=j/H;bg=(222-46*v,216-38*v,206-30*v)
            if t0>=t1:
                out[j,i,0]=bg[0];out[j,i,1]=bg[1];out[j,i,2]=bg[2];continue
            t=t0+1e-4;x=cam[0]+t*dx;y=cam[1]+t*dy;z=cam[2]+t*dz;hit=0
            ix=min(nx-1,max(0,int(x/SX*nx)));iy=min(ny-1,max(0,int(y/SY*ny)))
            if z<hz[iy,ix]:hit=2
            else:
                st=.35
                while t<t1:
                    t+=st;x=cam[0]+t*dx;y=cam[1]+t*dy;z=cam[2]+t*dz
                    if x<0 or y<0 or x>=SX or y>=SY:break
                    fx=x/SX*nx-.5;fy=y/SY*ny-.5;ix=min(nx-2,max(0,int(fx)));iy=min(ny-2,max(0,int(fy)));ax=fx-ix;ay=fy-iy
                    hh=(hz[iy,ix]*(1-ax)+hz[iy,ix+1]*ax)*(1-ay)+(hz[iy+1,ix]*(1-ax)+hz[iy+1,ix+1]*ax)*ay
                    if z<hh:
                        if st<.02:hit=1;break
                        t-=st;st*=.25
            if hit==0:
                out[j,i,0]=bg[0];out[j,i,1]=bg[1];out[j,i,2]=bg[2]
            elif hit==1:
                fx=min(tx-2.,max(0.,x/SX*tx-.5));fy=min(ty-2.,max(0.,y/SY*ty-.5));p=int(fx);q=int(fy);ax=fx-p;ay=fy-q
                n1=-gx[iy,ix]*1.0;n2=-gy[iy,ix]*1.0;l=(n1*-.55+n2*.45+.70)/math.sqrt(n1*n1+n2*n2+1);l=max(.5,l)*1.5
                for c in range(3):
                    out[j,i,c]=min(255.,((tex[q,p,c]*(1-ax)+tex[q,p+1,c]*ax)*(1-ay)+(tex[q+1,p,c]*(1-ax)+tex[q+1,p+1,c]*ax)*ay)*l)
            else:
                # strata: depth below surface; prof[0]=silt thickness, prof[1]=older sediments thickness (display units)
                s=(x if face!=0 else 0.)/SX;top=hz[iy,ix];d=top-z;k=min(prof.shape[1]-1,int(s*(prof.shape[1]-1)));w=.35*math.sin(x*.09)+.2*math.sin(x*.23+z)
                sh=1. if face==1 else .8
                a1=prof[0,k]+w;a2=a1+prof[1,k]+2*w;sy=int(((d*26)%1000));sxx=int((x*9)%1600)
                if d<.35:c0,c1,c2=40.,62.,70.
                elif d<a1:
                    c0=sand[sy,sxx,0];c1=sand[sy,sxx,1];c2=sand[sy,sxx,2];c0=c0*1.02;c1=c1*1.05;c2=c2*1.05
                elif d<a2:
                    q=.9+.1*math.sin((d-a1)*3.1+w*3);c0=88*q;c1=126*q;c2=158*q
                    if (d-a1)%2.6<.22:c0*=.72;c1*=.72;c2*=.72
                else:
                    q=.88+.12*math.sin(x*.5+z*1.7)*math.sin(x*.21-z*.9);c0=112*q;c1=104*q;c2=100*q
                    if abs(math.sin(x*.16+z*.55))<.03:c0*=.7;c1*=.7;c2*=.7
                if abs(d-a1)<.12 or abs(d-a2)<.14:c0,c1,c2=235.,240.,245.
                out[j,i,0]=c0*sh;out[j,i,1]=c1*sh;out[j,i,2]=c2*sh
    return out
s=np.linspace(0,1,600);ap=(113.45-LO0)/(LO1-LO0)
ss_=lambda x,a,b:np.clip((x-a)/(b-a),0,1)**2*(3-2*np.clip((x-a)/(b-a),0,1))
prof=np.stack([.2+9.5*ss_(s,ap-.10,ap+.20)-2.0*ss_(s,.6,1),.3+19*ss_(s,ap-.05,ap+.35)])
def shot(cam,tgt,fov,W=1920,H=1080,sc=2):
    cam=np.array(cam,float);f=np.array(tgt,float)-cam;f/=np.linalg.norm(f);r=np.cross(f,[0,0,1.]);r/=np.linalg.norm(r);u=np.cross(r,f)
    o=render(W*sc,H*sc,cam,f,r,u,fov,hz.astype(np.float64),gx,gy,tex,sand,SX,SY,D,prof);o=cv2.resize(o,(W,H),interpolation=cv2.INTER_AREA)
    def P(p):
        d=np.array(p,float)-cam;w=d@f;return (W/2+(d@r)/w/fov*W/2,H/2-(d@u)/w/fov*W/2)
    return np.clip(o,0,255).astype(np.uint8),P
if __name__=='__main__':
    from lib import text,over,ctext,CREAM,GOLD,INK,SANS
    f,P=shot((SX*.36,-215,112),(SX*.485,20,-9),.72)
    hs=lambda lo,la:hz[min(559,max(0,int((la-LA0)/(LA1-LA0)*560))),int((lo-LO0)/(LO1-LO0)*1400)]
    pt=lambda lo,la:P(((lo-LO0)*91,(la-LA0)*111,hs(lo,la)))
    for n,lo,la,dy in(('开封',114.35,34.81,130),('郑州',113.65,34.81,130),('黄河',115.08,35.31,110),('太行山',113.45,35.62,100)):
        x,y=pt(lo,la);cv2.line(f,(int(x),int(y)),(int(x),int(y-dy)),(255,255,255),3,cv2.LINE_AA);cv2.circle(f,(int(x),int(y)),8,(60,80,235),-1,cv2.LINE_AA);ctext(f,n,x,y-dy-34,52,col=CREAM,stroke=6,sc=INK)
    for t,x,z in(('黄河泥沙',.62,-3.6),('更早的河湖沉积',.62,-17),('基岩',.17,-24)):
        X,Y=P((SX*x,0,z));ctext(f,t,X,Y,46,col=(255,250,235),fnt=SANS,stroke=5,sc=INK)
    over(f,text('地表：谷歌地球影像 + 真实高程（垂直放大 11 倍）　　地层：示意，厚度未按比例',28,(240,240,235),SANS,stroke=4,sc=INK),40,1020)
    cv2.imwrite('block.jpg',f,[1,93])
