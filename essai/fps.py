import cv2,sys,numpy as np
c=cv2.VideoCapture(sys.argv[1]); p=None; ch=[]; 
while True:
    ok,f=c.read()
    if not ok: break
    t=c.get(cv2.CAP_PROP_POS_MSEC)/1000; g=f[60:760,10:1200].astype(np.int16)[::3,::3]
    if p is not None:
        d=(np.abs(g-p)>24).any(2).mean()
        if d>.0008: ch.append(t)
    p=g
ch=np.array(ch)
for a in range(0,124,2): print(a,'s :',int(((ch>=a)&(ch<a+2)).sum())/2,'img/s',end=' | ')
print()
