"""Original tunes played with real sampled instruments (FluidR3 GM, MIT licence) through FluidSynth."""
import mido, subprocess, sys, numpy as np, soundfile as sf, random
def render(name,bpm,bars,tracks,bpb=4,swing=0,gain=.7):
    mf=mido.MidiFile(ticks_per_beat=480); tr=mido.MidiTrack(); mf.tracks.append(tr); tr.append(mido.MetaMessage('set_tempo',tempo=mido.bpm2tempo(bpm))); ev=[]; rnd=random.Random(4)
    for ch,(prog,vol,pan,rev,notes) in enumerate(tracks):
        c=9 if prog[0]=='D' else (ch if ch<9 else ch+1); p=int(prog[1:]) if prog[0]=='D' else int(prog)
        ev+=[(0,0,mido.Message('program_change',channel=c,program=p)),(0,0,mido.Message('control_change',channel=c,control=7,value=vol)),(0,0,mido.Message('control_change',channel=c,control=10,value=pan)),(0,0,mido.Message('control_change',channel=c,control=91,value=rev))]
        for b,d,n,v in notes:
            f=b%1; 
            if swing and abs(f-.5)<.01: b+=swing
            t=max(0,int(480*b+rnd.uniform(-5,5))); v=max(1,min(127,int(v+rnd.uniform(-7,7))))
            for q in (n if isinstance(n,(list,tuple)) else [n]): ev+=[(t,2,mido.Message('note_on',channel=c,note=q,velocity=v)),(t+int(480*d),1,mido.Message('note_off',channel=c,note=q))]
    ev.sort(key=lambda e:(e[0],e[1])); last=0
    for t,_,m in ev: tr.append(m.copy(time=t-last)); last=t
    mf.save(f'/tmp/opt/{name}.mid'); subprocess.check_call(['fluidsynth','-ni','-q','-g',str(gain),'-r','48000','-F',f'/tmp/opt/{name}.wav','/usr/share/sounds/sf2/FluidR3_GM.sf2',f'/tmp/opt/{name}.mid'])
    x,_=sf.read(f'/tmp/opt/{name}.wav'); n=int(bars*bpb*60/bpm*48000); y=x[:n].copy(); tail=x[n:n+48000]; y[:len(tail)]+=tail; y/=np.abs(y).max(); sf.write(f'/tmp/opt/{name}.wav',y*.9,48000); print(name,round(n/48000,2))
K,S,H,O,R=36,38,42,46,51
# M1 trattoria swing: accordion, guitar, upright bass, brushes, clarinet answers. C major, 144 bpm
def swing():
    ch=[(48,[60,64,67]),(45,[57,60,64]),(50,[57,60,65]),(43,[59,62,65])]; bass=[];gtr=[];acc=[];cl=[];dr=[]
    mel=[[(0,.5,79),(.5,.5,76),(1,1,79),(2.5,.5,81),(3,1,79)],[(0,.5,76),(.5,.5,72),(1,1,76),(2.5,.5,77),(3,1,76)],[(0,.5,74),(.5,.5,77),(1,.5,81),(1.5,.5,79),(2,.5,77),(2.5,.5,74),(3,1,77)],[(0,.5,79),(.5,.5,77),(1,.5,74),(1.5,.5,71),(2,1.5,74),(3.5,.5,77)]]
    for b in range(12):
        r,c=ch[b%4]; t=b*4; bass+=[(t,.9,r-12,100),(t+1,.4,r-12,60),(t+2,.9,r-5 if r!=43 else r-9,96),(t+3,.8,r-13 if b%2 else r-10,84)]
        gtr+=[(t+i,.25,c,78) for i in (1,3)]+[(t+.5,.2,c,48),(t+2.5,.2,c,48)]
        acc+=[(t+a,d*.9,n,100) for a,d,n in mel[b%4]]
        if b%4==3: cl+=[(t+2+i*.25,.24,n,84) for i,n in enumerate((79,81,83,86,88,86,83,81))]
        dr+=[(t+i,.2,K,72) for i in (0,2)]+[(t+i,.2,S,74) for i in (1,3)]+[(t+i*.5,.1,H,48+18*(i%2)) for i in range(8)]
        if b%4==3: dr+=[(t+3+i*.25,.1,S,60+12*i) for i in range(4)]
    render('m1',144,12,[('21',104,54,40,acc),('25',84,86,30,gtr),('32',118,64,10,bass),('71',84,36,50,cl),('D40',112,64,20,dr)],swing=.12)
# M2 lazy phone beat: electric piano, deep bass, 808 kit, kalimba hook. A minor, 88 bpm
def lofi():
    ch=[(45,[57,60,64,67]),(41,[53,57,60,64]),(48,[55,60,64,71]),(43,[55,59,62,65])]; ep=[];ba=[];ka=[];dr=[]
    hook=[(0,.5,81),(.75,.5,84),(1.5,.5,83),(2.5,.25,79),(2.75,.75,76)],[(0,.5,77),(.75,.5,81),(1.5,1,79),(3,.5,76)],[(0,.5,79),(.75,.5,84),(1.5,.5,86),(2.5,1,83)],[(0,.5,81),(.75,.5,79),(1.5,1.5,74)]
    for b in range(8):
        r,c=ch[b%4]; t=b*4; ep+=[(t,1.6,c,70),(t+2.5,1.2,c[1:],56)]; ba+=[(t,1.3,r-12,110),(t+1.75,.5,r-12,90),(t+2.5,1.2,r-12 if b%2 else r,104)]
        ka+=[(t+x,d,n,104) for x,d,n in hook[b%4]]
        dr+=[(t,.2,K,120),(t+1.75,.2,K,96),(t+2.5,.2,K,110),(t+1,.2,S,104),(t+3,.2,S,108),(t+1,.2,39,88),(t+3,.2,39,92)]+[(t+i*.5,.1,H,70+16*(i%2==0)) for i in range(8)]+[(t+3.5+i/6,.05,H,64+8*i) for i in range(3)]
    render('m2',88,8,[('4',104,58,46,ep),('38',116,64,6,ba),('108',116,74,60,ka),('D25',120,64,14,dr)],swing=.06)
# M3 retro console funk: slap bass, clav, square lead, brass stabs. E minor, 108 bpm
def funk():
    seq=[(40,[59,62,64,67]),(40,[59,62,64,67]),(45,[57,61,64,67]),(47,[59,62,66,69])]; sb=[];cv=[];ld=[];br=[];dr=[]
    L=[[(0,.75,76),(.75,.25,79),(1,.5,81),(1.75,.25,79),(2,1,76)],[(1,.25,74),(1.25,.25,76),(1.5,.5,79),(2.25,.25,76),(2.5,1,74)],[(0,.75,76),(.75,.25,79),(1,.5,81),(1.75,.25,83),(2,1.2,81)],[(.5,.25,83),(.75,.25,81),(1,.5,79),(1.75,.25,76),(2,.5,74),(2.75,1,71)]]
    for b in range(10):
        r,c=seq[b%4]; t=b*4; sb+=[(t,.4,r-12,118),(t+.75,.15,r,104),(t+1.5,.2,r-12,98),(t+1.75,.2,r-2,92),(t+2,.35,r-12,114),(t+2.75,.15,r,108),(t+3.25,.2,r-5,96),(t+3.5,.3,r-2,100)]
        cv+=[(t+x,.12,c,v) for x,v in ((.5,84),(.75,60),(1.25,78),(2.5,86),(2.75,58),(3.25,80))]; ld+=[(t+x,d*.9,n,92) for x,d,n in L[b%4]]
        if b%2: br+=[(t+3,.2,[c[0]+12,c[1]+12,c[2]+12],108),(t+3.5,.3,[c[0]+12,c[1]+12,c[2]+12],116)]
        dr+=[(t,.2,K,122),(t+.75,.2,K,88),(t+2.25,.2,K,112),(t+2.5,.2,K,96),(t+1,.2,S,118),(t+3,.2,S,120),(t+1.75,.1,S,44),(t+3.75,.1,S,50)]+[(t+i*.25,.05,H,66+24*(i%4==2)-14*(i%2)) for i in range(15)]+[(t+3.75,.2,O,84)]
    render('m3',108,10,[('36',122,64,8,sb),('7',92,90,16,cv),('80',74,44,46,ld),('61',92,72,40,br),('D16',120,64,18,dr)])
# M4 disco-pop: four on the floor, strings, guitar chops, bouncing bass. F major, 122 bpm
def disco():
    seq=[(41,[60,65,69]),(38,[62,65,69]),(46,[62,65,70]),(48,[60,64,70])]; ba=[];gt=[];st=[];bl=[];dr=[]
    H4=[[(0,.5,77),(.5,.5,81),(1,.5,84),(2,.5,81),(2.5,1,84)],[(0,.5,86),(.5,.5,84),(1,.5,81),(2,1.5,77)],[(0,.5,82),(.5,.5,86),(1,.5,89),(2,.5,86),(2.5,1,82)],[(0,.5,84),(.5,.5,82),(1,.5,79),(2,.5,82),(2.5,1,84)]]
    for b in range(12):
        r,c=seq[b%4]; t=b*4; ba+=[(t+i*.5,.3,r-12+12*(i%2),108-12*(i%2)) for i in range(8)]; gt+=[(t+x,.1,c,v) for x,v in ((.25,60),(.5,90),(1.25,58),(1.5,92),(2.25,60),(2.5,90),(3.25,60),(3.5,94),(3.75,64))]
        st+=[(t,3.9,[n+12 for n in c],62)]; bl+=[(t+x,d,n,96) for x,d,n in H4[b%4]]
        dr+=[(t+i,.2,K,120) for i in range(4)]+[(t+i,.2,S,102) for i in (1,3)]+[(t+i,.2,39,86) for i in (1,3)]+[(t+i+.5,.2,O,84) for i in range(4)]+[(t+i*.25,.05,H,54) for i in range(16)]
    render('m4',122,12,[('33',118,64,8,ba),('27',92,92,20,gt),('48',84,50,60,st),('11',92,40,50,bl),('D8',118,64,16,dr)])
swing();lofi();funk();disco()
