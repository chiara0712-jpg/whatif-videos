import sys, numpy as np, soundfile as sf
sys.path.insert(0,'/home/claude/whatif-videos/kit'); sys.path.insert(0,'.'); import musicgen
from render3d import CUTS, EV, AB, cs, SEGS
sr=48000; v,vsr=sf.read('voice.wav',dtype='float32')
if v.ndim>1: v=v.mean(1)
dur=len(v)/vsr+0.5; N=int(dur*sr); t=np.arange(N)/sr
voice=np.interp(t,np.arange(len(v))/vsr,v,right=0).astype(np.float32)
# tense D minor pulse, 120 bpm: i - VI - III - VII
mus=np.asarray(musicgen.make(dur+3,bpm=120,root=50,prog=((0,3,7),(-4,0,3),(3,7,10),(-2,2,5)),rise=(0.25,1.0),seed=41),dtype=np.float32)
if mus.ndim>1: mus=mus.mean(1)
mus=np.pad(mus,(0,max(0,N-len(mus))))[:N]
# music drops out at lights-out for 1 s, and dips under the vent twist
env=np.ones(N,np.float32); o=int(SEGS[2]*sr); env[o:o+int(1.0*sr)]=np.linspace(0.05,1,int(1.0*sr))
vs=int(SEGS[8]*sr); ve=int(SEGS[9]*sr); env[vs:ve]*=0.55; mus*=env
rng=np.random.default_rng(41); sfx=np.zeros(N,np.float32)
def add(s,x,g):
    i=int(s*sr)
    if i<0: x=x[-i:]; i=0
    n=min(len(x),N-i)
    if n>0: sfx[i:i+n]+=g*x[:n]
def noise(d,k=20): n=int(d*sr); return np.convolve(rng.standard_normal(n),np.ones(k)/k,'same')
def whoosh(at,g=0.45): x=noise(0.35,40); tt=np.arange(len(x))/sr; add(at-0.15,x*np.sin(np.pi*tt/0.35)**2,g)
def popsfx(at): n=int(0.12*sr); tt=np.arange(n)/sr; add(at,np.sin(2*np.pi*(500+900*tt/0.12)*tt)*np.exp(-tt*35),0.3)
def ting(at,f,g=0.2,d=6): n=int(1.0*sr); tt=np.arange(n)/sr; add(at,(np.sin(2*np.pi*f*tt)+0.5*np.sin(2*np.pi*f*2.76*tt))*np.exp(-tt*d),g)
def boom(at,g=0.8,f0=70): n=int(1.2*sr); tt=np.arange(n)/sr; add(at,np.sin(2*np.pi*(f0-30*tt)*tt)*np.exp(-tt*3.5)+0.3*noise(1.2,60)*np.exp(-tt*5),g)
for c in CUTS: whoosh(c)
for a,*_ in EV: popsfx(a)
for a,*_ in AB: popsfx(a)
boom(0.35,0.9)  # sun vanishes
for k in np.arange(SEGS[1],SEGS[2]-0.05,0.25): n=int(0.03*sr); tt=np.arange(n)/sr; add(k,np.sin(2*np.pi*2400*tt)*np.exp(-tt*90),0.35)  # countdown ticks
n=int(0.9*sr); tt=np.arange(n)/sr; add(SEGS[2],np.sin(2*np.pi*(400*tt-180*tt**2))*np.exp(-tt*2.5),0.4)  # power-down
whoosh(SEGS[3]+0.9,0.8)
w=noise(SEGS[7]-SEGS[4],200); w*=np.linspace(0.3,1,len(w)); add(SEGS[4],w,0.9)  # cold wind
n=int(0.5*sr); tt=np.arange(n)/sr; add(SEGS[5]+0.4,np.sin(2*np.pi*(150+60*np.sin(tt*30))*tt)*np.sin(np.pi*tt/0.5),0.15)  # freezer creak
x=noise(0.4,3); tt=np.arange(len(x))/sr; add(SEGS[6]+0.15,x*np.exp(-tt*9),0.6); ting(SEGS[6]+0.2,3200,0.12,12)  # ice crack
for k in range(14): n=int(0.08*sr); tt=np.arange(n)/sr; f=500+rng.random()*700; add(SEGS[8]+k*0.17,np.sin(2*np.pi*(f+f*tt*8)*tt)*np.sin(np.pi*tt/0.08),0.15)  # bubbles
back=sum([0]); e=int((SEGS[9])*sr)
x=noise(0.9,8); tt=np.arange(len(x))/sr; add(dur-1.15-0.9,x*(tt/0.9)**2,0.5)  # rewind swell into loop
for j,f in enumerate([587.33,739.99,880.0,1174.66]): ting(dur-1.15+j*0.06,f,0.08,4)
venv=np.convolve(np.abs(voice),np.ones(4800)/4800,'same'); duck=1-0.5*np.clip(venv/(venv.max()*.3),0,1)
mix=voice+mus*duck*0.42+sfx*0.5
sf.write('mix.wav',np.stack([mix/np.abs(mix).max()*0.89]*2,1),sr); print('ok',dur)
