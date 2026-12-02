import json, numpy as np, subprocess, cv2, sys, math, time
sys.path.insert(0,'/Users/marcusbrito/Movies/agencia-palestras/p1/work')
import gfx, gfx2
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
def pc(i): return [p for p in P if i in p['words']][0]
def tw(i,p): return max(0.0,W[i]['start']-p['s'])
pA=pc(190); cA0=pA['f0']; cA1=pA['f0']+pA['n']
TA=dict(lab=0.05,l1=tw(193,pA)-0.05,fill=tw(193,pA)+0.05,l2=tw(198,pA)-0.05)
pB=pc(300); cB0=pB['f0']; cB1=[p for p in P if 308 in p['words']][0]; cB1=cB1['f0']+cB1['n']
TB=dict(lab=0.05,l1=0.05,l2=W[303]['start']-W[300]['start']+0.0-0.05+0.0,eq=W[305]['start']-W[300]['start']-0.1,lit=W[307]['start']-W[300]['start']-0.05)
head_end=shots[1][0]
HEAD,hb,hs,hl=gfx.headline_layer('Divida a riqueza por igual. Em 7 anos, cada um volta ao seu lugar.')
print('headline box',hb,'size',hs,'lines',hl)
head=np.asarray(HEAD).copy()
toks=[]
for p in P:
    for i in p['words']:
        toks.append((i,p['f0']+int(round(max(0,W[i]['start']-0.03-p['s'])*FPS)),W[i]['text'],p))
chunks=[];cur=[]
for tk in toks:
    cur.append(tk)
    if len(cur)>=4 or tk[2][-1] in ',.?!' or tk is toks[-1]: chunks.append(cur);cur=[]
if cur: chunks.append(cur)
leg={}
for ci,ch in enumerate(chunks):
    a_=ch[0][1]; b_=chunks[ci+1][0][1] if ci+1<len(chunks) else ch[-1][3]['f0']+ch[-1][3]['n']
    for f in range(a_,b_): leg[f]=ci
def cur_word(ci,f):
    k=0
    for j,tk in enumerate(chunks[ci]):
        if tk[1]<=f: k=j
    return k
# destaques (ref-3)
def tf(i): return wf(i,0.03)
HL=[]
HL.append((tf(171),tf(175),gfx2.hl_block([('menos de',104,gfx2.WHITE,0),('1%',340,gfx2.CYAN,0.28)],880),False))
HL.append((tf(223),tf(223)+int(1.3*FPS),gfx2.hl_block([('miséria',230,gfx2.RED,0)],960),False))
HL.append((tf(265),tf(265)+int(1.25*FPS),gfx2.hl_block([('Bíblia',230,gfx2.CYAN,0)],960),False))
tN=(W[345]['start']-W[342]['start'])
HL.append((tf(341),NTOT-3,gfx2.hl_block([('o pobre',120,gfx2.WHITE,0),('de novo.',250,gfx2.CYAN,tN)],900,900,0.98),True))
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
enc=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','bgr24','-s','1080x1920','-r','30','-i','-','-c:v','libx264','-preset','medium','-crf','16','-pix_fmt','yuv420p','-r','30',BASE+'video2.mp4'],stdin=subprocess.PIPE)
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
        if cA0<=f<cA1 or cB0<=f<cB1:
            ci=leg.get(f); cap=None
            if ci is not None: cap=([t[2] for t in chunks[ci]],cur_word(ci,f))
            if f<cA1: card=gfx2.card_dots((f-cA0)/FPS,TA,cap)
            else: card=gfx2.card_bars((f-cB0)/FPS,TB,cap)
        if card is not None: img=card
        else:
            hid=False
            for h0,h1,blk,big in HL:
                if h0<=f<h1:
                    img=gfx2.hl_apply(img,blk,(f-h0)/FPS)
                    if len(blk)>1 or True: hid=hid or (len(blk)>1)
            if f in leg and not p.get('tail') and not hid:
                img=alpha_over(img,gfx2.legend_layer([t[2] for t in chunks[leg[f]]],1010 if f<head_end else 1290))
        if f<head_end: img=alpha_over(img,head)
        if f in ramp:
            a=ramp[f]; col=np.array([255,255,255] if (f+3-int(0)) in [] else [140,200,255],np.float32) # BGR warm
            if any(abs(f-(w0-1))<=2 for w0 in white_flash): col=np.array([255,255,255],np.float32)
            img=(img.astype(np.float32)*(1-a)+col*a).astype(np.uint8)
        enc.stdin.write(img.tobytes()); fo+=1
    pr.stdout.close(); pr.wait()
    print('piece',p['f0'],p['n'],round(time.time()-t0,1),flush=True)
enc.stdin.close(); enc.wait()
json.dump(dict(frames=fo,NTOT=NTOT,shots=shots,ramp={str(k):v for k,v in ramp.items()},cA=(cA0,cA1),cB=(cB0,cB1),head_end=head_end,pieces=[{k:v for k,v in p.items()} for p in P]),open(BASE+'tl2.json','w'))
print('done',fo)
