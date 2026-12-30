import sys, json, numpy as np, soundfile as sf
sys.path.insert(0,'/home/claude/whatif-videos/kit'); import musicgen
CH=json.load(open('chunks.json')); TIM=json.load(open('timing.json')); SEGS=[0]+[a for a,_ in TIM[1:]]
cs=lambda k:[c[2] for c in CH if c[1].startswith(k)][0]
sr=48000; v,vsr=sf.read('voice.wav',dtype='float32'); dur=len(v)/vsr; N=int(dur*sr); t=np.arange(N)/sr
voice=np.interp(t,np.arange(len(v))/vsr,v).astype(np.float32)
# E major, bright and bouncy: I - V - vi - IV
mus=np.asarray(musicgen.make(dur+3,bpm=116,root=52,prog=((0,4,7),(7,11,14),(9,12,16),(5,9,12)),rise=(0.4,1.0),seed=77),dtype=np.float32)
if mus.ndim>1: mus=mus.mean(1)
mus=np.pad(mus,(0,max(0,N-len(mus))))[:N]
rng=np.random.default_rng(77); fx=np.zeros(N,np.float32)
def add(s,x,g):
    i=int(s*sr)
    if i<0: x=x[-i:]; i=0
    n=min(len(x),N-i)
    if n>0: fx[i:i+n]+=g*x[:n]
def whoosh(at):
    n=int(0.35*sr); x=np.convolve(rng.standard_normal(n),np.ones(40)/40,'same'); tt=np.arange(n)/sr; add(at-0.15,x*np.sin(np.pi*tt/0.35)**2,0.45)
def pop(at,f=500,g=0.3,d=0.12):
    n=int(d*sr); tt=np.arange(n)/sr; add(at,np.sin(2*np.pi*(f+900*tt/d)*tt)*np.exp(-tt*35),g)
def thud(at,g=0.35):
    n=int(0.15*sr); tt=np.arange(n)/sr; add(at,np.sin(2*np.pi*(110-60*tt/0.15)*tt)*np.exp(-tt*30),g)
def ding(at,f=1318,g=0.25):
    n=int(0.8*sr); tt=np.arange(n)/sr; add(at,(np.sin(2*np.pi*f*tt)+.5*np.sin(2*np.pi*2*f*tt))*np.exp(-tt*5),g)
for c in SEGS[1:]: whoosh(c)
for k in np.arange(0.4,2.9,0.36): thud(k,0.25)          # footsteps in hook
for k in np.arange(0.5,2.9,0.09): pop(k,1600,0.04,0.03)   # counter ticks
ding(2.9)                                                 # goal buzz/ding
n=int(0.4*sr); tt=np.arange(n)/sr; add(2.9,np.sign(np.sin(2*np.pi*180*tt))*np.exp(-tt*6)*(np.sin(2*np.pi*12*tt)>0),0.12)  # phone buzz
pop(cs('Your legs'),300,0.3)
for j in range(3): ding(cs('Almost three')+j*0.22,1046+j*262,0.18)
pop(cs('A 2025')+3.6,520,0.3); ding(cs('A 2025')+3.6,1568,0.15)
n=int(0.9*sr); tt=np.arange(n)/sr; add(cs('Almost the'),np.sign(np.sin(2*np.pi*(260+180*tt)*tt))*np.exp(-tt*3)*0.3,0.2)
pop(cs('So, A')+0.1,700,0.25); pop(cs('Or B'),500,0.25); pop(cs('Comment'),900,0.3)
for k in np.arange(SEGS[7]+0.2,SEGS[7]+2.2,0.06): pop(k,1800,0.04,0.03)
venv=np.convolve(np.abs(voice),np.ones(4800)/4800,'same'); duck=1-0.5*np.clip(venv/(venv.max()*.3),0,1)
mix=voice+mus*duck*0.40+fx*0.5
sf.write('mix.wav',np.stack([mix/np.abs(mix).max()*0.89]*2,1),sr); print('ok',dur)
