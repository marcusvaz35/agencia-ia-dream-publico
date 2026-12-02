import cv2, json, numpy as np
M='/Users/marcusbrito/.claude/skills/editor-video/assets/models/face_detection_yunet_2023mar.onnx'
cap=cv2.VideoCapture('/Users/marcusbrito/Movies/agencia-palestras/p1/work/prox2.mp4')
det=cv2.FaceDetectorYN.create(M,"",(540,960),0.6,0.3,50)
res=[]
n=0
while True:
    ok,f=cap.read()
    if not ok: break
    t=69.0+n/10.0; n+=1
    if t>136.3: break
    if t<69.6: continue
    _,fs=det.detect(f)
    if fs is not None and len(fs):
        b=max(fs,key=lambda r:r[2]*r[3]); x,y,w,h=b[:4]
        res.append((round(t,2),float((x+w/2)/540),float((y+h/2)/540),float(h/960)))
    else: res.append((round(t,2),None,None,None))
json.dump(res,open('/Users/marcusbrito/Movies/agencia-palestras/p1/work/face.json','w'))
print(len(res),'miss',sum(1 for r in res if r[1] is None))
for r in res[::25]: print(r)
