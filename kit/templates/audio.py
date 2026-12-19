import sys, numpy as np, soundfile as sf
sys.path.insert(0,'/home/claude/whatif-videos/kit'); sys.path.insert(0,'.'); import musicgen
from render3d import CUTS, EV, AB, cs, SEGS
sr=48000; v,vsr=sf.read('voice.wav',dtype='float32'); dur=len(v)/vsr; N=int(dur*sr); t=np.arange(N)/sr
voice=np.interp(t,np.arange(len(v))/vsr,v).astype(np.float32)
mus=np.asarray(musicgen.make_lofi(dur+3),dtype=np.float32)
if mus.ndim>1: mus=mus.mean(1)
mus=np.pad(mus,(0,max(0,N-len(mus))))[:N]
rng=np.random.default_rng(9); sfx=np.zeros(N,np.float32)
def add(s,x,g):
    i=int(s*sr)
    if i<0: x=x[-i:]; i=0
    n=min(len(x),N-i)
    if n>0: sfx[i:i+n]+=g*x[:n]
def whoosh(at):
    n=int(0.35*sr); x=np.convolve(rng.standard_normal(n),np.ones(40)/40,'same'); tt=np.arange(n)/sr; add(at-0.15,x*np.sin(np.pi*tt/0.35)**2,0.5)
def popsfx(at):
    n=int(0.12*sr); tt=np.arange(n)/sr; add(at,np.sin(2*np.pi*(500+900*tt/0.12)*tt)*np.exp(-tt*35),0.35)
def chime(at,fs,g=0.3,L=1.6):
    n=int(L*sr); tt=np.arange(n)/sr; add(at,sum(np.sin(2*np.pi*f*tt) for f in fs)*np.exp(-tt*2.5)/len(fs),g)
for c in CUTS: whoosh(c)
for a,*_ in EV: popsfx(a)
for a,*_ in AB: popsfx(a)
for k in np.arange(0.2,3.0,1.0): n=int(0.03*sr); tt=np.arange(n)/sr; add(k,np.sin(2*np.pi*2400*tt)*np.exp(-tt*200),0.2)  # clock ticks
for k in np.arange(43.3,dur,1.0): n=int(0.03*sr); tt=np.arange(n)/sr; add(k,np.sin(2*np.pi*2400*tt)*np.exp(-tt*200),0.2)
for k in np.arange(SEGS[3]+0.55*2.1,SEGS[4],2.1): n=int(0.25*sr); tt=np.arange(n)/sr; add(k,np.sin(2*np.pi*(200-120*tt/0.25)*tt)*np.exp(-tt*8),0.25)  # head-drop thunk
n=int(2.5*sr); tt=np.arange(n)/sr; add(SEGS[4],np.sin(2*np.pi*(220+30*np.sin(2*np.pi*3*tt))*tt)*np.sin(np.pi*tt/2.5)*0.5,0.25)  # eerie wobble
chime(cs('Eleven days'),[523.25,659.25,783.99,1046.5],0.3,1.8)
n=int(0.5*sr); tt=np.arange(n)/sr; add(cs('Too dangerous'),np.sign(np.sin(2*np.pi*140*tt))*0.4*np.exp(-tt*3),0.25)
venv=np.convolve(np.abs(voice),np.ones(4800)/4800,'same'); duck=1-0.5*np.clip(venv/(venv.max()*.3),0,1)
mix=voice+mus*duck*0.42+sfx*0.5
sf.write('mix.wav',np.stack([mix/np.abs(mix).max()*0.89]*2,1),sr); print('ok',dur)
