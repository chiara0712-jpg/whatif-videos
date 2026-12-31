import sys, json, numpy as np, soundfile as sf
sys.path.insert(0,'/home/claude/whatif-videos/kit'); import musicgen
TIM=json.load(open('timing.json')); SEGS=[0]+[a for a,_ in TIM[1:]]
sr=48000; v,vsr=sf.read('voice.wav',dtype='float32'); dur=len(v)/vsr; N=int(dur*sr); t=np.arange(N)/sr
voice=np.interp(t,np.arange(len(v))/vsr,v).astype(np.float32)
# festive A-major 118 bpm, I-iii-IV-V (new key/tempo/progression for the channel)
mus=np.asarray(musicgen.make(dur+3,bpm=118,root=57,prog=((0,4,7),(4,7,11),(5,9,12),(7,11,14)),rise=(0.5,1.0),seed=31),dtype=np.float32)
if mus.ndim>1: mus=mus.mean(1)
mus=np.pad(mus,(0,max(0,N-len(mus))))[:N]
SR0=musicgen.SR if hasattr(musicgen,'SR') else 44100
if SR0!=sr: mus=np.interp(np.arange(N)*SR0/sr,np.arange(len(mus)),mus).astype(np.float32)
rng=np.random.default_rng(31); sfx=np.zeros(N,np.float32)
def add(s,x,g):
    i=int(s*sr); n=min(len(x),N-i)
    if n>0 and i>=0: sfx[i:i+n]+=g*x[:n]
def whoosh(at):
    n=int(0.4*sr); x=np.convolve(rng.standard_normal(n),np.ones(30)/30,'same'); tt=np.arange(n)/sr; add(at-0.18,x*np.sin(np.pi*tt/0.4)**2,0.45)
def boom(at,g=0.6):  # firework: crack + low thump + crackle tail
    n=int(1.6*sr); tt=np.arange(n)/sr
    th=np.sin(2*np.pi*(40+60*np.exp(-tt*20))*tt)*np.exp(-tt*4)
    cr=rng.standard_normal(n)*(rng.random(n)<0.004)*np.exp(-tt*2.5)
    add(at,th*0.9+np.convolve(cr,np.ones(8)/8,'same')*3,g)
def bell(at,f=110,g=0.5):  # temple bell: inharmonic partials, long decay
    n=int(3.0*sr); tt=np.arange(n)/sr
    x=sum(a*np.sin(2*np.pi*f*r*tt)*np.exp(-tt*d) for r,a,d in [(1,1,0.9),(2.76,0.5,1.6),(5.4,0.25,2.5),(8.9,0.12,4)])
    add(at,x*np.minimum(1,tt/0.005),g)
def chime(at,g=0.18):
    for f,d in [(1318.5,0),(1046.5,0.12)]:
        n=int(0.9*sr); tt=np.arange(n)/sr; add(at+d,(np.sin(2*np.pi*f*tt)+0.4*np.sin(2*np.pi*f*3*tt))*np.exp(-tt*5),g)
def wave(at,g=0.35):
    n=int(1.8*sr); tt=np.arange(n)/sr; x=np.convolve(rng.standard_normal(n),np.ones(60)/60,'same'); add(at,x*np.sin(np.pi*tt/1.8)**1.5,g)
for k in [0.5,1.0,1.5,2.0]: whoosh(k)
for c in SEGS[1:]: whoosh(c)
boom(SEGS[1]+0.4); boom(SEGS[1]+1.3,0.4)
bell(SEGS[2]+1.3); bell(SEGS[2]+2.8,0.35)
for i in range(4): chime(SEGS[3]+1.4+i*0.5)
wave(SEGS[4]+1.2); wave(SEGS[4]+2.4,0.25)
boom(SEGS[6]+0.5); boom(SEGS[6]+1.6,0.45); boom(SEGS[6]+2.7,0.35)
venv=np.convolve(np.abs(voice),np.ones(4800)/4800,'same'); duck=1-0.5*np.clip(venv/(venv.max()*.3),0,1)
mix=voice+mus*duck*0.36+sfx*0.5
sf.write('mix.wav',np.stack([mix/np.abs(mix).max()*0.89]*2,1),sr); print('ok',dur)
