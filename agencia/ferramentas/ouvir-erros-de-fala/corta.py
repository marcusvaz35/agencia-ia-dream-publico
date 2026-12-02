import wave,glob,os,sys,numpy as np
OUT={}
def go(base,tag):
    for f in sorted(glob.glob(base+'/*.wav')):
        n=os.path.basename(f)[:-4]
        if n.startswith('_') or n.startswith('.'): continue
        w=wave.open(f); sr=w.getframerate(); x=np.frombuffer(w.readframes(w.getnframes()),np.int16)
        if w.getnchannels()==2: x=x[::2]
        y=x[:len(x)//3*3].reshape(-1,3).mean(1).astype(np.int16) if sr==48000 else x
        T=len(y)/16000; t=0
        while t<T-.6:
            z=y[int(t*16000):int((t+3.0)*16000)]; z=np.concatenate([np.zeros(4800,np.int16),z,np.zeros(6400,np.int16)])
            o=wave.open(f'{tag}_{n}_{int(t*100):05d}.wav','wb'); o.setnchannels(1); o.setsampwidth(2); o.setframerate(16000); o.writeframes(z.tobytes()); o.close(); t+=1.5
go(sys.argv[1],sys.argv[2])
