import torch,time,json,os,numpy as np,soundfile as sf,warnings,logging; warnings.filterwarnings('ignore'); logging.disable(50); torch.set_num_threads(2)
import tqdm; 
from kokoro_onnx import Kokoro
D='/home/claude/tts/'; vs={f[:-4]:np.fromfile(D+f,dtype=np.float32).reshape(-1,1,256) for f in os.listdir(D) if f.endswith('.bin')}; np.savez('/tmp/opt/v.npz',**vs)
k=Kokoro(D+'model.onnx','/tmp/opt/v.npz')
ref="Okay, listen, this is the part nobody tells you. You walk in, you look around, and everyone already knows your name. It is the best feeling in the world, honestly, and I would do it again tomorrow."
R={'emma':'bf_emma','sky':'af_sky','onyx':'am_onyx','liam':'am_liam','george':'bm_george'}
for n,v in R.items(): a,sr=k.create(ref,voice=v,speed=1.05,lang='en-gb' if v[0]=='b' else 'en-us'); sf.write(f'/tmp/opt/ref_{n}.wav',a,sr)
from chatterbox.tts import ChatterboxTTS
m=ChatterboxTTS.from_pretrained('cpu')
from transformers import pipeline
asr=pipeline('automatic-speech-recognition','openai/whisper-base.en')
L=json.load(open('/tmp/opt/lines.json')); T={}
for id,who,txt,ex,cfg in L:
    if os.path.exists(f'/tmp/opt/{id}.wav'): continue
    m.prepare_conditionals(f'/tmp/opt/ref_{who}.wav',exaggeration=ex); best=None
    for s in range(3):
        torch.manual_seed(100+s); w=m.generate(txt,exaggeration=ex,cfg_weight=cfg,temperature=.75).squeeze().numpy()
        import librosa; h=asr({'raw':librosa.resample(w,orig_sr=m.sr,target_sr=16000),'sampling_rate':16000})['text'].strip()
        n=lambda x:' '.join({'11':'eleven','1':'one','2':'two','1130':'eleven thirty','mom':'mum','pm':'pm'}.get(w,w) for w in ''.join(c for c in x.lower().replace('p.m.','pm') if c.isalnum() or c==' ').split()).split()
        import difflib; sc=difflib.SequenceMatcher(None,n(txt),n(h)).ratio()
        if best is None or sc>best[0]: best=(sc,h,w)
        print('  try',id,round(sc,2),h,flush=True)
        if sc>.88: break
    w=best[2]; nz=np.where(np.abs(w)>.02*np.abs(w).max())[0]; w=w[max(0,nz[0]-600):nz[-1]+2400]; w=w/np.abs(w).max()*.9; sf.write(f'/tmp/opt/{id}.wav',w,m.sr); print(id,round(best[0],2),round(len(w)/m.sr,2),best[1],flush=True)
