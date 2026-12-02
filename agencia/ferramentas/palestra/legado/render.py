import json, numpy as np, subprocess, cv2, sys, math, time
sys.path.insert(0,'/Users/marcusbrito/Movies/agencia-palestras/p1/work')
import gfx
SRC='/Users/marcusbrito/Downloads/A001_11101447_F684.mov'
BASE='/Users/marcusbrito/Movies/agencia-palestras/p1/work/'
W=json.load(open('/Users/marcusbrito/Movies/agencia-palestras/p1/edit/transcripts/proxy.json'))['words']
P=json.load(open(BASE+'pieces.json'))
FPS=30
# fix first cut: split piece 1 not needed (shots handle). frames
out0=0; 
for p in P:
    p['n']=max(1,round((p['e']-p['s'])*FPS)); p['f0']=out0; out0+=p['n']
TAIL=int(0.45*FPS)  # extra tail frames after last piece
NTOT=out0+TAIL
def wf(i,lead=0.03):
    for p in P:
        if i in p['words']:
            t=max(0,W[i]['start']-lead-p['s']); return p['f0']+int(round(t*FPS))
    raise Exception(i)
SHOTS=[(166,1.0,1.10),(175,1.30,1.30),(184,1.0,1.08),(190,1.22,1.22),(204,1.0,1.10),(212,1.35,1.35),(224,1.15,1.28),(238,1.0,1.12),(253,1.40,1.40),(263,1.30,1.30),(300,1.0,1.0),(309,1.0,1.15),(326,1.30,1.30),(340,1.35,1.55)]
FLASH_BEFORE={175,190,238,300,309}
shots=[]
for k,(i,z0,z1) in enumerate(SHOTS):
    f0=wf(i) if k>0 else 0
    shots.append([f0,None,z0,z1,i])
for k in range(len(shots)): shots[k][1]=shots[k+1][0] if k+1<len(shots) else NTOT
flash_frames=set(); 
for s in shots:
    if s[4] in FLASH_BEFORE:
        for j in range(3): flash_frames.add(s[0]-3+j)
for j in range(3): flash_frames.add(NTOT-3+j)
FL={}
for f in flash_frames:
    pass
def flash_amt(f):
    # 3-frame ramp toward peak at last frame
    for g in flash_frames:
        pass
    return None
ramp={}
for s in shots:
    if s[4] in FLASH_BEFORE:
        for j,a in enumerate((0.30,0.62,0.92)): ramp[s[0]-3+j]=a
for j,a in enumerate((0.30,0.62,0.92)): ramp[NTOT-3+j]=a
white_flash={shots[[s[4] for s in shots].index(309)][0]}
# cards
cA0=wf(193,0.05); cA1=[p for p in P if 203 in p['words']][0]; cA1=cA1['f0']+cA1['n']
cB0=wf(300,0.03); cB1=[p for p in P if 308 in p['words']][0]; cB1=cB1['f0']+cB1['n']
revA=dict(l2=wf(196),l3=wf(201))
revB=[wf(300),wf(302),wf(304),wf(306)]
head_end=shots[1][0]
HEAD,hb,hs,hl=gfx.headline_layer('Divida a riqueza por igual. Em 7 anos, cada um volta ao seu lugar.')
print('headline box',hb,'size',hs,'lines',hl)
head=np.asarray(HEAD).copy()
# legend phrases
toks=[] # (word idx, out frame, text)
for p in P:
    for i in p['words']:
        t=W[i]['text']
        if t=='R$': pass
        toks.append((i,p['f0']+int(round(max(0,W[i]['start']-0.02-p['s'])*FPS)),t,p))
# merge 'R$' + '27' + 'mil?' not merged; fine. group phrases
phr=[];cur=[]
for tk in toks:
    if cur and (cur[-1][3] is not tk[3] and False): pass
    cur.append(tk)
    last=tk[2][-1] in ',.?!'
    if len(cur)>=4 or last or tk is toks[-1]: phr.append(cur);cur=[]
if cur: phr.append(cur)
# frame -> (phrase, k)
leg={}
for pi,ph in enumerate(phr):
    for k in range(len(ph)):
        a=ph[k][1]; b=ph[k+1][1] if k+1<len(ph) else (phr[pi+1][0][1] if pi+1<len(phr) else ph[k][3]['f0']+ph[k][3]['n'])
        b=min(b,ph[k][3]['f0']+ph[k][3]['n']+4) if k+1==len(ph) else b
        for f in range(a,b): leg[f]=(pi,k)
face=json.load(open(BASE+'face.json'))
ts=np.array([r[0] for r in face]); ok=[r[1] is not None for r in face]
def interp(idx):
    pts=[(r[0],r[idx]) for r in face if r[idx] is not None]
    pt=np.array([p[0] for p in pts]); pv=np.array([p[1] for p in pts])
    out=[]
    for t in ts:
        w=np.exp(-0.5*((pt-t)/0.45)**2)+1e-6
        out.append((w*pv).sum()/w.sum())
    return np.array(out)
CX=interp(1);CY=interp(2)*0.5625
def ease(u): return 0.5-0.5*math.cos(math.pi*min(1,max(0,u)))
vig=np.ones((1920,1080),np.float32)
yy,xx=np.mgrid[0:1920,0:1080]; r=np.sqrt(((xx-540)/540)**2+((yy-900)/1000)**2); vig=(1-0.30*np.clip(r-0.55,0,1)**1.4).astype(np.float32)[...,None]
def grade(img):
    x=img.astype(np.float32)/255
    x=np.clip(x*1.12,0,1)**0.90
    x=x*vig
    x[...,2]*=0.96; x[...,0]*=1.04   # BGR: warm
    return (np.clip(x,0,1)*255).astype(np.uint8)
def alpha_over(img,layer,y0=0):
    a=layer[...,3:4].astype(np.float32)/255; rgb=layer[...,2::-1].astype(np.float32) if layer.shape[2]==4 else None
    return (img.astype(np.float32)*(1-a)+rgb*a).astype(np.uint8)
enc=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','bgr24','-s','1080x1920','-r','30','-i','-','-c:v','libx264','-preset','medium','-crf','16','-pix_fmt','yuv420p','-r','30',BASE+'video.mp4'],stdin=subprocess.PIPE)
t0=time.time(); fo=0
def shot_of(f):
    for s in shots:
        if s[0]<=f<s[1]: return s
sheet=json.load(open(BASE+'pieces.json'))
srcf=lambda p,k:p['s']+k/FPS
allp=P+[dict(s=P[-1]['e'],e=P[-1]['e']+TAIL/FPS,n=TAIL,f0=out0,words=[],tail=True)]
for p in allp:
    cmd=['ffmpeg','-v','error','-hwaccel','videotoolbox','-ss',f"{p['s']:.4f}",'-i',SRC,'-t',f"{p['n']/FPS+0.2:.3f}",'-vf','fps=30','-frames:v',str(p['n']),'-f','rawvideo','-pix_fmt','bgr24','-']
    pr=subprocess.Popen(cmd,stdout=subprocess.PIPE)
    for k in range(p['n']):
        buf=pr.stdout.read(2160*3840*3)
        if len(buf)<2160*3840*3: 
            if k==0: raise Exception('no frames')
            frame=last
        else: frame=np.frombuffer(buf,np.uint8).reshape(3840,2160,3); last=frame
        f=p['f0']+k
        s=shot_of(f); u=(f-s[0])/max(1,s[1]-s[0]-1); z=s[2]+(s[3]-s[2])*ease(u)
        ts_=srcf(p,k); cx=float(np.interp(ts_,ts,CX))*2160; cy=float(np.interp(ts_,ts,CY))*3840
        ch=3840/z; cw=ch*9/16
        x0=min(max(cx-cw/2,0),2160-cw); y0=min(max(cy-0.30*ch,0),3840-ch) if z>1.01 else 0
        x0=int(x0);y0=int(y0);cwi=int(cw);chi=int(ch)
        crop=frame[y0:y0+chi,x0:x0+cwi]
        img=cv2.resize(crop,(1080,1920),interpolation=cv2.INTER_AREA)
        img=grade(img)
        card=None
        if cA0<=f<cA1:
            card=gfx.cardA((f-cA0)/FPS,dict(l2=f>=revA['l2'],l3=f>=revA['l3']))
        elif cB0<=f<cB1:
            n=sum(1 for r_ in revB if f>=r_); card=gfx.cardB(n)
        if card is not None: img=card
        else:
            if f in leg and not p.get('tail'):
                pi,kk=leg[f]; tk=[t[2] for t in phr[pi][:kk+1]]
                img=alpha_over(img,gfx.legend_layer(tk))
        if f<head_end: img=alpha_over(img,head)
        if f in ramp:
            a=ramp[f]; col=np.array([255,255,255] if (f+3-int(0)) in [] else [140,200,255],np.float32) # BGR warm
            if any(abs(f-(w0-1))<=2 for w0 in white_flash): col=np.array([255,255,255],np.float32)
            img=(img.astype(np.float32)*(1-a)+col*a).astype(np.uint8)
        enc.stdin.write(img.tobytes()); fo+=1
    pr.stdout.close(); pr.wait()
    print('piece',p['f0'],p['n'],round(time.time()-t0,1),flush=True)
enc.stdin.close(); enc.wait()
json.dump(dict(frames=fo,NTOT=NTOT,shots=shots,ramp={str(k):v for k,v in ramp.items()},cA=(cA0,cA1),cB=(cB0,cB1),head_end=head_end,pieces=[{k:v for k,v in p.items()} for p in P]),open(BASE+'tl.json','w'))
print('done',fo)
