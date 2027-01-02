import numpy as np,soundfile as sf
s=open('/home/claude/v2/sfx.py').read();exec(s[:s.index('# clinks')])
s=open('sfx.py').read();i=s.index('# underground');exec(s[i:s.index("sf.write")])
W_=lambda t,d,g,a=.4,b=.8:put(water(d,a,b),t,g)
def rum(t,d,g):y=noise(d,35,260,.25);put(y*env(len(y),.25,.35)[:,None],t,g)
W_(62.6,2.9,.14);W_(79.1,1.8,.12);rum(122.2,1.5,.16)
for t in(127.0,130.6):rum(t,1.4,.14)
for t in(137.4,139.8,142.0,144.65,151.1,154.75):rum(t,.75,.20)
W_(180.4,3.9,.24);W_(189.6,2.5,.15)
# ramming earth on the levee
for t in(202.9,204.3,205.5):
    n=int(.5*sr);x=np.arange(n)/sr;put((np.sin(2*np.pi*58*x)*np.exp(-x*13)+bp(r.randn(n),80,500)*np.exp(-x*22)*.6)*np.minimum(1,x*900),t,.26)
W_(211.8,2.0,.10);rn=noise(4.6,1800,9000,.1);put(rn*env(len(rn),.5,1.4)[:,None],221.5,.08)
W_(234.1,2.6,.18);W_(252.65,3.0,.30,.15,.5);W_(261.0,2.9,.30,.2,.3);W_(263.8,2.5,.34,.1,.6);W_(266.2,2.9,.10)
W_(301.5,6.0,.12,.5,1.)
st=noise(2.6,250,2200,.6);put(st*env(len(st),.5,.5)[:,None],308.95,.10)
for t in(311.9,312.45,313.0,313.9,314.45):
    n=int(.18*sr);x=np.arange(n)/sr;put((np.sin(2*np.pi*640*x)*.5+np.sin(2*np.pi*1180*x)*.3+bp(r.randn(n),700,5000)*.5)*np.exp(-x*42)*np.minimum(1,x*3000),t,.09)
rum(317.3,.9,.16);W_(336.8,3.6,.12)
rn=noise(2.8,1600,9000,.1);put(rn*env(len(rn),.4,.6)[:,None],345.5,.06)
sf.write('sfx2.wav',o,sr);print(np.abs(o).max())
