import os, json, numpy as np, soundfile as sf
from kokoro_onnx import Kokoro
k=Kokoro('/home/claude/tts/model.onnx','/home/claude/tts/voices.npz'); sr=24000
V=os.environ.get('VOICE','am_michael'); SP=float(os.environ.get('SPEED','1.15'))
L=json.load(open('lines.json'))
def trim(a):
    thr=max(0.004,np.abs(a).max()*0.02); nz=np.where(np.abs(a)>thr)[0]
    a=a[max(0,nz[0]-int(0.03*sr)):min(len(a),nz[-1]+int(0.12*sr))].copy(); f=int(0.008*sr); a[:f]*=np.linspace(0,1,f); a[-int(0.03*sr):]*=np.linspace(1,0,int(0.03*sr)); return a
out=[];t_end=0
for st,txt in L:
    a,_=k.create(txt,voice=V,speed=SP,lang='en-us'); a=trim(a); d=len(a)/sr
    out.append([st,txt,a,d])
for i,(st,txt,a,d) in enumerate(out):
    nxt=out[i+1][0] if i+1<len(out) else 99
    print(f'{st:6.2f} {st+d:6.2f} {"OVERLAP "+str(round(st+d-nxt,2)) if st+d>nxt-0.05 else ""} {txt}')
N=int((out[-1][0]+out[-1][3]+0.9)*sr); buf=np.zeros(N,np.float32); ch=[]
for i,(st,txt,a,d) in enumerate(out): j=int(st*sr); buf[j:j+len(a)]+=a; ch.append([i,txt,st,round(st+d,3)])
sf.write('voice.wav',buf,sr); json.dump(ch,open('chunks.json','w')); print('dur',N/sr)
