import sys, json, numpy as np, soundfile as sf
sr=48000; v,vsr=sf.read('voice.wav',dtype='float32'); dur=len(v)/vsr+0.9; N=int(dur*sr); t=np.arange(N)/sr
voice=np.interp(t,np.arange(len(v))/vsr,v).astype(np.float32); voice=np.pad(voice,(0,N-len(voice)))[:N]
TIM=json.load(open('timing.json')); CH=json.load(open('chunks.json')); S=[0]+[x[0] for x in TIM[1:]]
def cs(s): return next(c[2] for c in CH if c[1].startswith(s))
rng=np.random.default_rng(4)
def lp(x,k): return np.convolve(x,np.ones(k)/k,'same')
# depth curve 0..1 for darkening the music
import importlib.util; spec=importlib.util.spec_from_file_location('r','render.py')
DK=[[0,0],[S[1],0],[S[1]+0.9,200],[S[2],330],[S[2]+0.9,1000],[S[3],1350],[S[3]+1.0,3800],[S[4],4200],[S[5],7000],[S[5]+1.0,8336],[S[6],8800],[S[6]+1.1,10935],[S[8],10935],[dur-1.15,0]]
dep=np.interp(t,[a for a,_ in DK],[b for _,b in DK]); dn=np.sqrt(dep/10935)
# drone pad: A minor-ish, detuned, slow swell
pad=np.zeros(N)
for f,g in [(55,1),(55.4,0.8),(82.4,0.6),(110,0.5),(130.8,0.35),(164.8,0.25)]:
    pad+=g*np.sin(2*np.pi*f*t+np.sin(2*np.pi*0.07*t)*2)
pad*=0.18*(0.6+0.4*np.sin(2*np.pi*0.11*t)**2)
shim=sum(np.sin(2*np.pi*f*t)*np.exp(-((t%2.4))*1.2) for f in (880,1318.5,1760))*0.05*(1-dn)**2
noise=lp(rng.standard_normal(N),220)*1.2*(1-dn)  # surface water wash
# heartbeat pulse in the deep
hb=np.zeros(N)
def add(buf,at,x,g):
    i=int(at*sr); n=min(len(x),N-i)
    if i>=0 and n>0: buf[i:i+n]+=g*x[:n]
kk=np.arange(int(0.25*sr))/sr; kick=np.sin(2*np.pi*(60-25*kk/0.25)*kk)*np.exp(-kk*14)
for at in np.arange(S[2],S[8],0.86):
    add(hb,at,kick,0.55); add(hb,at+0.24,kick,0.35)
hb*=np.clip(dn*1.3,0,1)
mus=pad+shim+noise+hb
sfx=np.zeros(N)
def ping(at,g=0.35):
    n=int(1.6*sr); x=np.arange(n)/sr; s=np.sin(2*np.pi*1180*x)*np.exp(-x*4)+0.5*np.sin(2*np.pi*1180*x)*np.exp(-np.maximum(0,x-0.35)*4)*(x>0.35)
    add(sfx,at,s,g)
for c in S[1:8]: ping(c-0.05)
# bubbles at start and end
for at in list(np.arange(0.1,2.2,0.09))+list(np.arange(S[8],dur-0.3,0.05)):
    n=int(0.06*sr); x=np.arange(n)/sr; f=400+rng.random()*700; add(sfx,at+rng.random()*0.04,np.sin(2*np.pi*f*(1+6*x)*x)*np.exp(-x*60),0.18)
# whoosh down at start, whoosh up at end
n=int(1.2*sr); x=np.arange(n)/sr; w=lp(rng.standard_normal(n),30)*np.sin(np.pi*x/1.2)**2; add(sfx,S[1]-0.3,w,0.9)
n=int(2.6*sr); x=np.arange(n)/sr; w=lp(rng.standard_normal(n),12)*np.sin(np.pi*x/2.6)**2; add(sfx,S[8]-0.2,w,1.0)
# can crunch
n=int(0.45*sr); x=np.arange(n)/sr; cr=rng.standard_normal(n)*np.exp(-x*9)*(1+np.sign(np.sin(2*np.pi*37*x)))*0.5; add(sfx,S[6]+2.0,cr,0.55)
n=int(0.5*sr); x=np.arange(n)/sr; add(sfx,S[6]+2.0,np.sin(2*np.pi*(90-50*x)*x)*np.exp(-x*6),0.6)
# metal groan at wreck
n=int(1.8*sr); x=np.arange(n)/sr; add(sfx,S[3]+0.3,np.sin(2*np.pi*(70+8*np.sin(2*np.pi*1.3*x))*x)*np.sin(np.pi*x/1.8),0.35)
# A/B ticks
for a in (cs('A:'),cs('B:')): n=int(0.1*sr); x=np.arange(n)/sr; add(sfx,a,np.sin(2*np.pi*(600+900*x/0.1)*x)*np.exp(-x*35),0.35)
# everest reveal swell
n=int(2.5*sr); x=np.arange(n)/sr; add(sfx,S[7]+0.3,sum(np.sin(2*np.pi*f*x) for f in (220,277.2,329.6,440))*np.sin(np.pi*x/2.5)/4,0.35)
venv=np.convolve(np.abs(voice),np.ones(4800)/4800,'same'); duck=1-0.45*np.clip(venv/(venv.max()*.3),0,1)
mix=voice*1.0+mus/np.abs(mus).max()*0.32*duck+sfx*0.55
sf.write('mix.wav',np.stack([mix/np.abs(mix).max()*0.89]*2,1).astype(np.float32),sr); print('ok',dur)
