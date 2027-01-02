import sys,subprocess
from shots import *
a,b,o=int(sys.argv[1]),int(sys.argv[2]),sys.argv[3]
p=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','bgr24','-s','1920x1080','-r','30','-i','-','-c:v','libx264','-preset','veryfast','-crf','17','-pix_fmt','yuv420p','-threads','1',o],stdin=subprocess.PIPE)
for i in range(a,b):
    p.stdin.write(frame(i).tobytes())
    if i%100==0:print(i,flush=True)
p.stdin.close();sys.exit(p.wait())
