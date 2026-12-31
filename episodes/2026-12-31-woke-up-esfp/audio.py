import sys, json, numpy as np, soundfile as sf
sys.path.insert(0,'/home/claude/whatif-videos/kit'); import musicgen
CH=json.load(open('chunks.json')); TIM=json.load(open('timing.json')); SEGS=[0]+[a for a,_ in TIM[1:]]
cs=lambda k:[c[2] for c in CH if c[1].startswith(k)][0]
sr=48000; v,vsr=sf.read('voice.wav',dtype='float32'); dur=len(v)/vsr; N=int(dur*sr); t=np.arange(N)/sr
voice=np.interp(t,np.arange(len(v))/vsr,v).astype(np.float32)
# C major party pop, vi-IV-I-V at 128 bpm
mus=np.asarray(musicgen.make(dur+3,bpm=128,root=48,prog=((9,12,16),(5,9,12),(0,4,7),(7,11,14)),rise=(0.5,1.0),seed=131),dtype=np.float32)
if mus.ndim>1: mus=mus.mean(1)
mus=np.pad(mus,(0,max(0,N-len(mus))))[:N]
# music cuts out when the playlist dies, returns on A
gate=np.ones(N,np.float32); a=int(cs('11 PM')*sr)+int(0.9*sr); b=int(cs('A:')*sr); gate[a:b]=0.0
gate=np.convolve(gate,np.ones(2400)/2400,'same'); mus*=gate
rng=np.random.default_rng(131); fx=np.zeros(N,np.float32)
def add(s,x,g):
    i=int(s*sr)
    if i<0: x=x[-i:]; i=0
    n=min(len(x),N-i)
    if n>0: fx[i:i+n]+=g*x[:n]
def whoosh(at):
    n=int(0.35*sr); x=np.convolve(rng.standard_normal(n),np.ones(40)/40,'same'); tt=np.arange(n)/sr; add(at-0.15,x*np.sin(np.pi*tt/0.35)**2,0.45)
def pop(at,f=500,g=0.3,d=0.12):
    n=int(d*sr); tt=np.arange(n)/sr; add(at,np.sin(2*np.pi*(f+900*tt/d)*tt)*np.exp(-tt*35),g)
def boom(at,g=0.4):
    n=int(1.0*sr); tt=np.arange(n)/sr; add(at,(np.convolve(rng.standard_normal(n),np.ones(60)/60,'same')*np.exp(-tt*4)+np.sin(2*np.pi*(70-30*tt)*tt)*np.exp(-tt*6)),g)
def scratch(at):
    n=int(0.4*sr); tt=np.arange(n)/sr; add(at,np.sign(np.sin(2*np.pi*(800-1600*tt)*tt))*np.exp(-tt*4)*0.5,0.25)
for c in SEGS[1:]: whoosh(c)
for i in range(4): pop(0.25+0.9+i*0.25,[523,659,784,1046][i],0.25)    # E S F P letter pops
pop(SEGS[0]+0.4,900,0.2)
for k in range(6): pop(SEGS[1]+1.0+k*0.4,1200,0.12)                   # chat messages
for k in range(17): pop(SEGS[2]-0.2+k*0.04+0.2,800+30*k,0.05,0.05)
pop(cs('Now'),600,0.35); pop(cs('Now')+0.3,900,0.3)
for i in range(4): pop(SEGS[4]+0.2+i*0.2,700,0.15)
pop(cs('And their'),400,0.3)
scratch(cs('11 PM')+0.8)
pop(cs('A:'),700,0.25); pop(cs('Or B'),500,0.25); pop(cs('Comment'),900,0.3)
for k in range(6): boom(SEGS[6]+k*0.45+0.05,0.18)
venv=np.convolve(np.abs(voice),np.ones(4800)/4800,'same'); duck=1-0.5*np.clip(venv/(venv.max()*.3),0,1)
mix=voice+mus*duck*0.40+fx*0.5
sf.write('mix.wav',np.stack([mix/np.abs(mix).max()*0.89]*2,1),sr); print('ok',dur)
