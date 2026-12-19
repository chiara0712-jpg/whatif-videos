# Per-phrase synthesis: exact phrase timings, gentle trimming (no clipped word endings).
import os, re, json, numpy as np, soundfile as sf
from kokoro_onnx import Kokoro
k=Kokoro(os.environ.get('TTS_DIR','/home/claude/tts')+'/model.onnx',os.environ.get('TTS_DIR','/home/claude/tts')+'/voices.npz')
lines=json.load(open('script.json')); sr=24000
def trim(a):
    thr=max(0.004,np.abs(a).max()*0.02); nz=np.where(np.abs(a)>thr)[0]
    s=max(0,nz[0]-int(0.06*sr)); e=min(len(a),nz[-1]+int(0.16*sr)); a=a[s:e].copy()
    f=int(0.01*sr); a[:f]*=np.linspace(0,1,f); a[-int(0.03*sr):]*=np.linspace(1,0,int(0.03*sr)); return a
t=0.25; segs=[]; chunks=[]; timing=[]
for li,ln in enumerate(lines):
    parts=[p.strip() for p in re.split(r'(?<=[.?!])\s+',ln) if p.strip()]
    ls=t
    for p in parts:
        a,_=k.create(p,voice=os.environ.get('VOICE','am_puck'),speed=float(os.environ.get('SPEED','1.15')),lang='en-us'); a=trim(a)
        segs.append((t,a)); chunks.append([li,p,round(t,3),round(t+len(a)/sr,3)]); t+=len(a)/sr+0.12
    timing.append([round(ls,3),round(t-0.12,3)]); t+=0.32
N=int((t+0.5)*sr); buf=np.zeros(N,np.float32)
for s,a in segs: i=int(s*sr); buf[i:i+len(a)]+=a
sf.write('voice.wav',buf,sr); json.dump(timing,open('timing.json','w')); json.dump(chunks,open('chunks.json','w'))
print(timing, round(N/sr,2))
