import sys, numpy as np, soundfile as sf
sys.path.insert(0,'/home/claude/whatif-videos/kit'); sys.path.insert(0,'.'); import musicgen
from render3d import CUTS, EV, AB, cs, SEGS
sr=48000; v,vsr=sf.read('voice.wav',dtype='float32'); dur=len(v)/vsr; N=int(dur*sr); t=np.arange(N)/sr
voice=np.interp(t,np.arange(len(v))/vsr,v).astype(np.float32)
mus=np.asarray(musicgen.make(dur+3,bpm=96,root=58,prog=((0,4,7),(-3,0,4),(-7,-3,0),(-5,-1,2)),rise=(0.55,1.0),seed=26),dtype=np.float32)
if mus.ndim>1: mus=mus.mean(1)
mus=np.pad(mus,(0,max(0,N-len(mus))))[:N]
rng=np.random.default_rng(26); sfx=np.zeros(N,np.float32)
def add(s,x,g):
    i=int(s*sr)
    if i<0: x=x[-i:]; i=0
    n=min(len(x),N-i)
    if n>0: sfx[i:i+n]+=g*x[:n]
def whoosh(at):
    n=int(0.35*sr); x=np.convolve(rng.standard_normal(n),np.ones(40)/40,'same'); tt=np.arange(n)/sr; add(at-0.15,x*np.sin(np.pi*tt/0.35)**2,0.45)
def popsfx(at):
    n=int(0.12*sr); tt=np.arange(n)/sr; add(at,np.sin(2*np.pi*(500+900*tt/0.12)*tt)*np.exp(-tt*35),0.3)
def ting(at,f,g=0.2,d=6):
    n=int(1.0*sr); tt=np.arange(n)/sr; add(at,(np.sin(2*np.pi*f*tt)+0.5*np.sin(2*np.pi*f*2.76*tt))*np.exp(-tt*d),g)
for c in CUTS: whoosh(c)
for a,*_ in EV: popsfx(a)
for a,*_ in AB: popsfx(a)
# alarm ring in hook
for k in np.arange(0.05,1.35,0.11): n=int(0.06*sr); tt=np.arange(n)/sr; add(k,np.sign(np.sin(2*np.pi*1800*tt))*np.exp(-tt*30)*0.5,0.18)
# mug clinks (dishes beat), card swishes, pen scratch
for j in range(9): ting(SEGS[2]+0.6+j*0.38,1350+70*(j%3),0.13,14)
for j in range(4):
    n=int(0.25*sr); x=np.convolve(rng.standard_normal(n),np.ones(8)/8,'same'); tt=np.arange(n)/sr; add(SEGS[4]+1.1+j*0.6,x*np.sin(np.pi*tt/0.25),0.25)
# sign flip + coin tings + end sparkle chime
whoosh(cs('You said yes')+0.1)
for k in np.arange(SEGS[8],SEGS[9]-0.2,1.4): ting(k,2300,0.12,9)
for j,f in enumerate([1174.66,1396.91,1760.0,2093.0]): ting(SEGS[9]+0.3+j*0.18,f,0.12,3)
venv=np.convolve(np.abs(voice),np.ones(4800)/4800,'same'); duck=1-0.5*np.clip(venv/(venv.max()*.3),0,1)
mix=voice+mus*duck*0.4+sfx*0.5
sf.write('mix.wav',np.stack([mix/np.abs(mix).max()*0.89]*2,1),sr); print('ok',dur)
