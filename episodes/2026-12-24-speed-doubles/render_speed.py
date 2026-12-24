import json, sys, base64, io, threading, subprocess, functools, http.server, time, math, os, numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
from playwright.sync_api import sync_playwright
W, H, FPS = 1080, 1920, 30
DUR = float(subprocess.check_output(['ffprobe','-v','error','-show_entries','format=duration','-of','csv=p=0','mix.wav']).decode()) if os.path.exists('mix.wav') else 35.5
NF = int(DUR * FPS)
SERIF='/usr/share/fonts/truetype/google-fonts/ofl/crimsontext/CrimsonText-Regular.ttf'; SERIFB=SERIF.replace('Regular','Bold')
SANS='/usr/share/fonts/opentype/inter/Inter-SemiBold.otf'; SANSB=SANS.replace('SemiBold','Bold')
if not os.path.exists(SERIFB): SERIFB=SERIF
if not os.path.exists(SANSB): SANSB=SANS
_F={}
def F(p,s):
    if (p,s) not in _F: _F[(p,s)]=ImageFont.truetype(p,s)
    return _F[(p,s)]
CH=json.load(open('chunks.json'))
def cs(txt):
    for c in CH:
        if c[1].startswith(txt): return c[2]
    raise KeyError(txt)
LIGHT=27.68; LOOP=33.35
_C={}
def shadowed(key,w,h,fn,blur=7,alpha=170):
    if key in _C: return _C[key]
    lay=Image.new('RGBA',(w,h),(0,0,0,0)); fn(ImageDraw.Draw(lay))
    sh=Image.new('RGBA',(w,h),(0,0,0,0)); sh.putalpha(lay.split()[3].point(lambda v: v*alpha//255).filter(ImageFilter.GaussianBlur(blur)))
    out=Image.alpha_composite(sh,lay); _C[key]=out; return out
def tracked_c(d,y,txt,f,sp,fill=(255,255,255)):
    w=sum(d.textlength(c,font=f)+sp for c in txt)-sp; x=(W-w)/2
    for c in txt: d.text((x,y),c,font=f,fill=fill); x+=d.textlength(c,font=f)+sp
def rr(d,box,r,fill): d.rounded_rectangle(box,r,fill=fill)
def hook():
    def dr(d):
        d.text((W/2,10),'YOUR SPEED',font=F(SANSB,118),fill=(255,214,90),anchor='ma')
        d.text((W/2,140),'DOUBLES EVERY SECOND',font=F(SANSB,76),fill='white',anchor='ma')
    return shadowed('hook',W,250,dr,blur=9,alpha=230)
def chip():
    def dr(d): d.text((W/2,8),'Your speed doubles every second',font=F(SERIF,54),fill='white',anchor='ma')
    return shadowed('chip',W,90,dr,blur=6,alpha=230)
def fmt(v):
    if v>=1e9: return f'{v/1e9:.2f} BILLION'
    if v>=1e6: return f'{v/1e6:,.1f} MILLION' if v<1e8 else f'{v/1e6:,.0f} MILLION'
    return f'{int(round(v)):,}'
def counter(t):
    sec=min(int(t),28) if t<LIGHT else 28
    if t>=LIGHT: val,unit,col='LIGHT SPEED','IMPOSSIBLE',(255,90,90)
    else:
        v=5*2**t; val=fmt(v); unit='km/h'; col=(255,255,255)
        if t>=8 and t<13: unit='km/h  ·  MACH %.0f'%(v/1235)
    def dr(d):
        rr(d,[W/2-150,6,W/2+150,64],30,(255,214,90)); d.text((W/2,35),f'SECOND {sec}',font=F(SANSB,40),fill=(30,30,30),anchor='mm')
        f=F(SANSB,120)
        if d.textlength(val,font=f)>W-100: f=F(SANSB,int(120*(W-100)/d.textlength(val,font=f)))
        d.text((W/2,82),val,font=f,fill=col,anchor='ma')
        tracked_c(d,222,unit,F(SANS,34),4,(255,255,255))
    return shadowed(('cnt',sec,val,unit),W,280,dr,blur=8,alpha=200)
def x2():
    def dr(d): d.text((10,0),'×2',font=F(SANSB,88),fill=(255,214,90))
    return shadowed('x2',200,120,dr,blur=6,alpha=200)
def pill(txt,bg,size=62):
    def dr(d):
        f=F(SANSB,size); tw=d.textlength(txt,font=f); rr(d,[20,14,20+tw+64,14+size+44],26,bg); d.text((52,32),txt,font=f,fill='white')
    lay=shadowed(('pill',txt,bg,size),W,size+90,dr,blur=10,alpha=140); bb=lay.getbbox(); return lay.crop(bb)
def abcard(L,txt,col):
    def dr(d):
        rr(d,[10,10,470,250],30,col); d.ellipse([34,34,124,124],fill=(255,255,255)); d.text((79,79),L,font=F(SANSB,60),fill=col,anchor='mm')
        y=140
        for ln in txt.split('\n'): d.text((36,y),ln,font=F(SANSB,44),fill='white'); y+=52
    return shadowed(('ab',L),480,270,dr,blur=10,alpha=140)
def scale_pop(lay,t0,t):
    x=min(1,max(0,(t-t0)/0.22)); s=(1-(1-x)**3)*(1+0.18*math.sin(x*math.pi))
    if x>=1: return lay,0,0
    s=max(0.05,s); w,h=lay.size; nw,nh=max(1,int(w*s)),max(1,int(h*s)); return lay.resize((nw,nh),Image.BILINEAR),(w-nw)//2,(h-nh)//2
def place(img,lay,x,y,t0,t,tilt=0):
    if tilt: lay=lay.rotate(tilt,resample=Image.BICUBIC,expand=True)
    l2,dx,dy=scale_pop(lay,t0,t); img.alpha_composite(l2,(int(x+dx),int(y+dy)))
EV=[(3.15,5.75,lambda: pill('FASTEST HUMAN: ~45 km/h',(60,70,140),54),150,0),
    (4.55,7.9,lambda: pill('CHEETAH: ~104 km/h',(214,140,40)),220,0),
    (7.95,10.3,lambda: pill('BOOM! MACH 1',(214,48,49),78),280,-3),
    (12.4,13.0,lambda: pill('RE-ENTRY SPEED',(230,110,40)),260,0),
    (12.98,17.9,lambda: pill('ESCAPE VELOCITY: 40,300 km/h',(60,150,120),50),120,0),
    (17.08,20.5,lambda: pill('FASTEST SPACECRAFT: ~692,000 km/h',(60,70,140),46),100,0),
    (LIGHT,32.1,lambda: pill('LIGHT: 1.08 BILLION km/h',(214,48,49),56),160,0),
    (cs('So be honest'),LOOP,lambda: pill('COMMENT YOUR SECOND 👇'.replace(' 👇',''),(255,170,0),64),220,2)]
AB=[(cs('Quick'),'A','tapped out\nalready',(214,72,66),40),(cs('Quick')+1.8,'B','going all\nthe way',(60,130,210),560)]
def disp(s): return s.replace('five thousand','5,000').replace('Eighteen.','18.').replace('Thirteen.','13.').replace('Twenty-five.','25.').replace('Twenty-six.','26.').replace('Twenty-seven.','27.').replace('Four.','4.').replace('Five.','5.').replace('Eight.','8.').replace('Ten.','10.')
def chunk_words(c):
    _,txt,a,b=c; ws=disp(txt).split(); wt=[len(w)+2+(3 if w[-1] in '.?:,' else 0) for w in ws]; tot=sum(wt); st=[]; x=a
    for w_ in wt: st.append(x); x+=(b-a)*w_/tot
    return ws,st
CW=[chunk_words(c) for c in CH]
def caption_layer(i,k):
    ws,_=CW[i]
    def dr(d):
        f=F(SANSB,70); lines=[[]]; cur=0
        for j,w in enumerate(ws):
            wl=d.textlength(w+' ',font=f)
            if cur+wl>W-160 and lines[-1]: lines.append([]); cur=0
            lines[-1].append(j); cur+=wl
        y=20
        for ln in lines:
            tw=d.textlength(' '.join(ws[j] for j in ln),font=f); x=(W-tw)/2
            for j in ln: d.text((x,y),ws[j],font=f,fill=(255,214,90) if j==k else 'white',stroke_width=5,stroke_fill=(20,20,30)); x+=d.textlength(ws[j]+' ',font=f)
            y+=84
    return shadowed(('cap',i,k),W,300,dr,blur=8,alpha=150)
_sh=np.zeros((H,W,4),np.uint8); _y=np.arange(H)
_a=np.clip(np.maximum((560-_y)/560*130,(_y-1380)/540*140),0,140).astype(np.uint8); _sh[...,3]=_a[:,None]; SHADE=Image.fromarray(_sh,'RGBA')
def overlay(img,T0):
    img=img.convert('RGBA'); img.alpha_composite(SHADE)
    t=T0 if T0<LOOP else max(0,T0-LOOP-0.45)
    looping=T0>=LOOP
    if t<2.4 and (not looping or True):
        img.alpha_composite(hook(),(0,140)); img.alpha_composite(counter(t),(0,420))
    else:
        img.alpha_composite(chip(),(0,140)); img.alpha_composite(counter(t),(0,240))
        fs=t%1
        if 1<=t<LIGHT and fs<0.45: place(img,x2(),W-250,245,math.floor(t),t)
    if not looping:
        for k,(a,b,fn,y,tilt) in enumerate(EV):
            if a<=t<b: lay=fn(); place(img,lay,(W-lay.size[0])//2,560 if y else 560,a,t,tilt)
        if cs('Quick')<=t<24.6:
            for a,L,txt,col,x in AB:
                if t>=a: place(img,abcard(L,txt,col),x,700,a,t)
        for i,c in enumerate(CH):
            nxt=CH[i+1][2] if i+1<len(CH) else c[3]+0.6
            if c[2]-0.03<=t<min(nxt-0.03,c[3]+0.5):
                ws,st=CW[i]; k=max(j for j in range(len(ws)) if st[j]<=max(t,c[2])); img.alpha_composite(caption_layer(i,k),(0,1440)); break
        if LIGHT<=t<LIGHT+0.9:
            a=int(255*(1-(t-LIGHT)/0.9)**1.5); img.alpha_composite(Image.new('RGBA',img.size,(255,255,255,a)))
    else:
        # loop tail: carry the final caption into the restart frame
        c=CH[-1]; ws,st=CW[-1]
        if T0<c[3]+0.5: img.alpha_composite(caption_layer(len(CH)-1,len(ws)-1),(0,1440))
    if 8.0<=t<8.25 and not looping:
        a=int(160*(1-(t-8)/0.25)); img.alpha_composite(Image.new('RGBA',img.size,(255,255,255,a)))
    return img.convert('RGB')
if __name__=='__main__':
    PORT=8781
    srv=http.server.ThreadingHTTPServer(('127.0.0.1',PORT),functools.partial(http.server.SimpleHTTPRequestHandler,directory='.')); srv.RequestHandlerClass.log_message=lambda *a: None
    threading.Thread(target=srv.serve_forever,daemon=True).start()
    with sync_playwright() as p:
        br=p.chromium.launch(args=['--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist'])
        pg=br.new_page(viewport={'width':W,'height':H}); pg.on('pageerror',lambda e: print('PAGEERR',e))
        pg.goto(f'http://127.0.0.1:{PORT}/scene.html'); pg.wait_for_function('window.READY===true',timeout=90000)
        def grab(t): u=pg.evaluate(f'renderAt({t})'); return overlay(Image.open(io.BytesIO(base64.b64decode(u.split(',')[1]))),t)
        if len(sys.argv)>1:
            for tt in sys.argv[1:]: grab(float(tt)).save(f'/tmp/v_{tt}.jpg',quality=88)
        else:
            ff=subprocess.Popen(['ffmpeg','-y','-loglevel','error','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r',str(FPS),'-i','-','-i','mix.wav','-c:v','libx264','-preset','veryfast','-crf','18','-pix_fmt','yuv420p','-c:a','aac','-b:a','192k','-shortest','-movflags','+faststart','out.mp4'],stdin=subprocess.PIPE)
            t0=time.time()
            for i in range(NF): ff.stdin.write(np.asarray(grab(i/FPS)).tobytes())
            ff.stdin.close(); ff.wait(); print('done',round(time.time()-t0))
        br.close()
    srv.shutdown()
