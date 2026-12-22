# Original procedural synthwave track for the black hole Short. 120 bpm, A minor, i-VI-III-VII.
import numpy as np, soundfile as sf
from scipy.signal import lfilter, butter
SR=48000; DUR=32.4; N=int(DUR*SR); t=np.arange(N)/SR
BPM=120; B=60/BPM; BAR=4*B
rng=np.random.default_rng(12)
out=np.zeros(N); L=np.zeros(N); R=np.zeros(N)
def hz(m): return 440*2**((m-69)/12)
def env(n,a=0.005,d=0.1,s=0.6,r=0.05):
    e=np.ones(n)*s; ia=max(1,int(a*SR)); idd=max(1,int(d*SR)); ir=max(1,int(r*SR))
    e[:ia]=np.linspace(0,1,ia); e[ia:ia+idd]=np.linspace(1,s,len(e[ia:ia+idd])); e[-ir:]*=np.linspace(1,0,ir); return e
def saw(f,n,det=0.0):
    tt=np.arange(n)/SR; x=2*((f*tt)%1)-1
    if det: x=0.5*x+0.5*(2*((f*(1+det)*tt+0.3)%1)-1)
    return x
def lp(x,fc,order=2):
    b,a=butter(order,min(0.99,fc/(SR/2)),'low'); return lfilter(b,a,x)
def hp(x,fc):
    b,a=butter(2,fc/(SR/2),'high'); return lfilter(b,a,x)
def put(buf,at,x,g=1.0):
    i=int(at*SR); n=min(len(x),N-i)
    if n>0 and i>=0: buf[i:i+n]+=g*x[:n]
# sections (seconds)
S_VERSE,S_DROP,S_BREAK,S_RISE=4.0,17.0,25.5,29.5
CH=[(57,60,64),(53,57,60),(48,52,55),(55,59,62)]  # Am F C G
def chord_at(tm): return CH[int(tm//BAR)%4]
# --- kick / clap / hats
def kick():
    n=int(0.35*SR); tt=np.arange(n)/SR; f=48+110*np.exp(-tt*28); return np.sin(2*np.pi*np.cumsum(f)/SR)*np.exp(-tt*7)
def clap():
    n=int(0.25*SR); tt=np.arange(n)/SR; x=hp(rng.standard_normal(n),900)*np.exp(-tt*18); return x
def hat(o=False):
    n=int((0.18 if o else 0.05)*SR); tt=np.arange(n)/SR; return hp(rng.standard_normal(n),7000)*np.exp(-tt*(12 if o else 70))
K=kick(); C=clap()
side=np.ones(N)
beat=0.0
while beat<DUR:
    drums=(beat>=2.0 and beat<S_BREAK) or beat>=S_RISE+1.0
    if drums:
        put(out,beat,K,0.9 if beat>=S_VERSE else 0.5)
        i=int(beat*SR); n=min(int(0.25*SR),N-i); side[i:i+n]=np.minimum(side[i:i+n],0.35+0.65*np.linspace(0,1,n)**0.6)
    if S_VERSE<=beat<S_BREAK:
        put(out,beat+B/2,hat(beat>=S_DROP),0.25)
        if beat>=S_DROP and int(round(beat/B))%2==1: put(out,beat,C,0.35)
    beat+=B
# 16th hats in the drop
tm=S_DROP
while tm<S_BREAK: put(out,tm,hat(),0.08); tm+=B/4
# --- bass: 8th-note pump on chord root
bass=np.zeros(N); tm=0.0
while tm<DUR:
    if (S_VERSE-2*B<=tm<S_BREAK) or tm>=S_RISE:
        r=chord_at(tm)[0]-24; n=int(B/2*SR*0.9); x=saw(hz(r),n,0.004)*env(n,0.003,0.12,0.5,0.03)
        put(bass,tm,lp(x,500 if tm<S_DROP else 900),0.55)
    tm+=B/2
# sub drone under the hook and breakdown
sub=np.sin(2*np.pi*hz(33)*t)*0.25*((t<S_VERSE)|((t>=S_BREAK)&(t<S_RISE)))
# --- arp: 16ths, up-down chord tones, filter opens over the track
arp=np.zeros(N); tm=0.0; k=0
while tm<DUR:
    ch=chord_at(tm); notes=[ch[0]+12,ch[1]+12,ch[2]+12,ch[0]+24,ch[2]+12,ch[1]+12]
    n=int(B/4*SR); x=saw(hz(notes[k%6]),n,0.006)*env(n,0.002,0.08,0.25,0.02)
    put(arp,tm,x,0.22); tm+=B/4; k+=1
cut=np.interp(t,[0,4,17,25.5,29.5,DUR],[700,1400,3800,1500,2500,4200])
# time-varying low-pass by block processing
blk=int(0.05*SR); arpf=np.zeros(N); zi=None
for s0 in range(0,N,blk):
    b,a=butter(2,cut[s0]/(SR/2),'low'); from scipy.signal import lfilter_zi
    if zi is None: zi=lfilter_zi(b,a)*0
    y,zi=lfilter(b,a,arp[s0:s0+blk],zi=zi); arpf[s0:s0+blk]=y
# --- lead hook (drop only, plus a quieter echo of it at the end)
MEL=[(76,1.5),(74,.5),(72,1),(69,1), (72,1.5),(74,.5),(76,1),(77,1), (79,1.5),(76,.5),(72,1),(76,1), (74,2),(71,1),(74,1)]
lead=np.zeros(N)
def play_mel(start,end,g):
    tm=start
    while tm<end:
        for m,d in MEL:
            if tm>=end: break
            n=int(d*B*SR); tt=np.arange(n)/SR; vib=1+0.004*np.sin(2*np.pi*5.5*tt)*np.clip(tt*3,0,1)
            ph=np.cumsum(hz(m)*vib)/SR; x=(2*(ph%1)-1)*0.6+0.4*np.sign(np.sin(2*np.pi*ph*0.5+0.2))*0.5
            put(lead,tm,lp(x,3200)*env(n,0.01,0.2,0.7,0.08),g); tm+=d*B
play_mel(S_DROP,S_BREAK,0.22); play_mel(S_RISE+1.0,DUR,0.12)
# --- pad: detuned saws, slow attack
pad=np.zeros(N); tm=0.0
while tm<DUR:
    ch=chord_at(tm); n=int(BAR*SR); x=sum(saw(hz(m),n,0.008) for m in ch)/3
    put(pad,tm,lp(x,1200)*env(n,0.4,0.3,0.8,0.4),0.2); tm+=BAR
# --- fx: impact at 0 and at the drop, riser into the loop, snare roll
def impact():
    n=int(2.5*SR); tt=np.arange(n)/SR; return (np.sin(2*np.pi*(60*np.exp(-tt*1.2))*tt)*0.8+lp(rng.standard_normal(n),400)*0.6)*np.exp(-tt*1.6)
put(out,0.0,impact(),0.8); put(out,S_DROP-0.02,impact(),0.6)
n=int((DUR-S_RISE)*SR); tt=np.arange(n)/SR; ns=rng.standard_normal(n)
riser=np.zeros(n)
for s0 in range(0,n,blk):
    fc=400+9000*(s0/n)**2; b,a=butter(2,fc/(SR/2),'low'); riser[s0:s0+blk]=lfilter(b,a,ns[s0:s0+blk])
put(out,S_RISE,riser*np.linspace(0,1,n)**2,0.35)
tm=S_RISE; step=B/2
while tm<DUR-0.05:
    put(out,tm,C,0.18+0.25*(tm-S_RISE)/(DUR-S_RISE)); step=max(B/8,step*0.88); tm+=step
mus=out+(bass+arpf+lead+pad)*side+sub
# gentle stereo: arp/lead slightly wide
Lc=mus+0.08*np.roll(arpf,int(0.012*SR)); Rc=mus+0.08*np.roll(lead,int(0.009*SR))
st=np.stack([Lc,Rc],1); st=np.tanh(st*1.3)/np.tanh(1.3); st/=np.abs(st).max(); st*=0.9
fade=int(0.02*SR); st[:fade]*=np.linspace(0,1,fade)[:,None]
sf.write('music.wav',st.astype(np.float32),SR); print('music ok',DUR)
