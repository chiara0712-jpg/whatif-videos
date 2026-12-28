import sys, numpy as np, soundfile as sf
sys.path.insert(0,'/home/claude/whatif-videos/kit'); sys.path.insert(0,'.'); import musicgen
from render3d import CUTS, EV, AB, cs, SEGS
sr=48000; v,vsr=sf.read('voice.wav',dtype='float32'); dur=len(v)/vsr; N=int(dur*sr); t=np.arange(N)/sr
voice=np.interp(t,np.arange(len(v))/vsr,v).astype(np.float32)
mus=np.asarray(musicgen.make(dur+3,bpm=108,root=53,prog=((0,4,7),(-5,-1,2),(-3,0,4),(-7,-3,0)),rise=(0.5,1.0),seed=41),dtype=np.float32)
if mus.ndim>1: mus=mus.mean(1)
mus=np.pad(mus,(0,max(0,N-len(mus))))[:N]
rng=np.random.default_rng(41); sfx=np.zeros(N,np.float32)
def add(s,x,g):
    i=int(s*sr)
    if i<0: x=x[-i:]; i=0
    n=min(len(x),N-i)
    if n>0: sfx[i:i+n]+=g*x[:n]
def noise(L,sm=20): return np.convolve(rng.standard_normal(int(L*sr)),np.ones(sm)/sm,'same')
def whoosh(at):
    n=int(0.35*sr); x=noise(0.35,40); tt=np.arange(n)/sr; add(at-0.15,x*np.sin(np.pi*tt/0.35)**2,0.45)
def popsfx(at):
    n=int(0.12*sr); tt=np.arange(n)/sr; add(at,np.sin(2*np.pi*(500+900*tt/0.12)*tt)*np.exp(-tt*35),0.3)
def ting(at,f,g=0.2,d=6):
    n=int(1.0*sr); tt=np.arange(n)/sr; add(at,(np.sin(2*np.pi*f*tt)+0.5*np.sin(2*np.pi*f*2.76*tt))*np.exp(-tt*d),g)
def squelch(at,g=0.25):
    n=int(0.18*sr); tt=np.arange(n)/sr; add(at,np.sin(2*np.pi*(320-220*tt/0.18)*tt+3*np.sin(2*np.pi*30*tt))*np.exp(-tt*14),g)
for c in CUTS: whoosh(c)
for a,*_ in EV: popsfx(a)
for a,*_ in AB: popsfx(a)
# padlock clank + key toss
ting(SEGS[0]+0.45,820,0.3,18); ting(SEGS[0]+0.5,1240,0.2,22); whoosh(SEGS[0]+2.15)
# sniffs
for k in (0.4,0.9): x=noise(0.22,6); tt=np.arange(len(x))/sr; add(SEGS[1]+k+0.3,x*np.sin(np.pi*tt/0.22)**2,0.18)
# bacteria pops (squelchy)
for j in range(12): squelch(cs('The bacteria')+j*0.1,0.12)
# fly buzz from month two
for s0,s1 in [(SEGS[4],SEGS[6]),(SEGS[7],SEGS[8])]:
    n=int((s1-s0)*sr); tt=np.arange(n)/sr; f=190+25*np.sin(2*np.pi*0.7*tt)+12*np.sin(2*np.pi*3.1*tt); ph=2*np.pi*np.cumsum(f)/sr
    env=np.minimum(1,tt/0.5)*np.minimum(1,(s1-s0-tt)/0.4); add(s0,np.sign(np.sin(ph))*0.3*env*(0.6+0.4*np.sin(2*np.pi*0.4*tt)),0.05)
# mushrooms sprouting
for j in range(10): squelch(SEGS[4]+0.5+j*0.12,0.18)
# hose spray
x=noise(cs('Comment A')-cs('B: the garden')-0.2+0.6,3); tt=np.arange(len(x))/sr; add(cs('B: the garden')+0.2,x*np.minimum(1,tt/0.1)*np.minimum(1,(tt[-1]-tt)/0.2),0.12)
# calendar drops
for j,f in enumerate([1318.5,1568.0,2093.0]): ting(cs('Dermatologists')+0.5+j*0.45,f,0.14,7)
# end: door reach squeak
ting(cs('You finally')+0.4,1650,0.06,10)
venv=np.convolve(np.abs(voice),np.ones(4800)/4800,'same'); duck=1-0.5*np.clip(venv/(venv.max()*.3),0,1)
mix=voice+mus*duck*0.4+sfx*0.5
sf.write('mix.wav',np.stack([mix/np.abs(mix).max()*0.89]*2,1),sr); print('ok',dur)
