import sys, json, numpy as np, soundfile as sf
sys.path.insert(0,'/home/claude/whatif-videos/kit'); import musicgen
CH=json.load(open('chunks.json')); SEGS=[0, 4.501, 8.479, 10.999, 14.857, 18.999, 24.648]
cs=lambda k:[c[2] for c in CH if c[1].startswith(k)][0]
sr=48000; v,vsr=sf.read('voice.wav',dtype='float32'); dur=len(v)/vsr; N=int(dur*sr); t=np.arange(N)/sr
voice=np.interp(t,np.arange(len(v))/vsr,v).astype(np.float32)
mus=np.asarray(musicgen.make(dur+3,bpm=122,root=55,prog=((0,3,7),(-4,0,3),(-2,2,5),(-7,-3,0)),rise=(0.35,1.0),seed=41),dtype=np.float32)
if mus.ndim>1: mus=mus.mean(1)
mus=np.pad(mus,(0,max(0,N-len(mus))))[:N]
rng=np.random.default_rng(41); sfx=np.zeros(N,np.float32)
def add(s,x,g):
    i=int(s*sr)
    if i<0: x=x[-i:]; i=0
    n=min(len(x),N-i)
    if n>0: sfx[i:i+n]+=g*x[:n]
def whoosh(at):
    n=int(0.35*sr); x=np.convolve(rng.standard_normal(n),np.ones(40)/40,'same'); tt=np.arange(n)/sr; add(at-0.15,x*np.sin(np.pi*tt/0.35)**2,0.45)
def pop(at,f=500,g=0.3):
    n=int(0.12*sr); tt=np.arange(n)/sr; add(at,np.sin(2*np.pi*(f+900*tt/0.12)*tt)*np.exp(-tt*35),g)
for c in SEGS[1:]: whoosh(c)
# lock click, power-move sting
n=int(0.05*sr); tt=np.arange(n)/sr; add(0.5,np.sign(np.sin(2*np.pi*2500*tt))*np.exp(-tt*80),0.3)
for j,f in enumerate([523,659,784]): pop(2.6+j*0.08,f,0.25)
# bacteria nom pops
for k in range(12): pop(cs('The stink')+0.5+k*0.07,700+40*k,0.12)
# pimple pops
for k in range(5): pop(SEGS[3]+0.8+k*0.56,300,0.35)
# sad trombone-ish slide on +0%
st=cs('In a study')+2.2; n=int(0.9*sr); tt=np.arange(n)/sr; add(st,np.sign(np.sin(2*np.pi*(330-120*tt)*tt))*np.exp(-tt*2)*0.4,0.25)
# counter ticks
for k in np.arange(cs('How many'),cs('Comment'),0.07): pop(k,1400,0.06)
venv=np.convolve(np.abs(voice),np.ones(4800)/4800,'same'); duck=1-0.5*np.clip(venv/(venv.max()*.3),0,1)
mix=voice+mus*duck*0.42+sfx*0.5
sf.write('mix.wav',np.stack([mix/np.abs(mix).max()*0.89]*2,1),sr); print('ok',dur)
