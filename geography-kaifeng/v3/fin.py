import cv2,subprocess,glob,numpy as np
B=[(0,800,'p00000'),(800,1878,'p00800')]+[(a,min(a+560,10830),'q%05d'%a) for a in range(1878,9718,560)]+[(9718,9998,'q09718'),(9998,10278,'q09998'),(10278,10830,'q10278')];P=[(5005,5095,'q05005'),(5755,5850,'q05755'),(5850,5946,'q05850')]
p=subprocess.Popen('ffmpeg -y -loglevel error -f rawvideo -pix_fmt bgr24 -s 1920x1080 -r 30 -i - -c:v libx264 -preset medium -b:v 7600k -maxrate 15M -bufsize 30M -pix_fmt yuv420p v.mp4'.split(),stdin=subprocess.PIPE)
pc={};n=0;bad=0
for a,b,f in B:
    c=cv2.VideoCapture(f+'.mp4')
    for i in range(a,b):
        ok,x=c.read()
        if not ok:bad=1;x=last
        for q,r,g in P:
            if q<=i<r:
                if g not in pc:pc[g]=cv2.VideoCapture(g+'.mp4')
                ok,y=pc[g].read();x=y if ok else x
        last=x;p.stdin.write(x.tobytes());n+=1
p.stdin.close();print(n,'bad',bad,p.wait())
