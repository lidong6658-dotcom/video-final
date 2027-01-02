from tiles import *
from PIL import ImageDraw
def t2ll(x,y,z):
    n=2**z;return math.degrees(math.atan(math.sinh(math.pi*(1-2*y/n)))),x/n*360-180
def prev(lat,lon,z,w,h,out,step):
    m,(x0,y0)=mosaic('esri',z,lat,lon,w,h);d=ImageDraw.Draw(m)
    la0,lo0=t2ll(x0,y0,z);la1,lo1=t2ll(x0+w,y0+h,z)
    import numpy as np
    for lo in np.arange(math.ceil(lo0/step)*step,lo1,step):
        X=(ll2t(la0,lo,z)[0]-x0)*256;d.line([(X,0),(X,m.height)],fill=(255,255,0),width=1);d.text((X+3,3),f'{lo:.3f}',fill=(255,255,0),font_size=22)
    for la in np.arange(math.ceil(la1/step)*step,la0,step):
        Y=(ll2t(la,lo0,z)[1]-y0)*256;d.line([(0,Y),(m.width,Y)],fill=(0,255,255),width=1);d.text((3,Y+3),f'{la:.3f}',fill=(0,255,255),font_size=22)
    m.save(out)
prev(34.800,114.348,15,7,6,'old.jpg',.01)
prev(34.90,114.35,13,6,5,'riv.jpg',.05)
prev(34.93,112.37,13,5,4,'xld.jpg',.02)
for z in (12,13):
    m,_=mosaic('esri',z,34.8,114.35,8*2**(z-12),6*2**(z-12));m.resize((1000,750)).save(f'col{z}.jpg')
W=Image.new('RGB',(2000,1500))
W.paste(Image.open('old.jpg').resize((1000,857)),(0,0));W.paste(Image.open('riv.jpg').resize((900,750)),(1000,0));W.paste(Image.open('xld.jpg').resize((800,640)),(1000,755));W.paste(Image.open('col12.jpg').resize((495,371)),(0,900));W.paste(Image.open('col13.jpg').resize((495,371)),(500,900));W.save('loc.jpg')
