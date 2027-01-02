import re,numpy as np,soundfile as sf
s=open('/home/claude/v2/sfx.py').read();exec(s[:s.index('# clinks')])
# underground rush, street, river wind, then the storm, falls and gorge
y=noise(1.5,60,900,.2);put(y*env(len(y),.5,.5)[:,None],5.05,.16)
st=noise(1.3,250,2200,.6);put(st*env(len(st),.25,.35)[:,None],7.1,.10)
for t,f in((7.35,1900),(7.72,2300)):
    n=int(.25*sr);x=np.arange(n)/sr;put(np.sin(2*np.pi*f*x)*np.exp(-x*22)*np.minimum(1,x*3000),t,.035)
put(water(2.1,.3,.5),10.1,.20)
rain=noise(6.9,1600,9000,.1);put(rain*env(len(rain),.6,1.0)[:,None],25.4,.13);put(water(6.0,1.5,1.0),26.2,.12)
n=int(3*sr);x=np.arange(n)/sr;th=bp(r.randn(n),28,130)*np.exp(-x*1.2)*np.minimum(1,x*7)*(1+.6*np.sin(2*np.pi*2.3*x));put(th/np.abs(th).max(),27.1,.30)
put(water(2.8,.2,.4),35.0,.30);put(water(3.0,.5,.9),44.9,.12)
sf.write('sfx.wav',o[:int(64*sr)],sr)
