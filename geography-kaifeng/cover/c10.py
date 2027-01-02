import sys
src9=open('/home/claude/cover/c8.py').read();src9=src9[:src9.index("if __name__=='__main__' and V=='a'")];src9=src9.replace("g=g.rotate(t,","g=six(z) if c=='六' and 'Lubri' in path else g;g=g.rotate(t,")
def six(z):
    "a clear 六 in the weight and rounded ends of the face"
    k=4;n=int(z*2.2);g=Image.new('L',(n*k,n*k));d=ImageDraw.Draw(g);c=z*1.1*k;w=z*.094*k
    def st(P):
        P=[(c+x*z*k,c+y*z*k) for x,y in P];d.line(P,fill=255,width=int(w),joint='curve')
        for x,y in P:d.ellipse((x-w/2,y-w/2,x+w/2,y+w/2),fill=255)
    st([(0,-.415),(0,-.235)]);st([(-.295,-.165),(.295,-.165)]);b=[(-.125,.02),(-.13,.20),(-.155,.31),(-.205,.38),(-.29,.415)];st(b);st([(-x,y) for x,y in b]);return g.resize((n,n),Image.LANCZOS)
exec(src9)
P_=FD+'WDXLLubrifontSC-Regular.ttf';GOLD='六座古城'
def two(f,rows,wear=.30):
    "rows: (text, size, step, centre x, centre y)"
    H_,W_=f.shape[:2];W1=[];Y1=[]
    for t,z,st,cx,cy in rows:
        x=cx-st*(len(t)-1)/2+(st*.16 if t[-1]=='？' else 0)
        for c in t:(Y1 if c in GOLD and len(t)>4 else W1).append((c,z,x,cy,0));x+=st
    f=art(f,W1,P_,wear);g=art(np.zeros_like(f)+0,Y1,P_,wear);m=(g.max(2)/255.)[...,None]  # gold letters
    A=np.clip(m*1.03,0,1);S=np.clip(cv2.GaussianBlur(np.roll(A[...,0],(6,2),(0,1)),(0,0),5)*1.5+cv2.GaussianBlur(A[...,0],(0,0),26)*1.1,0,1)*.85;y=np.arange(H_)[:,None,None];z=rows[1][1];k=np.clip((y-(rows[1][4]-z*.45))/(z*.9),0,1);c=np.array([96,228,255])*(1-k)+np.array([20,176,255])*k;f=f*(1-S[...,None]);return (f*(1-A)+c*A).clip(0,255).astype(np.uint8)
a=two(np.load('/tmp/abase.npy'),[('开封地下',312,318,720,212),('为什么叠着六座古城？',146,134,720,474)])
b=compose(1920,1080,img,1.0,.5,-.02,690,42,52,1);b=dark(cool(b,250,470),350,.42)
b=two(b,[('开封地下',212,232,960,128),('为什么叠着六座古城？',132,128,960,310)])
cv2.imwrite(O+'kaifeng_cover_3x4.png',a);cv2.imwrite(O+'kaifeng_cover_16x9.png',b)
t_=np.zeros((800,230,3),np.uint8);t_[20:260,25:205]=cv2.resize(a,(180,240),interpolation=cv2.INTER_AREA);t_[300:422,7:223]=cv2.resize(b,(216,122),interpolation=cv2.INTER_AREA)
cv2.imwrite('/tmp/cov.jpg',np.hstack([cv2.resize(a,(600,800),interpolation=cv2.INTER_AREA),cv2.resize(b,(1422,800),interpolation=cv2.INTER_AREA),t_]))
