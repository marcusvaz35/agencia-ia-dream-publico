import json, numpy as np, subprocess, cv2
SRC='/Users/marcusbrito/Downloads/A001_11101447_F684.mov'
W=json.load(open('/Users/marcusbrito/Movies/agencia-palestras/p1/edit/transcripts/proxy.json'))['words']
# audio 48k mono for analysis
raw=subprocess.run(['ffmpeg','-v','error','-i',SRC,'-vn','-ac','1','-ar','16000','-f','f32le','-'],capture_output=True).stdout
a=np.frombuffer(raw,dtype=np.float32); SR=16000
def rms(t,hw=0.005):
    i=int(t*SR); s=a[max(0,i-int(hw*SR)):i+int(hw*SR)]; return float(np.sqrt((s**2).mean())+1e-9)
def minpos(t0,t1):
    ts=np.arange(t0,t1,0.004); r=[rms(t) for t in ts]; return float(ts[int(np.argmin(r))])
# segments: (first word idx, last word idx, shot)
SEG=[(166,176,1),(177,182,2),(184,189,3),(190,203,4),(204,223,5),(224,228,5),(238,268,6),(300,308,7),(309,347,8)]
# idx: 166 'Por'..176 'população,' | 177 'bem'..182 | 184 'Por' 189 | 190..203 | 204..223 | 224..228 | 238..268 | 300..308 | 309..347
pieces=[]
for (i0,i1,sh) in SEG:
    # split at gaps > 0.16
    cur=[i0]
    groups=[]
    for k in range(i0+1,i1+1):
        if W[k]['start']-W[k-1]['end']>0.16:
            groups.append(cur);cur=[k]
        else: cur.append(k)
    groups.append(cur)
    for g in groups:
        s=W[g[0]]['start']; e=W[g[-1]]['end']
        # prev gap / next gap bounds
        ps=minpos(max(s-0.12,W[g[0]-1]['end'] if g[0]>0 else s-0.12),s+0.01)
        ne=minpos(e-0.02,min(e+0.14,W[g[-1]+1]['start']+0.02)) if g[-1]+1<len(W) else e+0.1
        pieces.append(dict(shot=sh,s=ps,e=ne,words=g))
# merge adjacent pieces that are nearly contiguous
for p in pieces: print(p['shot'],round(p['s'],3),round(p['e'],3),round(p['e']-p['s'],2),' '.join(W[i]['text'] for i in p['words']))
print('total',sum(p['e']-p['s'] for p in pieces))
json.dump(pieces,open('/Users/marcusbrito/Movies/agencia-palestras/p1/work/pieces.json','w'))
