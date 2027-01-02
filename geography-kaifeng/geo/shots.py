import math
def lerp(a,b,t):return a+(b-a)*t
def ease(t):return t*t*(3-2*t)*.5+t*.5
def path(P,t):
    n=len(P)-1;s=min(int(t*n),n-1);u=t*n-s
    p=[P[max(s-1,0)],P[s],P[s+1],P[min(s+2,n)]]
    return [0.5*(2*b+(c-a)*u+(2*a-5*b+4*c-d)*u*u+(-a+3*b-3*c+d)*u**3) for a,b,c,d in zip(*p)]
def L(la,lo,h,ti,r): return f"<LookAt><longitude>{lo:.7f}</longitude><latitude>{la:.7f}</latitude><altitude>0</altitude><heading>{h:.4f}</heading><tilt>{ti:.4f}</tilt><range>{r:.2f}</range><altitudeMode>relativeToGround</altitudeMode></LookAt>"
def C(la,lo,h,ti,alt): return f"<Camera><longitude>{lo:.7f}</longitude><latitude>{la:.7f}</latitude><altitude>{alt:.2f}</altitude><heading>{h:.4f}</heading><tilt>{ti:.4f}</tilt><roll>0</roll><altitudeMode>absolute</altitudeMode></Camera>"
CI=(34.8015,114.3475);ZQ=(34.7910,114.3446)
YR=[(36.55,110.48,185,110e3),(36.14,110.45,180,90e3),(35.6,110.58,190,90e3),(34.85,110.35,150,100e3),(34.80,111.3,95,100e3),(34.95,112.5,88,95e3),(34.92,113.6,92,95e3),(34.88,114.3,95,80e3)]
def z(a,b,t):return a*(b/a)**t
S={
'E01':(12,lambda t:L(*CI,0,lerp(0,38,ease(t)),z(1.1e7,9500,ease(t)))),
'E02':(12,lambda t:C(lerp(34.780,34.880,t),lerp(114.3465,114.354,t),3,70,lerp(900,700,t))),
'E03':(14,lambda t:(lambda p:L(p[0],p[1],p[2],58,p[3]))(path(YR,t))),
'E04':(10,lambda t:C(34.915,lerp(114.335,114.372,t),180,74,560)),
'E05':(1,lambda t:L(35.18,114.55,0,0,330e3)),
'E06':(1,lambda t:L(34.86,114.60,0,45,62e3)),
'E07':(14,lambda t:L(*CI,lerp(25,205,t),52,8200)),
'E08':(12,lambda t:L(lerp(34.7985,ZQ[0],ease(t)),lerp(114.3465,ZQ[1],ease(t)),lerp(0,-25,ease(t)),lerp(25,48,ease(t)),z(9000,650,ease(t)))),
'E09':(12,lambda t:L(34.8170,114.3646,lerp(-40,140,t),66,900)),
'E11':(16,lambda t:C(lerp(34.8165,34.7915,t),lerp(114.3470,114.3448,t),184,62,480)),
'E12':(10,lambda t:L(lerp(34.922,34.926,t),lerp(112.395,112.362,t),lerp(265,285,t),68,lerp(6500,3600,t))),
'E13':(1,lambda t:L(*CI,0,0,8600)),
'E14':(16,lambda t:L(lerp(ZQ[0],34.86,ease(t)),lerp(ZQ[1],114.36,ease(t)),lerp(-25,0,ease(t)),lerp(52,40,ease(t)),z(600,95e3,ease(t)))),
}
HD='<?xml version="1.0" encoding="UTF-8"?><kml xmlns="http://www.opengis.net/kml/2.2" xmlns:gx="http://www.google.com/kml/ext/2.2"><Document><name>{n}</name>{b}</Document></kml>'
def still(k,t,fn): open(fn,'w').write(HD.format(n=k,b=S[k][1](t)))
def tour(k,fn,dt=.5):
    d,f=S[k];n=int(round(d/dt));b=f'<gx:Tour><name>{k}</name><gx:Playlist>'
    for i in range(n+1): b+=f'<gx:FlyTo><gx:duration>{0.01 if i==0 else dt}</gx:duration><gx:flyToMode>{"bounce" if i==0 else "smooth"}</gx:flyToMode>{f(i/n)}</gx:FlyTo>'
    open(fn,'w').write(HD.format(n=k,b=b+'</gx:Playlist></gx:Tour>'))
