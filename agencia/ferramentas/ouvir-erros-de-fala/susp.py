import json,glob,os,re,sys
import numpy as np, wave
def run(base,tag,skip=()):
    R=[]
    for f in sorted(glob.glob(base+'/_*16.json')):
        n=os.path.basename(f)[1:-7]
        if n in skip or not os.path.exists(f'{base}/{n}.wav'): continue
        W=[]
        for s in json.load(open(f,errors='replace'))['transcription']:
            for t in s['tokens']:
                y=t['text']
                if y.startswith('[_'): continue
                if y.startswith(' ') or not W: W.append([t['t_dtw']/100,y.strip()])
                else: W[-1][1]+=y; W[-1][0]=max(W[-1][0],t['t_dtw']/100)
        w=wave.open(f'{base}/{n}.wav'); x=np.frombuffer(w.readframes(w.getnframes()),np.int16).astype(np.float32)/32768; sr=w.getframerate()
        for a,b in zip(W,W[1:]):
            dt=b[0]-a[0]; L=len(re.sub(r'\W','',b[1])); dig=any(c.isdigit() for c in b[1])
            z=x[int(a[0]*sr):int(b[0]*sr)]; q=np.sqrt((z[:len(z)//480*480].reshape(-1,480)**2).mean(1)+1e-12); voz=(20*np.log10(q)>-46).mean()*dt if len(q) else 0
            exp=.12+.065*L+(.5 if dig else 0)
            if voz>exp+.16: R.append((round(voz-exp,2),tag,n,round(a[0],2),round(b[0],2),a[1],b[1]))
    return sorted(R,reverse=True)
F='/private/tmp/claude-501/-Volumes-HD-1TB-Agencia-IA-Dream/2ae8b6f0-0364-4840-a452-7fc7ed9c475d/scratchpad/frq/trabalho/masters'; Q='/Volumes/HD 1TB/Agencia IA Dream/agencia-maquinas-cb/trabalho/masters'
for r in run(F,'fr')[:45]: print(*r)
print('---- maquinas')
for r in run(Q,'mq')[:25]: print(*r)
