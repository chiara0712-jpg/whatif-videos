import sys, json, numpy as np, soundfile as sf
sys.path.insert(0,'/home/claude/whatif-videos/kit'); import musicgen
TIM=json.load(open('timing.json')); SEGS=[0]+[a for a,_ in TIM[1:]]
sr=48000; v,vsr=sf.read('voice.wav',dtype='float32'); dur=len(v)/vsr; N=int(dur*sr); t=np.arange(N)/sr
voice=np.interp(t,np.arange(len(v))/vsr,v).astype(np.float32)
mus=np.asarray(musicgen.make_lofi(dur+3,bpm=96,root=50,prog=((0,4,7,11),(5,9,12,16),(-3,0,4,7),(2,5,9,12)),seed=12,rise=(0.3,1.0)),dtype=np.float32)
if mus.ndim>1: mus=mus.mean(1)
mus=np.pad(mus,(0,max(0,N-len(mus))))[:N]
rng=np.random.default_rng(12); sfx=np.zeros(N,np.float32)
def add(s,x,g):
    i=int(s*sr); n=min(len(x),N-i)
    if n>0 and i>=0: sfx[i:i+n]+=g*x[:n]
def whoosh(at):
    n=int(0.4*sr); x=np.convolve(rng.standard_normal(n),np.ones(30)/30,'same'); tt=np.arange(n)/sr; add(at-0.18,x*np.sin(np.pi*tt/0.4)**2,0.5)
def ching(at):
    for f,d in [(2093,0),(2637,0.07)]:
        n=int(0.7*sr); tt=np.arange(n)/sr; add(at+d,(np.sin(2*np.pi*f*tt)+0.5*np.sin(2*np.pi*f*2.4*tt))*np.exp(-tt*6),0.15)
for k in [0.62,1.24,1.86]: whoosh(k)
for c in SEGS[1:]: whoosh(c)
for c in SEGS[1:5]: ching(c+0.7)
venv=np.convolve(np.abs(voice),np.ones(4800)/4800,'same'); duck=1-0.5*np.clip(venv/(venv.max()*.3),0,1)
mix=voice+mus*duck*0.38+sfx*0.5
sf.write('mix.wav',np.stack([mix/np.abs(mix).max()*0.89]*2,1),sr); print('ok',dur)
