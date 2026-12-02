import json,sys,subprocess,os,wave
M=os.path.expanduser('~/Library/Application Support/NOVA/models/ggml-large-v3-turbo-q5_0.bin')
n=sys.argv[1]; R=json.load(open(f'masters/{n}.json')); a,b=float(sys.argv[2]),float(sys.argv[3]); t=0
for s,x,k in R:
    if x+k/30>a and x<b: print(f'   [{t:.2f}] {x:.2f}-{x+k/30:.2f}')
    if x<=a: ta=t+max(0,a-x)
    if x<b: tb=t+min(k/30,b-x)
    t+=k/30
subprocess.run(['ffmpeg','-v','error','-y','-ss',str(max(0,ta-.3)),'-t',str(tb-ta+.6),'-i',f'masters/{n}.wav','-ar','16000','_o.wav']); print(n,subprocess.run(['whisper-cli','-m',M,'-l','pt','-np','-nt','-f','_o.wav'],capture_output=True,text=True).stdout.strip())
