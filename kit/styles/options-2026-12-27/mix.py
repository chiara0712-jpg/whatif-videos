import sys,subprocess,json,numpy as np,soundfile as sf; sys.path.insert(0,'/tmp/opt'); from shot import data
SR=48000; D=data(); rng=np.random.default_rng(3); T=lambda d:np.arange(int(d*SR))/SR
def rs(f): v,r=sf.read(f); v=v if v.ndim==1 else v.mean(1); n=int(len(v)*SR/r); return np.interp(np.arange(n)/SR,np.arange(len(v))/r,v)
def nz(d,k): return np.convolve(rng.standard_normal(int(d*SR)),np.ones(k)/k,'same')
def fx(k):
    if k=='pop': x=T(.1); return np.sin(2*np.pi*(380*x+4500*x*x))*np.exp(-x*38)*.6
    if k=='whoosh': x=T(.4); return nz(.4,30)[:len(x)]*np.sin(np.pi*x/.4)**2*1.6
    if k=='paper': x=T(.16); return nz(.16,2)[:len(x)]*np.exp(-x*22)*np.abs(np.sin(x*150))*.5
    if k=='ding': x=T(.7); return (np.sin(2*np.pi*1318*x)*np.exp(-x*9)+np.where(x>.1,np.sin(2*np.pi*1760*x)*np.exp(-(x-.1)*8),0))*.32
    if k=='send': x=T(.18); return np.sin(2*np.pi*(700*x+1900*x*x))*np.exp(-x*16)*.4
    if k=='clink': x=T(.5); return (np.sin(2*np.pi*3100*x)+.6*np.sin(2*np.pi*4730*x))*np.exp(-x*17)*.3
    if k=='blip': x=T(.07); return np.sign(np.sin(2*np.pi*880*x))*np.exp(-x*25)*.2
    if k=='ok': x=T(.2); return np.sign(np.sin(2*np.pi*np.where(x<.07,988,1480)*x))*np.exp(-x*12)*.2
    if k=='fail': x=T(1.1); f=np.select([x<.22,x<.44],[392,330],233); return np.tanh(2*np.sin(2*np.pi*np.cumsum(f)/SR))*np.exp(-np.maximum(0,x-.44)*3.2)*.3
    if k=='boom': x=T(.9); return np.sin(2*np.pi*(58*x+5*(1-np.exp(-x*25))))*np.exp(-x*5)*.9
    if k=='scratch': x=T(.35); return np.sin(2*np.pi*np.cumsum(500+420*np.sin(2*np.pi*7*x))/SR)*nz(.35,3)[:len(x)]*np.sin(np.pi*x/.35)*2.2
    if k=='ring': x=T(1.0); return sum(np.where((x>a)&(x<a+.16),np.sin(2*np.pi*f*x)+.4*np.sin(4*np.pi*f*x),0) for a,f in ((0,784),(.17,988),(.34,1175),(.55,988),(.72,1175)))*.2
    if k=='cricket': x=T(.55); return np.sin(2*np.pi*4300*x)*(np.sin(2*np.pi*28*x)>0)*np.sin(np.pi*x/.55)*.1
    if k=='steps': x=T(.09); return np.sin(2*np.pi*(120*x-300*x*x))*np.exp(-x*35)*.6
def mix(k,mus,cues,stop=None,mg=.5,out=None):
    N=int(D['dur_'+k]*SR); v=np.zeros(N)
    for l in D[k]:
        x=rs(f"/tmp/opt/{l['id']}.wav"); i=int(l['t']*SR); x=x/np.sqrt((x[np.abs(x)>.02]**2).mean())*.17; x=x[:N-i]; v[i:i+len(x)]+=x
    m,_=sf.read(f'/tmp/opt/{mus}.wav'); m=np.resize(m,(N,2)) if len(m)<N else m[:N]; m=m/np.sqrt((m**2).mean())*.17*mg
    e=np.convolve(np.abs(v),np.ones(4800)/4800,'same'); m=m*(1-.45*np.clip(e/(e.max()*.4),0,1))[:,None]
    if stop: a,b=[int(x*SR) for x in stop]; g=np.ones(N); g[a:b]=0; m=m*np.convolve(g,np.ones(700)/700,'same')[:,None]
    f=np.zeros(N)
    for t,n,g in cues:
        x=fx(n)*g; i=int(max(0,t)*SR); x=x[:max(0,N-i)]; f[i:i+len(x)]+=x
    o=v[:,None]*1.05+m+f[:,None]*.45; o=np.tanh(o*1.1); sf.write(f'/tmp/opt/{k}_mix.wav',o/np.abs(o).max()*.95,SR)
def mux(v,a,out): subprocess.check_call(['ffmpeg','-y','-loglevel','error','-i',v,'-i',a,'-c:v','copy','-af','loudnorm=I=-14:TP=-1.5:LRA=11,aresample=48000','-c:a','aac','-b:a','192k','-shortest','-movflags','+faststart',out])
def allm():
    b,c,d=D['b'],D['c'],D['d']; A,B=b[1]['t']-.12,b[2]['t']-.12
    mix('b','m1',[(i*.05,'paper',.7) for i in range(12)]+[(A,'whoosh',1)]+[(A+.1+i*.04,'paper',.6) for i in range(8)]+[(A+.45,'clink',1),(A+1.95,'boom',.7),(B,'whoosh',1),(B+.6,'paper',1),(B+.8,'paper',1),(B+.95,'paper',1),(B+1.1,'scratch',1)]+[(D['dur_b']-1.5+i*.62,'cricket',1) for i in range(2)],stop=(B+1.15,D['dur_b']+1),mg=.62)
    C2,C3=c[1]['t'],c[2]['t']; mix('c','m2',[(t,'ding',1) for t in (.15,.65,1.15)]+[(C2-.2,'whoosh',.7),(C2-.05,'send',1),(C2+1.7,'ding',.9),(C2+2.55,'ding',.9),(C3-.2,'whoosh',.8)]+[(C3+x,'ding',.9) for x in (-.05,.55,.95,1.35)]+[(C3+2.15,'ring',1.5),(C3+3.3,'ring',1.5)],stop=(C3+2.12,99),mg=.62)
    P=d[1]['t']+d[1]['d']+1.35; A3=d[2]['t']; mix('d','m3',[(.15+i*.42,'steps',1) for i in range(3)]+[(d[1]['t']+d[1]['d']-.1,'blip',1),(P-.55,'blip',1.2),(P-.1,'ok',1.3),(P+.4,'clink',1.2),(A3-.03,'scratch',1),(A3+d[2]['d']-.1,'fail',1.2),(A3+d[2]['d']-.1,'boom',1)],stop=(A3-.02,99),mg=.58)
if __name__=='__main__': allm()
