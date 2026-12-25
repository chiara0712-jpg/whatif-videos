import json, sys, io, base64, threading, subprocess, functools, http.server, time, math, numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
from playwright.sync_api import sync_playwright
W,H,FPS=1080,1920,30
EV=json.load(open('events.json')); DUR=float(subprocess.check_output(['ffprobe','-v','error','-show_entries','format=duration','-of','csv=p=0','mix.wav']).decode()); NF=int(DUR*FPS)
SB='/usr/share/fonts/opentype/inter/Inter-Bold.otf'; SS='/usr/share/fonts/opentype/inter/Inter-SemiBold.otf'
import os
if not os.path.exists(SB): SB=SS
_F={}
def F(p,s):
    if (p,s) not in _F: _F[(p,s)]=ImageFont.truetype(p,s)
    return _F[(p,s)]
clues=[e for e in EV if e[0]=='clue']; ans=[e for e in EV if e[0]=='answer']; cnt=[e for e in EV if e[0]=='count']; END=[e for e in EV if e[0]=='end'][0]
NAMES=['VENUS','JUPITER','SATURN','MARS','URANUS']; COL=[(255,206,110),(255,160,100),(255,225,140),(255,110,70),(130,235,255)]
FACT=['243-day day · 225-day year','Great Red Spot ≈ Earth-sized','Less dense than water','Valles Marineris canyon','Tilted nearly 100°']
CLUE_TXT=['A day here lasts longer than its whole year','It has a storm as big as Earth','It could float in a giant bathtub','Home of the biggest canyon in the solar system','This planet spins on its side']
_C={}
def lay(key,h,fn,blur=8,alpha=200):
    if key in _C: return _C[key]
    l=Image.new('RGBA',(W,h),(0,0,0,0)); fn(ImageDraw.Draw(l))
    s=Image.new('RGBA',(W,h),(0,0,0,0)); s.putalpha(l.split()[3].point(lambda v:v*alpha//255).filter(ImageFilter.GaussianBlur(blur)))
    o=Image.alpha_composite(s,l); _C[key]=o; return o
def wrap(d,txt,f,maxw):
    ws=txt.split(); lines=[[]]
    for w in ws:
        if d.textlength(' '.join(lines[-1]+[w]),font=f)>maxw and lines[-1]: lines.append([])
        lines[-1].append(w)
    return [' '.join(l) for l in lines]
def center_lines(d,lines,f,y,fill,lh):
    for ln in lines: d.text((W/2,y),ln,font=f,fill=fill,anchor='ma'); y+=lh
def clue_layer(i):
    def dr(d):
        f=F(SB,78); center_lines(d,wrap(d,CLUE_TXT[i],f,W-170),f,20,'white',92)
    return lay(('clue',i),330,dr)
def round_layer(i):
    def dr(d):
        txt='FINAL ROUND' if i==4 else f'ROUND {i+1}/5'; f=F(SB,40); tw=d.textlength(txt,font=f)
        d.rounded_rectangle([W/2-tw/2-34,10,W/2+tw/2+34,78],34,fill=(124,77,255)); d.text((W/2,44),txt,font=f,fill='white',anchor='mm')
        for k in range(5):
            x=W/2-120+k*60; d.ellipse([x-12,100,x+12,124],fill=(255,214,90) if k<i else ((255,255,255) if k==i else (255,255,255,90)))
    return lay(('round',i),150,dr,alpha=120)
def name_layer(i):
    def dr(d):
        d.text((W/2,10),NAMES[i],font=F(SB,170),fill=COL[i],anchor='ma'); d.text((W/2,210),FACT[i],font=F(SS,46),fill='white',anchor='ma')
    return lay(('name',i),300,dr,blur=10,alpha=230)
def count_layer(n,fr):
    d0=Image.new('RGBA',(400,400),(0,0,0,0)); d=ImageDraw.Draw(d0)
    d.ellipse([60,60,340,340],fill=(20,14,50,200)); d.arc([60,60,340,340],-90,-90+360*(1-fr),fill=(255,214,90),width=18)
    d.text((200,200),str(n),font=F(SB,150),fill='white',anchor='mm'); return d0
def hook_layer():
    def dr(d):
        d.text((W/2,10),'GUESS',font=F(SB,150),fill='white',anchor='ma'); d.text((W/2,170),'THE PLANET',font=F(SB,128),fill=(255,214,90),anchor='ma')
        d.text((W/2,330),'1 clue · 5 rounds · 2 seconds each',font=F(SS,44),fill='white',anchor='ma')
    return lay('hook',420,dr,blur=12,alpha=230)
def end_layer():
    def dr(d):
        d.text((W/2,10),'How many',font=F(SB,120),fill='white',anchor='ma'); d.text((W/2,150),'did you get?',font=F(SB,120),fill='white',anchor='ma')
        tw=d.textlength('Comment your score  _/5',font=F(SB,56)); d.rounded_rectangle([W/2-tw/2-40,310,W/2+tw/2+40,410],50,fill=(255,214,90))
        d.text((W/2,360),'Comment your score  _/5',font=F(SB,56),fill=(30,20,60),anchor='mm')
    return lay('end',440,dr,blur=12,alpha=220)
def popscale(img,t0,t):
    x=min(1,max(0,(t-t0)/0.22)); s=(1-(1-x)**3)*(1+0.18*math.sin(x*math.pi))
    if x>=1: return img,0,0
    s=max(0.05,s); w,h=img.size; nw,nh=max(1,int(w*s)),max(1,int(h*s)); return img.resize((nw,nh)),(w-nw)//2,(h-nh)//2
def put(img,l,x,y,t0,t):
    l2,dx,dy=popscale(l,t0,t); img.alpha_composite(l2,(int(x+dx),int(y+dy)))
def overlay(img,t):
    img=img.convert('RGBA')
    r=-1
    for i,c in enumerate(clues):
        if t>=c[2]-0.05: r=i
    if t>=END[2]-0.05: put(img,end_layer(),0,200,END[2],t)
    elif r<0: put(img,hook_layer(),0,170,0.0,t)
    else:
        img.alpha_composite(round_layer(r),(0,150))
        a=ans[r][2]
        if t<a: put(img,clue_layer(r),0,330,clues[r][2],t)
        else: put(img,name_layer(r),0,320,a,t)
        c=cnt[r]
        if c[2]<=t<a:
            u=(t-c[2])/(c[3]-c[2]); n=3-min(2,int(u*3)); fr=(u*3)%1
            l=count_layer(n,fr); l2,dx,dy=popscale(l,c[2]+(3-n)*0.5,t); img.alpha_composite(l2,(340+dx,1290+dy))
    # progress bar
    d=ImageDraw.Draw(img); fr=min(1,t/END[3]); d.rounded_rectangle([60,100,W-60,112],6,fill=(255,255,255,60)); d.rounded_rectangle([60,100,60+max(12,int((W-120)*fr)),112],6,fill=(255,214,90))
    return img.convert('RGB')
if __name__=='__main__':
    PORT=8791; srv=http.server.ThreadingHTTPServer(('127.0.0.1',PORT),functools.partial(http.server.SimpleHTTPRequestHandler,directory='.')); srv.RequestHandlerClass.log_message=lambda *a:None
    threading.Thread(target=srv.serve_forever,daemon=True).start()
    with sync_playwright() as p:
        br=p.chromium.launch(args=['--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist']); pg=br.new_page(viewport={'width':W,'height':H}); pg.on('pageerror',lambda e:print('PAGEERR',e))
        pg.goto(f'http://127.0.0.1:{PORT}/scene.html'); pg.wait_for_function('window.READY===true',timeout=90000); pg.evaluate('setEv('+json.dumps(EV)+')')
        grab=lambda t: overlay(Image.open(io.BytesIO(base64.b64decode(pg.evaluate(f'renderAt({t})').split(',')[1]))),t)
        if len(sys.argv)>1:
            for tt in sys.argv[1:]: grab(float(tt)).save(f'/tmp/q_{tt}.jpg',quality=88)
        else:
            ff=subprocess.Popen(['ffmpeg','-y','-loglevel','error','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r',str(FPS),'-i','-','-i','mix.wav','-c:v','libx264','-preset','veryfast','-crf','18','-pix_fmt','yuv420p','-c:a','aac','-b:a','192k','-shortest','-movflags','+faststart','out.mp4'],stdin=subprocess.PIPE)
            t0=time.time()
            for i in range(NF): ff.stdin.write(np.asarray(grab(i/FPS)).tobytes())
            ff.stdin.close(); ff.wait(); print('done',round(time.time()-t0))
        br.close()
    srv.shutdown()
