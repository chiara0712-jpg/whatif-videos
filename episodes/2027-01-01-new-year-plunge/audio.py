import sys, json, numpy as np, soundfile as sf
sys.path.insert(0,'/home/claude/whatif-videos/kit'); import musicgen
TIM=json.load(open('timing.json')); SEGS=[0]+[a for a,_ in TIM[1:]]
sr=48000; v,vsr=sf.read('voice.wav',dtype='float32'); dur=len(v)/vsr; N=int(dur*sr); t=np.arange(N)/sr
voice=np.interp(t,np.arange(len(v))/vsr,v).astype(np.float32)
# brisk B-minor 126 bpm, i-VI-III-VII (new key/tempo for the channel), intensity rising
mus=np.asarray(musicgen.make(dur+3,bpm=126,root=59,prog=((0,3,7),(-4,0,3),(3,7,10),(-2,2,5)),rise=(0.55,1.0),seed=101),dtype=np.float32)
if mus.ndim>1: mus=mus.mean(1)
SR0=getattr(musicgen,'SR',44100)
if SR0!=sr: mus=np.interp(np.arange(N)*SR0/sr,np.arange(len(mus)),mus).astype(np.float32)
mus=np.pad(mus,(0,max(0,N-len(mus))))[:N]
rng=np.random.default_rng(101); sfx=np.zeros(N,np.float32)
def add(s,x,g):
    i=int(s*sr); n=min(len(x),N-i)
    if n>0 and i>=0: sfx[i:i+n]+=g*x[:n]
def noise(n,k): return np.convolve(rng.standard_normal(n),np.ones(k)/k,'same')
def whoosh(at):
    n=int(0.4*sr); tt=np.arange(n)/sr; add(at-0.18,noise(n,30)*np.sin(np.pi*tt/0.4)**2,0.45)
def splash(at,g=0.6):
    n=int(1.4*sr); tt=np.arange(n)/sr; x=noise(n,4)*np.exp(-tt*3.5)*np.minimum(1,tt/0.01)
    drops=rng.standard_normal(n)*(rng.random(n)<0.003)*np.exp(-tt*2); add(at,x+np.convolve(drops,np.ones(6)/6,'same')*2,g)
def waves(at,d,g=0.25):
    n=int(d*sr); tt=np.arange(n)/sr; add(at,noise(n,80)*(0.6+0.4*np.sin(2*np.pi*tt/2.6))*np.minimum(1,np.minimum(tt,d-tt)/0.3),g)
def heart(at,g=0.7):
    for d in (0,0.16):
        n=int(0.2*sr); tt=np.arange(n)/sr; add(at+d,np.sin(2*np.pi*55*tt)*np.exp(-tt*28),g*(1 if d==0 else 0.7))
def creak(at,g=0.25):
    n=int(0.7*sr); tt=np.arange(n)/sr; f=180+120*np.sin(tt*9); ph=np.cumsum(2*np.pi*f/sr)
    add(at,np.sign(np.sin(ph))*0.3*np.sin(np.pi*tt/0.7)*(rng.random(n)<0.2),g)
def tick(at,g=0.25):
    n=int(0.05*sr); tt=np.arange(n)/sr; add(at,np.sin(2*np.pi*2400*tt)*np.exp(-tt*120),g)
def hiss(at,d,g=0.25):
    n=int(d*sr); tt=np.arange(n)/sr; x=rng.standard_normal(n); x=x-np.convolve(x,np.ones(6)/6,'same'); add(at,x*np.sin(np.pi*tt/d),g)
for k in [0.5,1.0,1.5,2.0]: whoosh(k)
for c in SEGS[1:]: whoosh(c)
waves(0,SEGS[3],0.18); splash(SEGS[1]+2.6,0.5); splash(SEGS[1]+3.2,0.35)
splash(SEGS[2]+0.05,0.8)
for i in range(9): heart(SEGS[2]+1.2+i*0.42,0.55)
for i in range(6): heart(SEGS[3]+i*0.6,0.35*(1-i/7))
waves(SEGS[3],SEGS[4]-SEGS[3],0.15)
creak(SEGS[4]+0.8); creak(SEGS[4]+2.2,0.18)
for i in range(int((SEGS[6]-SEGS[5])/0.12)): tick(SEGS[5]+i*0.12,0.18)
hiss(SEGS[6]+2.6,1.6,0.2); splash(SEGS[6]+1.2,0.3)
splash(SEGS[7]+0.1,0.3)
venv=np.convolve(np.abs(voice),np.ones(4800)/4800,'same'); duck=1-0.5*np.clip(venv/(venv.max()*.3),0,1)
mix=voice+mus*duck*0.34+sfx*0.5
sf.write('mix.wav',np.stack([mix/np.abs(mix).max()*0.89]*2,1),sr); print('ok',dur)
