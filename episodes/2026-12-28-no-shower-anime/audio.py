import sys, json, numpy as np, soundfile as sf
sys.path.insert(0,'/home/claude/whatif-videos/kit'); import musicgen
SEGS=[0, 3.68, 7.98, 12.54, 17.41, 21.31, 26.44, 30.54]
CH=json.load(open('chunks.json'))
def cs(k): return next(c[2] for c in CH if c[1].startswith(k))
sr=48000; v,vsr=sf.read('voice.wav',dtype='float32'); dur=len(v)/vsr; N=int(dur*sr); t=np.arange(N)/sr
voice=np.interp(t,np.arange(len(v))/vsr,v).astype(np.float32)
mus=np.asarray(musicgen.make(dur+3,bpm=112,root=53,prog=((0,4,7),(-5,-1,2),(-3,0,4),(-7,-3,0)),rise=(0.4,1.0),seed=52),dtype=np.float32)
if mus.ndim>1: mus=mus.mean(1)
mus=np.pad(mus,(0,max(0,N-len(mus))))[:N]
rng=np.random.default_rng(52); sfx=np.zeros(N,np.float32)
def add(s,x,g):
    i=int(s*sr)
    if i<0: x=x[-i:]; i=0
    n=min(len(x),N-i)
    if n>0: sfx[i:i+n]+=g*x[:n]
def noise(L,k=20): return np.convolve(rng.standard_normal(int(L*sr)),np.ones(k)/k,'same')
def whoosh(at):
    n=int(0.3*sr); x=noise(0.3,30); tt=np.arange(n)/sr; add(at-0.1,x*np.sin(np.pi*tt/0.3)**2,0.5)
def popsfx(at):
    n=int(0.12*sr); tt=np.arange(n)/sr; add(at,np.sin(2*np.pi*(500+900*tt/0.12)*tt)*np.exp(-tt*35),0.3)
def ting(at,f,g=0.2,d=6):
    n=int(1.0*sr); tt=np.arange(n)/sr; add(at,(np.sin(2*np.pi*f*tt)+0.5*np.sin(2*np.pi*f*2.76*tt))*np.exp(-tt*d),g)
def squelch(at,g=0.2):
    n=int(0.18*sr); tt=np.arange(n)/sr; add(at,np.sin(2*np.pi*(320-220*tt/0.18)*tt+3*np.sin(2*np.pi*30*tt))*np.exp(-tt*14),g)
for c in SEGS[1:]: whoosh(c); popsfx(c+0.05)
ting(0.45,820,0.3,18); ting(0.5,1240,0.2,22); popsfx(0.8); whoosh(2.15)
bt=cs('Then the bacteria')+1.0
for j in range(12): squelch(bt+j*0.09,0.13)
for j in range(8): squelch(SEGS[4]+0.5+j*0.13,0.18)
s0,s1=SEGS[4],SEGS[7]
n=int((s1-s0)*sr); tt=np.arange(n)/sr; f=190+25*np.sin(2*np.pi*0.7*tt)+12*np.sin(2*np.pi*3.1*tt); ph=2*np.pi*np.cumsum(f)/sr
env=np.minimum(1,tt/0.5)*np.minimum(1,(s1-s0-tt)/0.4); add(s0,np.sign(np.sin(ph))*0.3*env*(0.6+0.4*np.sin(2*np.pi*0.4*tt)),0.045)
ct=cs('Comment')
for k in np.arange(SEGS[7]+0.1,ct,1/14): m=int(0.02*sr); x=np.arange(m)/sr; add(k,np.sin(2*np.pi*2200*x)*np.exp(-x*250),0.12)
ting(ct,1568,0.2,5); ting(ct+0.12,2093,0.15,5)
whoosh(dur-0.9)
venv=np.convolve(np.abs(voice),np.ones(4800)/4800,'same'); duck=1-0.5*np.clip(venv/(venv.max()*.3),0,1)
mix=voice+mus*duck*0.4+sfx*0.5
sf.write('mix.wav',np.stack([mix/np.abs(mix).max()*0.89]*2,1),sr); print('ok',dur)
