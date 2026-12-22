pip -q install opencv-contrib-python-headless; cat > /tmp/h.py <<'P'
import cv2,glob,os,numpy as np
for f in sorted(glob.glob(os.path.expanduser('~/assets/hdri/*.hdr'))):
    i=cv2.imread(f,-1); h,w=i.shape[:2]; l=i.mean(2); y,x=np.unravel_index(l.argmax(),l.shape); n=os.path.basename(f)[:-4]; print(n,i.shape,'max',l.max(),'nan',np.isnan(i).sum(),'sun az(blender)',round(-(x/w-.5)*360-0,1),'el',round(90-y/h*180,1)); t=cv2.resize(i,(768,384),interpolation=cv2.INTER_AREA)[:215]; cv2.imwrite(f'/tmp/pub/{n}.jpg',(np.clip(t/(t+.7)*1.4,0,1)**(1/2.2)*255))
P
python /tmp/h.py
