import numpy as np,json,sys,wave
from PIL import Image,ImageDraw
exec(open('repete.py').read().split("F='/private")[0])
F='/private/tmp/claude-501/-Volumes-HD-1TB-Agencia-IA-Dream/2ae8b6f0-0364-4840-a452-7fc7ed9c475d/scratchpad/frq/trabalho/masters/'
Q='/Volumes/HD 1TB/Agencia IA Dream/agencia-maquinas-cb/trabalho/masters/'
import glob,os
def lista(base,skip):
    H=[]
    for f in sorted(glob.glob(base+'*.wav')):
        n=os.path.basename(f)[:-4]
        if n.startswith('_') or n.startswith('.') or n in skip: continue
        w=wave.open(f); x=np.frombuffer(w.readframes(w.getnframes()),np.int16).astype(np.float32)/32768; C,en=mfcc(x,w.getframerate()); C=(C-C.mean(0))/(C.std(0)+1e-6); C/=np.linalg.norm(C,axis=1,keepdims=True)+1e-6; v=en>np.percentile(en,30)
        for L,lim in ((24,.36),(34,.42)):
            for i in range(0,len(C)-L-20,4):
                if v[i:i+L].mean()<.7: continue
                for j in range(i+28,min(i+115,len(C)-L),4):
                    if v[j:j+L].mean()<.65: continue
                    d=dtw(C[i:i+L],C[j:j+L])
                    if d<lim: H.append((d-(.06 if L==34 else 0),n,i/100,j/100))
    H.sort(); S=[]
    for d,n,a,b in H:
        if any(n==m and abs((a+b)/2-(c+e)/2)<.55 for _,m,c,e in S): continue
        S.append((d,n,a,b))
    return S
def img(base,n,a,b,w=1500,h=150):
    wv=wave.open(f'{base}{n}.wav'); sr=wv.getframerate(); y=np.frombuffer(wv.readframes(wv.getnframes()),np.int16).astype(np.float32)/32768; a=max(0,a); x=y[int(a*sr):int(b*sr)]; x=x[:len(x)//3*3].reshape(-1,3).mean(1) if sr==48000 else x; N=512; hop=max(1,len(x)//w); f=np.lib.stride_tricks.sliding_window_view(np.pad(x,(256,256)),N)[::hop][:w]*np.hanning(N); Sg=np.clip((20*np.log10(np.abs(np.fft.rfft(f,1024))[:,:270]+1e-6)+45)/70,0,1); im=Image.fromarray((255*(1-Sg.T[::-1])).astype(np.uint8)).resize((w,h)).convert('RGB'); d=ImageDraw.Draw(im); leg=json.load(open(f'{base}{n}.leg.json'))
    for t in np.arange(np.ceil(a*5)/5,b,.2): p=(t-a)/(b-a)*w; d.line([(p,h-9),(p,h)],fill=(255,0,0)); d.text((p+2,h-12),f'{t:.1f}',fill=(220,0,0))
    c=Image.new('RGB',(w,h+18),'white'); c.paste(im,(0,18)); ImageDraw.Draw(c).text((4,2),f'{n} {a:.1f}-{b:.1f}: '+' / '.join(l[2] for l in leg if l[0]<b and l[1]>a-.3),fill=(0,0,160)); return c
if __name__=='__main__':
    S=lista(F,()); print(len(S)); [print(f'{d:.2f} {n} {a:.2f}->{b:.2f}') for d,n,a,b in S[:60]]
    S=sorted(S[:44],key=lambda z:(z[1],z[2])); 
    for k in range(0,len(S),11):
        L=[img(F,n,a-.35,b+.85) for d,n,a,b in S[k:k+11]]; o=Image.new('RGB',(1500,168*len(L))); [o.paste(c,(0,168*i)) for i,c in enumerate(L)]; o.save(f've{k//11}.png')
