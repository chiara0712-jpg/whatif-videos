import sys, json, numpy as np, soundfile as sf
sys.path.insert(0,'/home/claude/whatif-videos/kit'); import musicgen
TIM=json.load(open('timing.json')); SEGS=[0]+[a for a,_ in TIM[1:]]
sr=48000; v,vsr=sf.read('voice.wav',dtype='float32'); dur=len(v)/vsr; N=int(dur*sr); t=np.arange(N)/sr
voice=np.interp(t,np.arange(len(v))/vsr,v).astype(np.float32)
# epic-but-light F#-minor 100 bpm, i-iv-VI-V (new key/tempo/progression for the channel), rising to the summit
mus=np.asarray(musicgen.make(dur+3,bpm=100,root=54,prog=((0,3,7),(5,8,12),(-4,0,3),(-5,-1,2)),rise=(0.45,1.0),seed=202),dtype=np.float32)
if mus.ndim>1: mus=mus.mean(1)
SR0=getattr(musicgen,'SR',44100)
if SR0!=sr: mus=np.interp(np.arange(N)*SR0/sr,np.arange(len(mus)),mus).astype(np.float32)
mus=np.pad(mus,(0,max(0,N-len(mus))))[:N]
rng=np.random.default_rng(202); sfx=np.zeros(N,np.float32)
def add(s,x,g):
    i=int(s*sr); n=min(len(x),N-i)
    if n>0 and i>=0: sfx[i:i+n]+=g*x[:n]
def noise(n,k): return np.convolve(rng.standard_normal(n),np.ones(k)/k,'same')
def whoosh(at):
    n=int(0.4*sr); tt=np.arange(n)/sr; add(at-0.18,noise(n,30)*np.sin(np.pi*tt/0.4)**2,0.45)
def wind(at,d,g):
    n=int(d*sr); tt=np.arange(n)/sr; add(at,noise(n,60)*(0.55+0.45*np.sin(2*np.pi*tt/3.1)*np.sin(2*np.pi*tt/1.7))*np.minimum(1,np.minimum(tt,d-tt)/0.3),g)
def crunch(at,g=0.3):
    n=int(0.16*sr); tt=np.arange(n)/sr; x=rng.standard_normal(n)*(rng.random(n)<0.35); add(at,np.convolve(x,np.ones(3)/3,'same')*np.exp(-tt*22),g)
def clank(at,g=0.35):
    n=int(0.6*sr); tt=np.arange(n)/sr; add(at,(np.sin(2*np.pi*1320*tt)+0.6*np.sin(2*np.pi*2210*tt)+0.4*np.sin(2*np.pi*3170*tt))*np.exp(-tt*9),g)
def breathe(at,g=0.35,d=0.5):
    n=int(d*sr); tt=np.arange(n)/sr; x=noise(n,8); add(at,x*np.sin(np.pi*tt/d)**2,g)
def hiss(at,d,g=0.2):
    n=int(d*sr); tt=np.arange(n)/sr; x=rng.standard_normal(n); x=x-np.convolve(x,np.ones(6)/6,'same'); add(at,x*np.sin(np.pi*tt/d),g)
def ching(at,g=0.4):
    n=int(0.9*sr); tt=np.arange(n)/sr; add(at,(np.sin(2*np.pi*2093*tt)+np.sin(2*np.pi*2637*tt)*(tt>0.08))*np.exp(-tt*5),g)
for k in [0.5,1.0,1.5,2.0]: whoosh(k)
for c in SEGS[1:]: whoosh(c)
wind(0,SEGS[3],0.12); ching(SEGS[1]+0.7,0.35)
for i in range(int((SEGS[3]-SEGS[1])/0.42)): crunch(SEGS[1]+0.2+i*0.42,0.22)
for i in range(6): clank(SEGS[3]+0.6+i*0.55,0.18*(1 if i%2 else 0.7))
wind(SEGS[3],SEGS[4]-SEGS[3],0.1)
wind(SEGS[4],SEGS[7]-SEGS[4],0.28)
for i in range(int((SEGS[5]-SEGS[4])/0.9)): breathe(SEGS[4]+0.3+i*0.9,0.3)
for i in range(int((SEGS[6]-SEGS[5])/0.75)): crunch(SEGS[5]+0.2+i*0.75,0.25); 
for i in range(3): hiss(SEGS[6]+0.2+i*0.8,0.5,0.15)
for i in range(6): breathe(SEGS[6]+2.5+i*0.4,0.38,0.35)
wind(SEGS[7],dur-SEGS[7],0.14)
venv=np.convolve(np.abs(voice),np.ones(4800)/4800,'same'); duck=1-0.5*np.clip(venv/(venv.max()*.3),0,1)
mix=voice+mus*duck*0.34+sfx*0.5
sf.write('mix.wav',np.stack([mix/np.abs(mix).max()*0.89]*2,1),sr); print('ok',dur)
