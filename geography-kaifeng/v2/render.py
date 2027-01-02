import sys,subprocess
from film2 import *
k=int(sys.argv[1]);a=k*570;b=min(a+570,10830)
p=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','bgr24','-s','1920x1080','-r','30','-i','-','-c:v','libx264','-preset','veryfast','-crf','16','-pix_fmt','yuv420p','-threads','1',f'out/{k:02d}.mp4'],stdin=subprocess.PIPE)
for i in range(a,b):p.stdin.write(frame(i).tobytes())
p.stdin.close();sys.exit(p.wait())
