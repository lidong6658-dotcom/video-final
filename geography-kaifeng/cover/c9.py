import sys
src9=open('/home/claude/cover/c8.py').read();src9=src9[:src9.index("if __name__=='__main__' and V=='a'")];exec(src9)
P_='MaShanZheng-Regular.ttf'
def names(f,cut,lab,lx):
    return f
a=np.load('/tmp/abase.npy');a=tall_title(a,P_,1.05,1)
b=compose(1920,1080,img,1.0,.5,-.02,690,42,52,1);b=dark(cool(b,250,470),350,.42)
I=[('开',222,660,126,3),('封',186,850,150,-2),('地',200,1046,120,2),('下',232,1262,150,-3)]
t='为什么叠着六座古城？';zz=[.92,.92,.86,1.14,.92,1.22,1.10,1.02,1.10,.95];z=112;w=[z*.96*q for q in zz];x=960-sum(w)/2
for n,(c,q) in enumerate(zip(t,zz)):I.append((c,z*q,x+w[n]/2+(-8 if c=='？' else 0),314+(-6,6)[n%2],(2,-2)[n%2]));x+=w[n]
b=art(b,I,FD+P_,.55)
cv2.imwrite(O+'kaifeng_cover_3x4.png',a);cv2.imwrite(O+'kaifeng_cover_16x9.png',b)
t_=np.zeros((800,230,3),np.uint8);t_[20:260,25:205]=cv2.resize(a,(180,240),interpolation=cv2.INTER_AREA);t_[300:422,7:223]=cv2.resize(b,(216,122),interpolation=cv2.INTER_AREA)
cv2.imwrite('/tmp/cov.jpg',np.hstack([cv2.resize(a,(600,800),interpolation=cv2.INTER_AREA),cv2.resize(b,(1422,800),interpolation=cv2.INTER_AREA),t_]))
