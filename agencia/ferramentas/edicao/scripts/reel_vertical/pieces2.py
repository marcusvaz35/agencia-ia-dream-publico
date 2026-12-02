import numpy as np, json
db=np.load('/Volumes/HD 1TB/Agencia IA Dream/entregas/clientes/eduardo-schroeder/videos/2026-11-18/cheirin-bao-sults/_CLAUDE/env.npy')
W=json.load(open('/Volumes/HD 1TB/Agencia IA Dream/entregas/clientes/eduardo-schroeder/videos/2026-11-18/cheirin-bao-sults/_CLAUDE/transcricao/fino_words.json'))
n=len(db)
# smooth 30ms
sm=np.convolve(db,np.ones(3)/3,mode='same')
thr=np.zeros(n)
for i in range(n):
    a=max(0,i-200);b=min(n,i+200)
    seg=sm[a:b]; thr[i]=min(-29.5,np.percentile(seg,8)+7.5)
low=sm<thr
V=[];i=0
while i<n:
    if low[i]:
        j=i
        while j<n and low[j]: j+=1
        V.append((i/100,j/100)); i=j
    else:i+=1
def start_for(t0):
    c=[(s,e) for s,e in V if e-s>=0.06 and e<=t0+0.12 and e>=t0-0.7]
    if not c: return None,None
    s,e=c[-1]; return (e-min(0.06,(e-s)*.4)),(s,e)
def end_for(tl,tn):
    c=[(s,e) for s,e in V if e-s>=0.10 and s>=tl+0.15 and s<=tn+0.5]
    if not c: return None,None
    s,e=c[0]; return min(s+0.22,s+(e-s)*0.8),(s,e)
P=[("S1",87.40,94.49),("S2",25.82,37.14),("S3",48.57,60.48),("S4b",66.46,71.20),("S5a",139.74,140.23),("S5b",149.34,161.83),("S6",181.77,187.12),("S7a",201.34,206.65),("S7b",213.46,216.48),("S7c",216.88,221.90)]
if __name__=='__main__':
    out={}
    for nme,f,l in P:
        nxt=[s for s,e,t in W if s>l+0.01]; tn=nxt[0] if nxt else l+1
        a,va=start_for(f); b,vb=end_for(l,tn)
        print(nme,f,'->',a and round(a,2),va,'| last',l,'next',tn,'->',b and round(b,2),vb)
        inn=[(round(s,2),round(e,2)) for s,e in V if a and b and s>a and e<b and e-s>=0.30]
        print('   inner',inn)
