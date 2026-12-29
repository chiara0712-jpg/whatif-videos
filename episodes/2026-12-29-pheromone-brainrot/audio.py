import sys, json, numpy as np, soundfile as sf
sys.path.insert(0,'/home/claude/whatif-videos/kit'); import musicgen
CH=json.load(open('chunks.json')); TIM=json.load(open('timing.json')); SEGS=[0]+[a for a,_ in TIM[1:]]; SIM=json.load(open('sim.json'))
cs=lambda k:[c[2] for c in CH if c[1].startswith(k)][0]
sr=48000; v,vsr=sf.read('voice.wav',dtype='float32'); dur=len(v)/vsr; N=int(dur*sr); t=np.arange(N)/sr
voice=np.interp(t,np.arange(len(v))/vsr,v).astype(np.float32)
mus=np.asarray(musicgen.make(dur+3,bpm=140,root=57,prog=((0,3,7),(-4,0,3),(-7,-3,0),(-2,2,5)),rise=(0.0,1.0),seed=77),dtype=np.float32)
if mus.ndim>1: mus=mus.mean(1)
mus=np.pad(mus,(0,max(0,N-len(mus))))[:N]
rng=np.random.default_rng(77); sfx=np.zeros(N,np.float32)
def add(s,x,g):
    i=int(s*sr)
    if i<0: x=x[-i:]; i=0
    n=min(len(x),N-i)
    if n>0: sfx[i:i+n]+=g*x[:n]
def whoosh(at):
    n=int(0.3*sr); x=np.convolve(rng.standard_normal(n),np.ones(40)/40,'same'); tt=np.arange(n)/sr; add(at-0.12,x*np.sin(np.pi*tt/0.3)**2,0.5)
def pop(at,f=500,g=0.3):
    n=int(0.12*sr); tt=np.arange(n)/sr; add(at,np.sin(2*np.pi*(f+900*tt/0.12)*tt)*np.exp(-tt*35),g)
def ting(at,f,g):
    n=int(0.5*sr); tt=np.arange(n)/sr; add(at,(np.sin(2*np.pi*f*tt)+0.4*np.sin(2*np.pi*f*2*tt))*np.exp(-tt*9),g)
for c in SEGS[1:]: whoosh(c)
# ring break chimes, pentatonic rising per generation
scale=[523.25,587.33,659.25,783.99,880.0,1046.5,1174.66,1318.5,1568,1760]
for b in SIM['breaks']: ting(b[0],scale[b[1]%10],0.16)
# scene stingers
for k in range(12): pop(cs('Germs')+0.4+k*0.06,700+40*k,0.1)
for k in range(6): pop(SEGS[4]+0.4+k*0.3,300,0.3)
z=cs('Zero'); n=int(0.9*sr); tt=np.arange(n)/sr; add(z,np.sign(np.sin(2*np.pi*(220-90*tt)*tt))*np.exp(-tt*2.5)*0.5,0.35)
n=int(0.4*sr); tt=np.arange(n)/sr; add(0.05,np.sin(2*np.pi*60*tt)*np.exp(-tt*8),0.6)
venv=np.convolve(np.abs(voice),np.ones(4800)/4800,'same'); duck=1-0.45*np.clip(venv/(venv.max()*.3),0,1)
mix=voice*1.1+mus*duck*0.45+sfx*0.55
sf.write('mix.wav',np.stack([mix/np.abs(mix).max()*0.89]*2,1),sr); print('ok',dur)
