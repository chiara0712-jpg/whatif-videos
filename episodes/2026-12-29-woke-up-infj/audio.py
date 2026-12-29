import sys, numpy as np, soundfile as sf
sys.path.insert(0,'/home/claude/whatif-videos/kit'); sys.path.insert(0,'.'); import musicgen
from render3d import CUTS, EV, AB, cs, SEGS
sr=48000; v,vsr=sf.read('voice.wav',dtype='float32'); dur=len(v)/vsr; N=int(dur*sr); t=np.arange(N)/sr
voice=np.interp(t,np.arange(len(v))/vsr,v).astype(np.float32)
mus=np.asarray(musicgen.make_lofi(dur+3,bpm=84,root=51,prog=((0,3,7,10),(-4,0,3,7),(-7,-3,0,3),(-2,2,5,9)),seed=29,rise=(0.75,1.0)),dtype=np.float32)
if mus.ndim>1: mus=mus.mean(1)
msr=48000
mus=np.pad(mus,(0,max(0,N-len(mus))))[:N]
rng=np.random.default_rng(29); sfx=np.zeros(N,np.float32)
def add(s,x,g):
    i=int(s*sr)
    if i<0: x=x[-i:]; i=0
    n=min(len(x),N-i)
    if n>0: sfx[i:i+n]+=g*x[:n]
def whoosh(at):
    n=int(0.35*sr); x=np.convolve(rng.standard_normal(n),np.ones(40)/40,'same'); tt=np.arange(n)/sr; add(at-0.15,x*np.sin(np.pi*tt/0.35)**2,0.4)
def popsfx(at):
    n=int(0.12*sr); tt=np.arange(n)/sr; add(at,np.sin(2*np.pi*(500+900*tt/0.12)*tt)*np.exp(-tt*35),0.3)
def ting(at,f,g=0.2,d=6):
    n=int(1.0*sr); tt=np.arange(n)/sr; add(at,(np.sin(2*np.pi*f*tt)+0.5*np.sin(2*np.pi*f*2.76*tt))*np.exp(-tt*d),g)
def drip(at):
    n=int(0.09*sr); tt=np.arange(n)/sr; add(at,np.sin(2*np.pi*(1400-900*tt/0.09)*tt)*np.exp(-tt*45),0.22)
for c in CUTS: whoosh(c)
for a,*_ in EV: popsfx(a)
for a,*_ in AB: popsfx(a)
# soft rain bed under everything (filtered noise)
rain=np.convolve(rng.standard_normal(N),np.ones(6)/6,'same').astype(np.float32)*0.035
# alarm in the hook
for k in np.arange(0.05,1.35,0.11): n=int(0.06*sr); tt=np.arange(n)/sr; add(k,np.sign(np.sin(2*np.pi*1600*tt))*np.exp(-tt*30)*0.5,0.16)
# low thunder rumble when the vibe goes stormy
n=int(1.4*sr); x=np.convolve(rng.standard_normal(n),np.ones(300)/300,'same'); tt=np.arange(n)/sr; add(cs('Your roommate')+1.9,x*np.exp(-tt*2.5)*6,0.5)
# typing taps for the paragraph reply
for k in np.arange(cs('You reply')+0.2,cs('You reply')+1.5,0.07): drip(k)
# page flips
for j in range(3):
    n=int(0.22*sr); x=np.convolve(rng.standard_normal(n),np.ones(8)/8,'same'); tt=np.arange(n)/sr; add(cs('Three pages')+j*0.6,x*np.sin(np.pi*tt/0.22),0.3)
# leak drips
for k in np.arange(SEGS[5]+0.2,SEGS[6]-0.2,0.9): drip(k)
# door slam
n=int(0.5*sr); tt=np.arange(n)/sr; x=np.convolve(rng.standard_normal(n),np.ones(60)/60,'same')*np.exp(-tt*14)*5+np.sin(2*np.pi*70*tt)*np.exp(-tt*10); add(cs('You quietly')+0.6,x,0.6)
# rewind blips on replay + end chime
for j in range(3): ting(cs("You're still")+0.5+j*0.12,1800-j*300,0.1,12)
for j,f in enumerate([1244.5,1567.98,1864.66,2489.0]): ting(cs('And tomorrow')+0.3+j*0.18,f,0.1,3)
venv=np.convolve(np.abs(voice),np.ones(4800)/4800,'same'); duck=1-0.5*np.clip(venv/(venv.max()*.3),0,1)
mix=voice+mus*duck*0.42+sfx*0.5+rain
sf.write('mix.wav',np.stack([mix/np.abs(mix).max()*0.89]*2,1),sr); print('ok',dur)
