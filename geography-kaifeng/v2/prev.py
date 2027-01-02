import sys,traceback,time
from film2 import *
o=[]
for x in sys.argv[2:]:
    t=float(x)
    try:a=time.time();f=frame(int(t*30));print(t,round(time.time()-a,2),end=' | ',flush=True)
    except Exception:traceback.print_exc();print('ERR',t);f=np.zeros((H,W,3),np.uint8)
    f=cv2.resize(f,(640,360),interpolation=cv2.INTER_AREA);cv2.putText(f,x,(6,18),0,.55,(0,255,255),1);o.append(f)
while len(o)%3:o.append(np.zeros_like(o[0]))
cv2.imwrite(sys.argv[1],np.vstack([np.hstack(o[i:i+3]) for i in range(0,len(o),3)]))
