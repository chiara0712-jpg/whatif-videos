import sys, numpy as np, soundfile as sf
sys.path.insert(0,'/home/claude/whatif-videos/kit'); import musicgen
sr=48000; v,vsr=sf.read('voice.wav',dtype='float32'); dur=len(v)/vsr; N=int(dur*sr); t=np.arange(N)/sr
voice=np.interp(t,np.arange(len(v))/vsr,v).astype(np.float32)
LIGHT=27.68; LOOP=33.35
mus=np.asarray(musicgen.make(dur+2,bpm=128,root=52,prog=((0,3,7),(-4,0,3),(-2,2,5),(-5,-2,2)),rise=(0.35,1.0),seed=41),dtype=np.float32)
if mus.ndim>1: mus=mus.mean(1)
mus=np.pad(mus,(0,max(0,N-len(mus))))[:N]
env=np.ones(N); i0=int(LIGHT*sr); i1=int((LIGHT+0.15)*sr); env[i0:]=0.0
i2=int(LOOP*sr); env[i2:]=np.minimum(1,(t[i2:]-LOOP)/0.6)  # silence after light speed, music returns at loop
mus*=env
rng=np.random.default_rng(41); sfx=np.zeros(N,np.float32)
def add(s,x,g):
    i=int(s*sr)
    if i<0: x=x[-i:]; i=0
    n=min(len(x),N-i)
    if n>0: sfx[i:i+n]+=g*x[:n]
for k in range(1,28):  # rising blip every doubling
    n=int(0.09*sr); tt=np.arange(n)/sr; f=420*2**(k/12); add(k,(np.sin(2*np.pi*f*tt)+0.4*np.sin(4*np.pi*f*tt))*np.exp(-tt*30),0.32)
def noise(L,sm=30): return np.convolve(rng.standard_normal(int(L*sr)),np.ones(sm)/sm,'same')
n=int(1.4*sr); tt=np.arange(n)/sr; add(7.95,(np.sin(2*np.pi*(55+40*np.exp(-tt*6))*tt)*np.exp(-tt*2.5)+0.6*noise(1.4,8)*np.exp(-tt*5)),0.9)  # sonic boom
x=noise(2.5,20); tt=np.arange(len(x))/sr; add(12.3,x*np.sin(np.pi*tt/2.5)**2*1.3,0.5)  # plasma roar
x=noise(3.4,6); tt=np.arange(len(x))/sr; add(24.3,x*(tt/3.4)**2*1.5,0.5)  # warp build
n=int(3*sr); tt=np.arange(n)/sr; add(LIGHT,sum(np.sin(2*np.pi*f*tt) for f in (523.25,783.99,1046.5,1567.98))/4*np.exp(-tt*1.2),0.5)  # light chime
x=noise(0.6,40); tt=np.arange(len(x))/sr; add(LOOP-0.1,x*np.sin(np.pi*tt/0.6)**2,0.6)  # whoosh back to start
venv=np.convolve(np.abs(voice),np.ones(4800)/4800,'same'); duck=1-0.45*np.clip(venv/(venv.max()*.3),0,1)
mix=voice*1.05+mus*duck*0.45+sfx*0.55
sf.write('mix.wav',np.stack([mix/np.abs(mix).max()*0.89]*2,1),sr); print('ok',dur)
