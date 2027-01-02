import os,math,requests,io,numpy as np
from concurrent.futures import ThreadPoolExecutor
from PIL import Image
S=requests.Session();S.mount('https://',requests.adapters.HTTPAdapter(pool_maxsize=32,max_retries=4))
SRC={'esri':"https://server.arcgisonline.com/ArcGIS/rest/services/World_Imagery/MapServer/tile/{z}/{y}/{x}",
's2':"https://tiles.maps.eox.at/wmts/1.0.0/s2cloudless_3857/default/g/{z}/{y}/{x}.jpg",
'dem':"https://s3.amazonaws.com/elevation-tiles-prod/terrarium/{z}/{x}/{y}.png"}
def ll2t(lat,lon,z):
    n=2**z;return (lon+180)/360*n,(1-math.asinh(math.tan(math.radians(lat)))/math.pi)/2*n
def get(src,z,x,y):
    p=f'cache/{src}/{z}/{x}_{y}.png'
    if not os.path.exists(p):
        os.makedirs(os.path.dirname(p),exist_ok=True)
        r=S.get(SRC[src].format(z=z,x=x,y=y),timeout=40)
        if r.status_code!=200: return None
        open(p,'wb').write(r.content)
    try: return np.array(Image.open(p).convert('RGB'))
    except Exception: os.remove(p); return None
def many(src,L):
    with ThreadPoolExecutor(20) as e: return list(e.map(lambda t:get(src,*t),L))
def mosaic(src,z,lat,lon,w,h):
    cx,cy=ll2t(lat,lon,z);x0=int(cx-w/2);y0=int(cy-h/2)
    L=[(z,x0+i,y0+j) for j in range(h) for i in range(w)]
    T=many(src,L);M=np.zeros((h*256,w*256,3),np.uint8)
    for (z,x,y),t in zip(L,T):
        if t is not None: M[(y-y0)*256:(y-y0+1)*256,(x-x0)*256:(x-x0+1)*256]=t
    return Image.fromarray(M),(x0,y0)
