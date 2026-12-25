import sys, numpy as np, soundfile as sf
sys.path.insert(0,'/home/claude/whatif-videos/kit'); sys.path.insert(0,'.'); import musicgen
from render3d import CUTS, EV, AB, cs, SEGS
sr=48000; v,vsr=sf.read('voice.wav',dtype='float32'); dur=len(v)/vsr; N=int(dur*sr); t=np.arange(N)/sr
voice=np.interp(t,np.arange(len(v))/vsr,v).astype(np.float32)
mus=np.asarray(musicgen.make_medieval(dur+3,bpm=86,root=52,bright_at=SEGS[8],seed=17),dtype=np.float32)
if mus.ndim>1: mus=mus.mean(1)
if len(mus)!=N: mus=np.interp(np.arange(N),np.arange(len(mus))*(48000/musicgen.SR if hasattr(musicgen,'SR') else 1),mus).astype(np.float32)
mus=np.pad(mus,(0,max(0,N-len(mus))))[:N]
rng=np.random.default_rng(17); sfx=np.zeros(N,np.float32)
def add(s,x,g):
    i=int(s*sr)
    if i<0: x=x[-i:]; i=0
    n=min(len(x),N-i)
    if n>0: sfx[i:i+n]+=g*x[:n]
def noise(L,k=30): return np.convolve(rng.standard_normal(int(L*sr)),np.ones(k)/k,'same')
def whoosh(at):
    x=noise(0.35,40); tt=np.arange(len(x))/sr; add(at-0.15,x*np.sin(np.pi*tt/0.35)**2,0.5)
def popsfx(at):
    n=int(0.12*sr); tt=np.arange(n)/sr; add(at,np.sin(2*np.pi*(500+900*tt/0.12)*tt)*np.exp(-tt*35),0.35)
for c in CUTS: whoosh(c)
for a,*_ in EV: popsfx(a)
for a,*_ in AB: popsfx(a)
# volcano boom at eruption (seg1 + 2.3s)
bt=SEGS[1]+2.3; n=int(2.5*sr); tt=np.arange(n)/sr; add(bt,np.sin(2*np.pi*(45+35*np.exp(-tt*4))*tt)*np.exp(-tt*1.6)+0.5*noise(2.5,10)*np.exp(-tt*2.5),0.9)
# wind during ash + snow and under hook/end
for a,b,g in [(0,SEGS[1],0.12),(SEGS[2],SEGS[3],0.18),(SEGS[4],SEGS[5],0.3),(SEGS[9],dur,0.12)]:
    x=noise(b-a,120); tt=np.arange(len(x))/sr; add(a,x*(0.6+0.4*np.sin(2*np.pi*tt/2.3))*np.minimum(1,np.minimum(tt,(b-a)-tt)/0.5)*3,g)
# frost crackle
for k in range(14):
    n=int(0.05*sr); tt=np.arange(n)/sr; add(SEGS[3]+1.0+k*0.12,rng.standard_normal(n)*np.exp(-tt*80),0.15)
# rain
x=noise(SEGS[6]-SEGS[5],3); tt=np.arange(len(x))/sr; add(SEGS[5],x*np.minimum(1,np.minimum(tt,(SEGS[6]-SEGS[5])-tt)/0.4)*1.2,0.25)
# thunder in writing beat
for off in (0.95,3.15):
    x=noise(2.2,60); tt=np.arange(len(x))/sr; add(SEGS[7]+off,x*np.exp(-tt*1.5)*(1+0.5*np.sin(2*np.pi*3*tt))*4,0.45)
# bicycle bell-ish ding
n=int(1.2*sr); tt=np.arange(n)/sr; add(SEGS[8]+1.2,(np.sin(2*np.pi*2100*tt)+0.6*np.sin(2*np.pi*3150*tt))*np.exp(-tt*4),0.15)
venv=np.convolve(np.abs(voice),np.ones(4800)/4800,'same'); duck=1-0.5*np.clip(venv/(venv.max()*.3),0,1)
mix=voice+mus*duck*0.4+sfx*0.5
sf.write('mix.wav',np.stack([mix/np.abs(mix).max()*0.89]*2,1),sr); print('ok',dur)
