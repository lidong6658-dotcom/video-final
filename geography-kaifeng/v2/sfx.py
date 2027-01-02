import numpy as np,soundfile as sf
from scipy.signal import butter,sosfilt
sr=48000;N=int(361*sr);o=np.zeros((N,2),np.float32);r=np.random.RandomState(1)
def bp(x,a,b):return sosfilt(butter(2,[a,b],'bandpass',fs=sr,output='sos'),x)
def env(n,a,b):e=np.ones(n);k=int(a*sr);m=int(b*sr);e[:k]=np.linspace(0,1,k)**1.5;e[-m:]*=np.linspace(1,0,m)**1.5;return e
def put(x,t,g):
    i=int(t*sr);x=x[:N-i];o[i:i+len(x)]+=x*g if x.ndim==2 else (x*g)[:,None]
def noise(d,lo,hi,mod=.3,sp=.7):
    n=int(d*sr);L=[]
    for c in range(2):
        x=bp(r.randn(n),lo,hi);m=np.interp(np.arange(n),np.linspace(0,n,max(4,int(d*3))),1+mod*r.randn(max(4,int(d*3))));L.append(x*np.clip(m,.2,2))
    y=np.stack(L,1);return y/np.abs(y).std()/6
def water(d,a=1.,b=1.):y=noise(d,70,520)*.9+noise(d,500,2600)*.35;return y*env(len(y),a,b)[:,None]
# clinks on stone
for t in(17.15,17.75):
    n=int(.5*sr);x=np.arange(n)/sr;y=sum(g*np.sin(2*np.pi*f*x)*np.exp(-x*k) for f,g,k in((2130,.5,18),(3370,.35,26),(5210,.2,40),(410,.5,60)))+bp(r.randn(n),1500,7000)*np.exp(-x*90)*.5;put(y*np.minimum(1,x*2000),t,.20)
rain=noise(4.9,1800,9000,.1);put(rain*env(len(rain),.6,1.0)[:,None],27.4,.11)
put(water(2.9,.25,.5),35.0,.30)
put(water(1.9,.3,.8),78.6,.20)
put(water(3.0,.3,1.2),182.6,.20)
put(water(2.6,.3,1.0),235.9,.20)
put(water(2.3,.2,.6),253.7,.30)
put(water(6.4,1.0,1.4),262.5,.28)
put(water(3.6,.8,1.2),274.8,.16)
put(water(3.4,.6,.5),330.9,.24)
sf.write('sfx.wav',o,sr);print(np.abs(o).max())
