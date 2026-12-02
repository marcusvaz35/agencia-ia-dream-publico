import json, numpy as np, subprocess, scipy.signal as sg
from scipy.io import wavfile
BASE='/Users/marcusbrito/Movies/agencia-palestras/p1/work/'
SRC='/Users/marcusbrito/Downloads/A001_11101447_F684.mov'
tl=json.load(open(BASE+'tl2.json')); FPS=30; SR=48000
raw=subprocess.run(['ffmpeg','-v','error','-i',SRC,'-vn','-ac','1','-ar',str(SR),'-f','f32le','-'],capture_output=True).stdout
a=np.frombuffer(raw,np.float32)
NT=tl['NTOT']/FPS; N=int(round(NT*SR))
voice=np.zeros(N,np.float32)
for p in tl['pieces']:
    o=int(round(p['f0']/FPS*SR)); L=int(round(p['n']/FPS*SR)); s=int(round(p['s']*SR))
    seg=a[s:s+L].copy()
    fi=int(0.004*SR); fo=int(0.007*SR)
    seg[:fi]*=np.linspace(0,1,fi); seg[-fo:]*=np.linspace(1,0,fo)
    voice[o:o+len(seg)]=seg
# voice chain: highpass 75, gentle compress via ffmpeg, loudnorm -14
wavfile.write(BASE+'voice_raw.wav',SR,voice)
subprocess.run(['ffmpeg','-v','error','-y','-i',BASE+'voice_raw.wav','-af','highpass=f=75,acompressor=threshold=-24dB:ratio=3:attack=8:release=120:makeup=4,loudnorm=I=-14:TP=-2:LRA=7','-ar',str(SR),'-ac','1',BASE+'voice_n.wav'],check=True)
sr,v=wavfile.read(BASE+'voice_n.wav'); v=v.astype(np.float32)
if v.dtype==np.int16 or abs(v).max()>2: v=v/32768
v=np.pad(v,(0,max(0,N-len(v))))[:N]
env=np.sqrt(np.convolve(v**2,np.ones(int(0.05*SR))/int(0.05*SR),'same'))
speak=env>np.percentile(env,40)
vr=np.sqrt((v[speak]**2).mean())
t=np.arange(N)/SR
# --- bed: dark drone (A minor-ish: A1, C2, E2), slow swell
def sine(f,ph=0): return np.sin(2*np.pi*f*t+ph)
bed=(sine(55)*1.0+sine(55.25,1)*0.6+sine(65.41,2)*0.45+sine(82.41,3)*0.5+sine(110.0,.5)*0.18+sine(130.81,1.7)*0.12)
lfo=0.75+0.25*np.sin(2*np.pi*0.09*t)
bed*=lfo
noise=np.random.RandomState(4).randn(N)
b,aa=sg.butter(2,[60,420],'bandpass',fs=SR); nz=sg.lfilter(b,aa,noise)
bed=bed/np.abs(bed).max()+0.35*nz/np.abs(nz).max()
bed=sg.lfilter(*sg.butter(2,500,'low',fs=SR),bed)
fade=np.minimum(1,t/1.5)*np.minimum(1,(NT-t)/0.6).clip(0,1)
bed*=fade
bed=bed/np.sqrt((bed**2).mean())*vr*10**(-23/20)
# ducking 3 dB under voice
envs=sg.lfilter(*sg.butter(1,6,'low',fs=SR),speak.astype(np.float32))
bed*= (1-0.29*envs.clip(0,1))
# --- fx
def hit(f0=95,f1=36,dur=0.9,tau=0.26,amp=1.0):
    n=int(dur*SR); tt=np.arange(n)/SR
    ph=2*np.pi*(f1*tt+(f0-f1)*(1-np.exp(-tt/0.18))*0.18)
    x=np.sin(ph)*np.exp(-tt/tau)
    x=np.tanh(x*1.8)
    nz_=sg.lfilter(*sg.butter(2,220,'low',fs=SR),np.random.RandomState(7).randn(n))*np.exp(-tt/0.05)*2.0
    y=x+0.5*nz_; return amp*y/np.abs(y).max()
def riser(dur=1.6):
    n=int(dur*SR); tt=np.arange(n)/SR; u=tt/dur
    nz_=np.random.RandomState(9).randn(n)
    # sweep via time-varying lowpass approximated by blocks
    out=np.zeros(n); blk=int(0.05*SR)
    for i in range(0,n,blk):
        fc=120+900*(i/n)**2
        bb,a2=sg.butter(2,fc,'low',fs=SR); out[i:i+blk]=sg.lfilter(bb,a2,nz_[max(0,i-blk):i+blk])[-(min(blk,n-i)):] if False else sg.lfilter(bb,a2,nz_[i:i+blk])
    tone=np.sin(2*np.pi*(55*tt+27*tt**2/dur))
    y=(out/np.abs(out).max()*0.7+tone*0.5)*u**1.8
    return y/np.abs(y).max()
def whoosh(dur=0.5):
    n=int(dur*SR); tt=np.arange(n)/SR; u=tt/dur
    nz_=np.random.RandomState(11).randn(n); out=np.zeros(n); blk=int(0.025*SR)
    for i in range(0,n,blk):
        fc=150+700*np.sin(np.pi*min(1,i/n))
        bb,a2=sg.butter(2,fc,'low',fs=SR); out[i:i+blk]=sg.lfilter(bb,a2,nz_[i:i+blk])
    env_=np.sin(np.pi*u)**2
    y=out*env_; return y/np.abs(y).max()
fx=np.zeros(N)
def put(x,tsec,gain_db):
    i=int(tsec*SR); g=vr*10**(gain_db/20)*1.0
    x=x/np.sqrt((x**2).mean())*g*0.9 if False else x*g*3.0
    e=min(N,i+len(x)); fx[i:e]+=x[:e-i]
sh={s[4]:s[0] for s in tl['shots']}
put(hit(),sh[175]/FPS,+2)            # primeiro corte: hit grave
put(hit(amp=.8,dur=.8),sh[238]/FPS,0) # nova ideia
put(whoosh(),tl['cA'][0]/FPS-0.12,-9)
put(whoosh(),tl['cB'][0]/FPS-0.12,-9)
put(riser(1.6),tl['cB'][1]/FPS-1.6,-9)
put(hit(f0=100,f1=34,dur=1.1,tau=.34),sh[309]/FPS,+3)  # virada final
put(hit(f0=80,f1=30,dur=1.4,tau=.5,amp=1),NT-0.14,+3)  # sub-drop final no clarão
mix=v+bed+fx
mix=np.tanh(mix*0.9)/0.9 if False else mix
st=np.stack([mix,mix],1).astype(np.float32)
wavfile.write(BASE+'mix_pre.wav',SR,st)
subprocess.run(['ffmpeg','-v','error','-y','-i',BASE+'mix_pre.wav','-af','alimiter=limit=0.84:level=false,loudnorm=I=-14:TP=-1.5:LRA=7:linear=false','-ar','48000',BASE+'mix.wav'],check=True)
print('vr',vr, 'N',N)
