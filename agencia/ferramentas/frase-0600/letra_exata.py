"""Letra EXATA dos cartões das 06:00 do Eduardo (30/11/2026): recorta letra por letra os prints dos posts dele
(conhecimento/referencias-frases-0600/ref-10..25.webp) e monta frases novas com elas. O Hoefler Text do gerar.py NÃO é a letra dos originais.
Rodar com: uv run --with numpy --with pillow --with scipy python letra_exata.py ..."""
import os, numpy as np, collections
from PIL import Image
from scipy import ndimage
R='/Volumes/HD 1TB/Agencia IA Dream'; REF=R+'/conhecimento/referencias-frases-0600/'
TX=R+'/entregas/clientes/eduardo-schroeder/videos/2026-11-30-06h-mesmas-frases/textos/'
MAPA={10:'2026-11-23-salmos-121',11:'2026-11-27-jeremias-29-11',12:'18-colossenses',13:'2026-11-30-deus-disse-irei-com-voce',14:'2026-11-24-nao-canse-de-pedir',15:'22-coloque-deus-acima',16:'2026-11-28-salmos-37-5',17:'20-proposito-de-deus',18:'16-acredite',19:'2026-11-26-duvida-destroi-fe',20:'2026-12-01-2-corintios',21:'21-filipenses-bom-dia',22:'17-sobre-sermos-gratos',23:'19-agradeca-sempre',24:'2026-11-29-filipenses-4-13',25:'2026-11-25-minha-maior-evolucao'}
ERROS={16:[('haverá','havera')],17:[('difíceis','dificeis'),('apaguem','apague')],25:[('vida tudo\n','vida tudoo\n')],24:[('continuar"','continuar')]}
def tokens(w):
    o=[];i=0
    while i<len(w):
        if w[i:i+2]=='fi': o.append(w[i:i+2]);i+=2
        elif w[i]=='"': o+=['"a','"b'];i+=1
        else: o.append(w[i]);i+=1
    return o
def linhas_print(n):
    im=np.asarray(Image.open(f'{REF}ref-{n}.webp').convert('RGB')).astype(float); a=im.min(2); a[:430]=0; a[1620:]=0
    if n==12: pass
    br=a>95; rows=br.any(1); L=[];s=None
    for y in range(len(rows)):
        if rows[y] and s is None: s=y
        if not rows[y] and s is not None: L.append([s,y]); s=None
    M=[]
    for s,e in L:
        if e-s<3 and (not M or s-M[-1][1]>12): pass
        if M and (M[-1][1]-M[-1][0])<14 and s-M[-1][1]<10: M[-1][1]=e
        elif M and (e-s)<14 and s-M[-1][1]<3: M[-1][1]=e
        else: M.append([s,e])
    return a,[m for m in M if m[1]-m[0]>16]
def comps(a,s,e):
    sub=a[max(0,s-3):e+3]; lab,k=ndimage.label(sub>80,structure=np.ones((3,3))); B=[]
    for i,sl in enumerate(ndimage.find_objects(lab)):
        y0,y1,x0,x1=sl[0].start,sl[0].stop,sl[1].start,sl[1].stop
        if (lab[sl]==i+1).sum()<6: continue
        B.append([x0,x1,y0+max(0,s-3),y1+max(0,s-3),[i+1]])
    return lab,B,max(0,s-3)
def juntar(B):
    hs=sorted(b[3]-b[2] for b in B); xh=hs[len(hs)//2]; B=sorted(B,key=lambda b:b[0]); out=[]
    peq=[b for b in B if b[3]-b[2]<0.62*xh]; gr=[b for b in B if b not in peq]
    used=set()
    for p in peq:
        alvo=None
        for q in B:
            if q is p or q[2]<p[3]-2: continue
            ov=min(p[1],q[1])-max(p[0],q[0])
            if ov>=0.45*(p[1]-p[0]) and (alvo is None or ov>alvo[0]): alvo=(ov,q)
        if alvo: used.add(id(p)); q=alvo[1]; q[0]=min(q[0],p[0]); q[1]=max(q[1],p[1]); q[2]=min(q[2],p[2]); q[4]+=p[4]
    for p in [b for b in peq if id(b) not in used]:   # ponto de baixo do "!"
        for q in B:
            if q is not p and q[3]<=p[2]+2 and (q[1]-q[0])<0.45*(q[3]-q[2]) and min(p[1],q[1])-max(p[0],q[0])>=0.6*(p[1]-p[0]) and p[2]-q[3]<0.4*xh and (q[3]-q[2])>0.8*xh:
                used.add(id(p)); q[0]=min(q[0],p[0]); q[1]=max(q[1],p[1]); q[3]=max(q[3],p[3]); q[4]+=p[4]; break
    return sorted([b for b in B if id(b) not in used],key=lambda b:b[0])
def coletar(verb=False):
    G=collections.defaultdict(list); GAP=collections.defaultdict(list); SP=collections.defaultdict(list); ok=bad=0
    for n,t in MAPA.items():
        tx=open(TX+t+'.txt').read()
        for x,y in ERROS.get(n,[]): tx=tx.replace(x,y)
        T=[l for l in tx.strip().split('\n') if l.strip()]; a,L=linhas_print(n)
        if len(T)!=len(L):
            if verb: print('ref',n,'linhas',len(T),'x',len(L),L)
            continue
        dados=[]
        for tl,(s,e) in zip(T,L):
            lab,B,off=comps(a,s,e); B=juntar(B); tk=[];sp=[]
            for w in tl.split():
                z=tokens(w); sp+= [True]+[False]*(len(z)-1); tk+=z
            if len(tk)!=len(B):
                bad+=1
                if verb: print('ref',n,repr(tl),len(tk),'x',len(B))
                continue
            ok+=1; dados.append((tk,sp,B,lab,off))
        hs=[b[3]-b[2] for tk,sp,B,_,_ in dados for c,b in zip(tk,B) if c in 'oe']; 
        if not hs: continue
        esc=float(np.mean(hs))
        for tk,sp,B,lab,off in dados:
            base=collections.Counter(b[3] for c,b in zip(tk,B) if c in 'nmirhdlEDTANaeosu').most_common(1)[0][0]
            for j,(c,b) in enumerate(zip(tk,B)):
                x0,x1,y0,y1,ids=b; m0=np.isin(lab,ids); m=ndimage.binary_dilation(m0,iterations=2)&~ndimage.binary_dilation((lab>0)&~m0,iterations=1)|m0
                ya,yb,xa,xb=y0-3,y1+3,x0-3,x1+3; mm=np.zeros(a.shape,bool); mm[off:off+m.shape[0]]=m; sub=a[ya:yb,xa:xb]*mm[ya:yb,xa:xb]
                G[c].append(dict(esc=esc,img=sub,top=(ya-base)/esc,w=(x1-x0)/esc,ref=n))
                if j:
                    g=(b[0]-B[j-1][1])/esc
                    (SP if sp[j] else GAP)[(tk[j-1],c)].append(g)
    if 'á' in G and 'à' not in G:   # à = á com o acento espelhado
        d=dict(max(G['á'],key=lambda d:d['esc'])); im=d['img'].copy(); cols=np.where(im[4:].max(1)<60)[0]; k=int(cols[0])+4 if len(cols) else int(im.shape[0]*0.3)
        im[:k]=im[:k][:,::-1]; d['img']=im; G['à']=[d]
    if 'I' in G and 'H' not in G:   # H = I + barra fina + I (não existe H nos prints)
        d=dict(max(G['I'],key=lambda d:d['esc'])); im=d['img']; h,w=im.shape; e=d['esc']; sep=round(0.98*e); H=np.zeros((h,w+sep)); H[:,:w]=im; H[:,sep:]=np.maximum(H[:,sep:],im)
        m=round(h*0.47); t=2; x0,x1=w//2,sep+w//2; H[m:m+t,x0:x1]=np.maximum(H[m:m+t,x0:x1],235); H[m-1,x0:x1]=np.maximum(H[m-1,x0:x1],60); H[m+t,x0:x1]=np.maximum(H[m+t,x0:x1],60)
        d['img']=H; d['w']=d['w']+sep/e; G['H']=[d]
    if verb: print('linhas ok',ok,'ruins',bad,'letras',''.join(sorted(k for k in G if len(k)==1)),[k for k in G if len(k)>1])
    return G,GAP,SP

def montar_linhas(L, G, GAP, SP, alvo):
    """devolve lista de (largura, [(img,x,ytop)]) com a altura do 'o' = alvo px"""
    import unicodedata
    bs=lambda c: unicodedata.normalize('NFD',c)[0] if len(c)==1 else c
    for D_ in (GAP,SP):
        for (a,b),v in list(D_.items()):
            if (bs(a),bs(b))!=(a,b) : D_.setdefault((bs(a),bs(b)),[]).extend(v)
    esq=collections.defaultdict(list); dir_=collections.defaultdict(list); geral=np.median([g for v in GAP.values() for g in v]); spg=np.median([g for v in SP.values() for g in v])
    for (a,b),v in GAP.items(): dir_[a]+=v; esq[b]+=v
    def gap(a,b):
        if (a,b) in GAP: return float(np.median(GAP[(a,b)]))
        a,b=bs(a),bs(b)
        if (a,b) in GAP: return float(np.median(GAP[(a,b)]))
        x=np.median(dir_[a]) if dir_[a] else geral; y=np.median(esq[b]) if esq[b] else geral; return float(x+y-geral)
    spd=collections.defaultdict(list); spe=collections.defaultdict(list)
    for (a,b),v in SP.items(): spd[a]+=v; spe[b]+=v
    def esp(a,b):
        if (a,b) in SP: return float(np.median(SP[(a,b)]))
        a,b=bs(a),bs(b)
        if (a,b) in SP: return float(np.median(SP[(a,b)]))
        x=np.median(spd[a]) if spd[a] else spg; y=np.median(spe[b]) if spe[b] else spg; return float(x+y-spg)
    out=[]
    for l in L:
        x=0.0; ant=None; itens=[]
        for w in l.split():
            for k,c in enumerate(tokens(w)):
                if c not in G: raise SystemExit(f'falta a letra {c!r} em {l!r}')
                g=sorted(G[c],key=lambda d:-d['esc'])[0]; f=alvo/g['esc']
                if ant is not None: x+=(esp(ant,c) if k==0 else gap(ant,c))*alvo
                h,wi=g['img'].shape; im=Image.fromarray(np.clip(g['img'],0,255).astype(np.uint8)).resize((max(1,round(wi*f)),max(1,round(h*f))),Image.LANCZOS)
                itens.append((im,x-3*f,g['top']*alvo)); x+=g['w']*alvo; ant=c
        out.append((x,itens))
    return out
def desenhar(tela, linhas, x, base, alinhar='c'):
    """tela = np.float (H,W) luminancia; desenha cada linha na sua linha de base"""
    H,W=tela.shape
    for (larg,it),b in zip(linhas,base):
        x0=(W-larg)/2 if alinhar=='c' else x
        for im,dx,dy in it:
            a=np.asarray(im).astype(float); X=round(x0+dx); Y=round(b+dy); h,w=a.shape
            tela[Y:Y+h,X:X+w]=np.maximum(tela[Y:Y+h,X:X+w],a)
if __name__=='__main__': coletar(True)
