import json,numpy as np,sys
F='/private/tmp/claude-501/-Volumes-HD-1TB-Agencia-IA-Dream/2ae8b6f0-0364-4840-a452-7fc7ed9c475d/scratchpad/fr/'
def pal(f,off):
    W=[]
    for s in json.load(open(f,errors='replace'))['transcription']:
        for t in s['tokens']:
            y=t['text']
            if y.startswith('[_'): continue
            if y.startswith(' ') or not W: W.append([t['t_dtw']/100+off,y.strip()])
            else: W[-1][1]+=y; W[-1][0]=max(W[-1][0],t['t_dtw']/100+off)
    return W
G=[w for w in pal(F+'p_GC1446.w.json',0) if w[0]<74]+[w for w in pal(F+'q_GC1446.w.json',74) if 74<=w[0]<204]+[w for w in pal(F+'r_GC1446.w.json',203) if w[0]>=204]
WD={'g':G,'c':pal(F+'C1C1448.json',0),'t':pal(F+'CTA1C1449.json',0)}
X={s:np.load(f'masters/_{s}.npy',mmap_mode='r') for s in 'gct'}
def env(s,a,b):
    h=.01; n=int((b-a)/h); out=[]
    for i in range(n):
        x=X[s][int((a+i*h)*48000):int((a+i*h+.02)*48000)].astype(np.float64); out.append(20*np.log10(max(float(np.sqrt((x**2).mean())),1e-6)))
    return np.array(out)
def vale(s,a,b):
    # ponto mais silencioso (média de 50 ms) em [a,b]; devolve tempo e nível
    e=env(s,a-.03,b+.03); m=np.convolve(e,np.ones(5)/5,'same'); i=3+int(np.argmin(m[3:-3])); return a-.03+i*.01+.01,m[i]
LAST={('M6',0):'rede',('C5',0):'rede',('B1',5):'reuni',('B2',5):'novo',('B3',2):'agora',('B4',0):'restaurante',('B4',2):'unidades',('B4',4):'rede',('C1',0):'cadastro',('C4',1):'link',('C6',1):'reais',('C6',2):'agora',('C9',0):'consultor',('C10',1):'assim'}
MANUAL={('H6A',0,'a'):208.74,('C6',1,'b'):227.62,('C10',0,'a'):304.35}
def faz():
    from pecas import P
    N={}
    for n,(s,rs) in P.items():
        W=WD[s]; nr=[]
        for k,(a,b) in enumerate(rs):
            I=[i for i,w in enumerate(W) if a+.1<w[0]<=b+.01]; i0,i1=I[0],I[-1]
            if (n,k) in LAST: i1=min((i for i in range(len(W)) if W[i][1].lower().startswith(LAST[(n,k)]) and abs(W[i][0]-b)<1.6),key=lambda i:abs(W[i][0]-b))
            wp=W[i0-1][0] if i0 else a-.6; wn=W[i1+1][0] if i1+1<len(W) else b+.8
            lo=max(wp-.12,W[i0][0]-.95); hi=W[i0][0]-.12
            if hi-lo<.06: lo=hi-.06
            ta,la=vale(s,lo,hi)
            # avança do vale até encostar no começo da fala (deixa 60 ms)
            e=env(s,ta,W[i0][0]+.1); q=next((j for j,z in enumerate(e) if z>max(la+9,-46)),0); na=ta+max(0,q*.01-.06)
            lo=W[i1][0]-.10; hi=max(min(wn-.10,W[i1][0]+.9),lo+.06)
            e=env(s,lo,hi+.04); m=np.convolve(e,np.ones(5)/5,'same')
            # primeiro silêncio depois do fim da última palavra; se não há, o ponto mais baixo
            j=next((j for j in range(2,len(m)-2) if m[j]<-50 and m[j]<=m[j-1]+1),None)
            if j is None: tb,lb=vale(s,lo,hi)
            else: tb,lb=lo+j*.01+.03,m[j]
            nb=tb
            na=MANUAL.get((n,k,'a'),na); nb=MANUAL.get((n,k,'b'),nb)
            nr.append((round(na,2),round(nb,2))); print(f"{n:4} {k} {a:7.2f}->{na:7.2f} ({la:.0f})  {b:7.2f}->{nb:7.2f} ({lb:.0f})  [{W[i0-1][1]}] {W[i0][1]} … {W[i1][1]} [{W[i1+1][1] if i1+1<len(W) else ''}]")
        N[n]=(s,nr)
    return N
if __name__=='__main__':
    N=faz(); open('pecas_novas.py','w').write('P='+repr(N))
