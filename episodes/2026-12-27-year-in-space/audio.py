import sys, numpy as np, soundfile as sf
sys.path.insert(0,'/home/claude/whatif-videos/kit'); sys.path.insert(0,'.'); import musicgen
from render3d import CUTS, EV, AB, cs, SEGS
sr=48000; v,vsr=sf.read('voice.wav',dtype='float32')
if v.ndim>1: v=v.mean(1)
dur=len(v)/vsr+0.9; N=int(dur*sr); t=np.arange(N)/sr
voice=np.interp(t,np.arange(len(v))/vsr,v,right=0).astype(np.float32)
# spacey lofi in D, 92 bpm: Dmaj9 - Bm9 - Gmaj7 - A6sus
mus=np.asarray(musicgen.make_lofi(dur+3,bpm=92,root=50,prog=((0,4,7,14),(-3,0,4,11),(-7,-3,0,4),(-5,-3,2,7)),seed=27,rise=(0.75,1.0)),dtype=np.float32)
if mus.ndim>1: mus=mus.mean(1)
mus=np.pad(mus,(0,max(0,N-len(mus))))[:N]
rng=np.random.default_rng(27); sfx=np.zeros(N,np.float32)
def add(s,x,g):
    i=int(s*sr)
    if i<0: x=x[-i:]; i=0
    n=min(len(x),N-i)
    if n>0: sfx[i:i+n]+=g*x[:n]
def whoosh(at,g=0.45):
    n=int(0.35*sr); x=np.convolve(rng.standard_normal(n),np.ones(40)/40,'same'); tt=np.arange(n)/sr; add(at-0.15,x*np.sin(np.pi*tt/0.35)**2,g)
def popsfx(at):
    n=int(0.12*sr); tt=np.arange(n)/sr; add(at,np.sin(2*np.pi*(500+900*tt/0.12)*tt)*np.exp(-tt*35),0.3)
def ting(at,f,g=0.2,d=6):
    n=int(1.0*sr); tt=np.arange(n)/sr; add(at,(np.sin(2*np.pi*f*tt)+0.5*np.sin(2*np.pi*f*2.76*tt))*np.exp(-tt*d),g)
def bloop(at,f0=300,f1=900,g=0.25):
    n=int(0.16*sr); tt=np.arange(n)/sr; add(at,np.sin(2*np.pi*(f0+(f1-f0)*(tt/0.16)**2)*tt)*np.sin(np.pi*tt/0.16),g)
def thud(at,g=0.6):
    n=int(0.4*sr); tt=np.arange(n)/sr; add(at,np.sin(2*np.pi*(90-40*tt)*tt)*np.exp(-tt*9),g)
for c in CUTS: whoosh(c)
for a,*_ in EV: popsfx(a)
for a,*_ in AB: popsfx(a)
# hook: soft airlock hiss + space shimmer
n=int(1.2*sr); x=np.convolve(rng.standard_normal(n),np.ones(6)/6,'same'); tt=np.arange(n)/sr; add(0.0,x*np.exp(-tt*2.5)*0.25,0.5)
# coffee pour + wobbling blob bloops
pr=cs('You pour'); n=int(0.6*sr); x=np.convolve(rng.standard_normal(n),np.ones(20)/20,'same'); tt=np.arange(n)/sr; add(pr+0.1,x*np.sin(np.pi*tt/0.6),0.3)
for k in range(5): bloop(pr+0.9+k*0.55,250+60*k,700+80*k,0.18)
# 16 sunrises: rising chime per sunrise
for k in range(16): ting(SEGS[2]+k*0.31,880*2**(k/24),0.07,10)
# water drips
for k in range(7): bloop(SEGS[3]+0.4+k*0.7,600,1500,0.14)
# treadmill steps
for k in np.arange(SEGS[4]+0.1,SEGS[5]-0.2,np.pi/9): thud(k,0.18)
# calendar page flips
for j in range(9):
    n=int(0.12*sr); x=np.convolve(rng.standard_normal(n),np.ones(6)/6,'same'); tt=np.arange(n)/sr; add(SEGS[6]+0.25+j*0.14,x*np.sin(np.pi*tt/0.12),0.25)
# stretch creak (rising tone)
n=int(1.3*sr); tt=np.arange(n)/sr; add(SEGS[7]+0.3,np.sin(2*np.pi*(180*tt+120*tt**2))*np.sin(np.pi*tt/1.3)*0.5,0.18)
# landing thud + falling objects
thud(SEGS[8]+0.33,0.9)
for j in range(13): ting(SEGS[8]+0.4+j*0.03+rng.random()*0.08,500+rng.random()*900,0.05,25)
# end sparkle + whoosh back to orbit
for j,f in enumerate([1174.66,1479.98,1760.0,2349.3]): ting(SEGS[9]+0.4+j*0.18,f,0.1,3)
whoosh(cs('is go back')+1.0,0.6)
venv=np.convolve(np.abs(voice),np.ones(4800)/4800,'same'); duck=1-0.5*np.clip(venv/(venv.max()*.3),0,1)
mix=voice+mus*duck*0.4+sfx*0.5
fade=np.clip((N-np.arange(N))/(0.4*sr),0,1); mix=mix*np.where(np.arange(N)>N-0.4*sr,fade,1)
sf.write('mix.wav',np.stack([mix/np.abs(mix).max()*0.89]*2,1),sr); print('ok',dur)
