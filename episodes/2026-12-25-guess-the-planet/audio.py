import sys,json,numpy as np,soundfile as sf
sys.path.insert(0,'/home/claude/whatif-videos/kit'); import musicgen
EV=json.load(open('events.json')); sr=48000
v,vsr=sf.read('voice.wav',dtype='float32'); dur=len(v)/vsr; N=int(dur*sr); t=np.arange(N)/sr; voice=np.interp(t,np.arange(len(v))/vsr,v).astype(np.float32)
mus=np.asarray(musicgen.make(dur+2,bpm=124,root=60,prog=((0,4,7),(-3,0,4),(-7,-3,0),(-5,-1,2)),rise=(0.2,1.0),seed=77),dtype=np.float32)
if mus.ndim>1: mus=mus.mean(1)
mus=np.pad(mus,(0,max(0,N-len(mus))))[:N]
rng=np.random.default_rng(5); sfx=np.zeros(N,np.float32)
def add(s,x,g):
    i=int(s*sr); n=min(len(x),N-i)
    if n>0 and i>=0: sfx[i:i+n]+=g*x[:n]
for e in EV:
    if e[0]=='clue':
        x=np.convolve(rng.standard_normal(int(0.35*sr)),np.ones(40)/40,'same'); tt=np.arange(len(x))/sr; add(e[2]-0.2,x*np.sin(np.pi*tt/0.35)**2,0.6)
    if e[0]=='count':
        for k in range(3):
            n=int(0.08*sr); tt=np.arange(n)/sr; add(e[2]+k*0.5,np.sin(2*np.pi*(1200 if k<2 else 1500)*tt)*np.exp(-tt*40),0.4)
    if e[0]=='answer':
        n=int(1.2*sr); tt=np.arange(n)/sr; add(e[2],sum(np.sin(2*np.pi*f*tt) for f in (783.99,1046.5,1318.5))/3*np.exp(-tt*3),0.45)
        x=rng.standard_normal(int(0.4*sr))*np.exp(-np.arange(int(0.4*sr))/sr*10); add(e[2],np.convolve(x,np.ones(6)/6,'same'),0.25)
# duck music during countdown? keep, but drop music volume 40% while counting for tension
env=np.ones(N)
for e in EV:
    if e[0]=='count': i0,i1=int(e[2]*sr),int(e[3]*sr); env[i0:i1]=0.45
venv=np.convolve(np.abs(voice),np.ones(4800)/4800,'same'); duck=1-0.5*np.clip(venv/(venv.max()*.3),0,1)
mix=voice*1.05+mus*duck*env*0.4+sfx*0.55
sf.write('mix.wav',np.stack([mix/np.abs(mix).max()*0.89]*2,1),sr); print('ok',dur)
