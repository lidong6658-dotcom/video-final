import onnxruntime as o,cv2,numpy as np,sys
s=o.InferenceSession('da.onnx');i=s.get_inputs()[0];print(i.name,i.shape)
I='/home/claude/mat/i/'
for n in ('C03_city_inside','C04_mudplain','C01_daliang','C06_village_sand'):
    a=cv2.imread(I+n+'.png')[...,:3];h,w=a.shape[:2];W,H=(i.shape[3] if isinstance(i.shape[3],int) else 924),(i.shape[2] if isinstance(i.shape[2],int) else 518)
    x=cv2.resize(a,(W,H),interpolation=cv2.INTER_AREA)[...,::-1].astype(np.float32)/255;x=((x-[.485,.456,.406])/[.229,.224,.225]).transpose(2,0,1)[None].astype(np.float32);d=s.run(None,{i.name:x})[0].squeeze();d=(d-d.min())/(d.max()-d.min());np.save(n+'.npy',cv2.resize(d,(w,h),interpolation=cv2.INTER_CUBIC));print(n,a.shape)
    cv2.imwrite(n+'_v.jpg',np.hstack([cv2.resize(a,(800,450)),cv2.applyColorMap((cv2.resize(d,(800,450))*255).clip(0,255).astype(np.uint8),cv2.COLORMAP_INFERNO)]))
