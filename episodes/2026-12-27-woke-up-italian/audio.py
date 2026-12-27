import sys, numpy as np, soundfile as sf
sys.path.insert(0,'/home/claude/whatif-videos/kit'); sys.path.insert(0,'.'); import musicgen
from render3d import CUTS, EV, AB, cs, SEGS
sr=48000; v,vsr=sf.read('voice.wav',dtype='float32')
if v.ndim>1: v=v.mean(1)
dur=len(v)/vsr+0.4; N=int(dur*sr); t=np.arange(N)/sr
voice=np.interp(t,np.arange(len(v))/vsr,v,right=0).astype(np.float32)
# plucked mandolin-style tune in G major, 124 bpm (major from bar 1)
mus=np.asarray(musicgen.make_medieval(dur+3,bpm=124,root=55,bright_at=0.0,seed=12),dtype=np.float32)
if mus.ndim>1: mus=mus.mean(1)
msr=getattr(musicgen,'SR',sr); mus=np.interp(np.arange(N)/sr,np.arange(len(mus))/msr,mus).astype(np.float32)
rng=np.random.default_rng(12); sfx=np.zeros(N,np.float32)
def add(s,x,g):
    i=int(s*sr)
    if i<0: x=x[-i:]; i=0
    n=min(len(x),N-i)
    if n>0: sfx[i:i+n]+=g*x[:n]
def noise(d,k=20): n=int(d*sr); return np.convolve(rng.standard_normal(n),np.ones(k)/k,'same')
def whoosh(at,g=0.45): x=noise(0.35,40); tt=np.arange(len(x))/sr; add(at-0.15,x*np.sin(np.pi*tt/0.35)**2,g)
def popsfx(at): n=int(0.12*sr); tt=np.arange(n)/sr; add(at,np.sin(2*np.pi*(500+900*tt/0.12)*tt)*np.exp(-tt*35),0.3)
def ting(at,f,g=0.2,d=6): n=int(1.0*sr); tt=np.arange(n)/sr; add(at,(np.sin(2*np.pi*f*tt)+0.5*np.sin(2*np.pi*f*2.76*tt))*np.exp(-tt*d),g)
def thud(at,g=0.3): n=int(0.15*sr); tt=np.arange(n)/sr; add(at,np.sin(2*np.pi*(180-80*tt)*tt)*np.exp(-tt*25),g)
for c in CUTS: whoosh(c)
for a,*_ in EV: popsfx(a)
for a,*_ in AB: popsfx(a)
# hook: moka gurgle + confetti pop
for k in range(6): n=int(0.09*sr); tt=np.arange(n)/sr; f=300+rng.random()*300; add(0.1+k*0.22,np.sin(2*np.pi*(f+f*tt*6)*tt)*np.sin(np.pi*tt/0.09),0.18)
x=noise(0.25,4); tt=np.arange(len(x))/sr; add(0.05,x*np.exp(-tt*14),0.5)
# espresso machine hiss + cup clink
x=noise(1.0,3); tt=np.arange(len(x))/sr; add(SEGS[1]+0.2,x*np.sin(np.pi*tt/1.0)*0.6,0.35); ting(cs('Gone in')+0.4,2600,0.12,14)
# eyes pops
for j in range(6): popsfx(cs('People will')+j*0.08)
# pasta packets dropping
for j in range(23): thud(cs('About twenty')+1.6*(j/23)+0.05,0.18)
# nope buzzer
n=int(0.35*sr); tt=np.arange(n)/sr; add(cs('Nope'),np.sign(np.sin(2*np.pi*140*tt))*np.exp(-tt*4)*0.5,0.25)
# clock dings
ting(cs('Nine.'),1568,0.18,4); ting(cs('Nine.')+0.12,2093,0.14,4)
# spaghetti snap
x=noise(0.06,2); tt=np.arange(len(x))/sr; add(cs('A: breaking')+0.5,x*np.exp(-tt*60),0.7)
# end chime into loop
for j,f in enumerate([783.99,987.77,1174.66,1567.98]): ting(cs('Comment it')+j*0.1,f,0.1,4)
venv=np.convolve(np.abs(voice),np.ones(4800)/4800,'same'); duck=1-0.5*np.clip(venv/(venv.max()*.3),0,1)
mix=voice+mus*duck*0.55+sfx*0.5
sf.write('mix.wav',np.stack([mix/np.abs(mix).max()*0.89]*2,1),sr); print('ok',dur)
