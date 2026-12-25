import json, numpy as np, soundfile as sf
from kokoro_onnx import Kokoro
k=Kokoro('/home/claude/tts/model.onnx','/home/claude/tts/voices.npz'); sr=24000
def say(p,sp=1.18):
    a,_=k.create(p,voice='am_puck',speed=sp,lang='en-us'); thr=max(0.004,np.abs(a).max()*0.02); nz=np.where(np.abs(a)>thr)[0]
    return a[max(0,nz[0]-int(0.04*sr)):nz[-1]+int(0.12*sr)]
plan=[('hook','Guess the planet from one clue. Five rounds. Go!',0.35)]
R=[('Round one. A day here lasts longer than its whole year.','Venus!'),('Round two. It has a storm as big as Earth.','Jupiter!'),
   ('Round three. It could float in a giant bathtub.','Saturn!'),('Round four. Home of the biggest canyon in the solar system.','Mars!'),('Final round. This planet spins on its side.','Uranus!')]
t=0.2; segs=[]; ev=[]
a=say(plan[0][1]); segs.append((t,a)); ev.append(['hook',plan[0][1],t,t+len(a)/sr]); t+=len(a)/sr+0.35
for i,(c,ans) in enumerate(R):
    a=say(c); segs.append((t,a)); ev.append(['clue',c,t,t+len(a)/sr]); t+=len(a)/sr
    cd=t+0.1; ev.append(['count','',cd,cd+1.5]); t=cd+1.5
    b=say(ans,1.1); segs.append((t,b)); ev.append(['answer',ans,t,t+len(b)/sr]); t+=len(b)/sr+0.45
a=say('How many did you get? Comment your score!'); segs.append((t,a)); ev.append(['end','How many did you get? Comment your score!',t,t+len(a)/sr]); t+=len(a)/sr+0.6
buf=np.zeros(int(t*sr),np.float32)
for s,a in segs: i=int(s*sr); buf[i:i+len(a)]+=a
sf.write('voice.wav',buf,sr); json.dump(ev,open('events.json','w'),indent=0); print(round(t,2)); [print(e) for e in ev]
