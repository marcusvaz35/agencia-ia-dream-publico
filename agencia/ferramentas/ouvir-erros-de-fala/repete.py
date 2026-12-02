# acha som repetido logo depois (gaguejo / recomeço) por semelhança acústica
import numpy as np,wave,glob,os,json
def mfcc(x,sr):
    x=x[:len(x)//3*3].reshape(-1,3).mean(1) if sr==48000 else x; sr=16000; x=np.append(x[0],x[1:]-.97*x[:-1]); N,h=400,160; n=1+(len(x)-N)//h
    f=np.lib.stride_tricks.sliding_window_view(x,N)[::h]*np.hamming(N); P=np.abs(np.fft.rfft(f,512))**2
    m=np.linspace(2595*np.log10(1+100/700),2595*np.log10(1+6500/700),42); z=700*(10**(m/2595)-1); b=np.floor(513*z/sr).astype(int); B=np.zeros((40,257))
    for i in range(40):
        for k in range(b[i],b[i+1]): B[i,k]=(k-b[i])/max(1,b[i+1]-b[i])
        for k in range(b[i+1],b[i+2]): B[i,k]=(b[i+2]-k)/max(1,b[i+2]-b[i+1])
    E=np.log(P@B.T+1e-8); D=np.cos(np.pi/40*(np.arange(40)+.5)[None]*np.arange(13)[:,None]); C=E@D.T; en=E.mean(1); return C[:,1:],en
def dtw(a,b):
    d=1-(a@b.T); n,m=d.shape; D=np.full((n+1,m+1),9e9); D[0,0]=0
    for i in range(1,n+1):
        for j in range(max(1,i-9),min(m,i+9)+1): D[i,j]=d[i-1,j-1]+min(D[i-1,j-1],D[i-1,j]+.05,D[i,j-1]+.05)
    return D[n].min()/n
F='/private/tmp/claude-501/-Volumes-HD-1TB-Agencia-IA-Dream/2ae8b6f0-0364-4840-a452-7fc7ed9c475d/scratchpad/frq/trabalho/masters'
H=[]
for f in sorted(glob.glob(F+'/*.wav')):
    n=os.path.basename(f)[:-4]
    if n.startswith('_'): continue
    w=wave.open(f); x=np.frombuffer(w.readframes(w.getnframes()),np.int16).astype(np.float32)/32768; C,en=mfcc(x,w.getframerate()); C=(C-C.mean(0))/(C.std(0)+1e-6); C/=np.linalg.norm(C,axis=1,keepdims=True)+1e-6; v=en>np.percentile(en,30); L=30
    for i in range(0,len(C)-L-25,5):
        if v[i:i+L].mean()<.75: continue
        best=min(((dtw(C[i:i+L],C[j:j+L]),j) for j in range(i+26,min(i+150,len(C)-L),5) if v[j:j+L].mean()>=.7),default=(9,0))
        H.append((best[0],n,i/100,best[1]/100))
H.sort(); seen=[]
L_={}
for d,n,a,b in H:
    if d>.42: break
    if any(n==m and abs(a-c)<.5 for m,c in seen): continue
    seen.append((n,a)); leg=json.load(open(f'{F}/{n}.leg.json')); t=lambda q:next((l[2] for l in leg[::-1] if l[0]<=q+.05),''); print(f'{d:.2f} {n} {a:.2f}->{b:.2f} | {t(a)} | {t(b)}')
    if len(seen)>45: break
