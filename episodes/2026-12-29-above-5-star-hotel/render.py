import json, sys, io, base64, threading, functools, http.server, subprocess, time, math, numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
from playwright.sync_api import sync_playwright
W,H,FPS=1080,1920,30
TIM=json.load(open('timing.json'));SEGS=[0]+[a for a,_ in TIM[1:]];CH=json.load(open('chunks.json'))
DUR=float(subprocess.check_output(['ffprobe','-v','error','-show_entries','format=duration','-of','csv=p=0','mix.wav']).decode())
MF='/usr/share/fonts/truetype/google-fonts/ofl/montserrat/Montserrat[wght].ttf'
_F={}
def F(sz,w='ExtraBold'):
    k=(sz,w)
    if k not in _F:
        f=ImageFont.truetype(MF,sz)
        try: f.set_variation_by_name(w)
        except Exception: pass
        _F[k]=f
    return _F[k]
DISP=[('a hundred and sixty dollars','$160'),('fifty thousand dollars','$50,000'),('A hundred thousand dollars','$100,000'),('fifty-five million dollars','$55 million'),('five meters','5 meters'),('five-star','5-star'),('eight days','8 days'),('one, two, three or four','1, 2, 3 or 4')]
def disp(s):
    for a,b in DISP: s=s.replace(a,b)
    return s
def seg(t):
    i=0
    while i+1<len(SEGS) and t>=SEGS[i+1]: i+=1
    return i
PRICE=[None,(160,'PER NIGHT'),(50000,'PER NIGHT'),(100000,'PER NIGHT'),(55000000,'FOR 8 DAYS'),None]
def outlined(d,xy,txt,f,fill='white',sw=10,anchor='mm'):
    d.text(xy,txt,font=f,fill=fill,anchor=anchor,stroke_width=sw,stroke_fill=(0,0,0))
_cache={}
def layer(key,fn,blur=10):
    if key in _cache: return _cache[key]
    lay=Image.new('RGBA',(W,H),(0,0,0,0));fn(ImageDraw.Draw(lay))
    sh=Image.new('RGBA',(W,H),(0,0,0,0));sh.putalpha(lay.split()[3].point(lambda v:v*150//255).filter(ImageFilter.GaussianBlur(blur)))
    out=Image.alpha_composite(sh,lay);_cache[key]=out;return out
def price_layer(n,u):
    val,sub=PRICE[n];prev=[0,0,160,50000,100000,0][n];k=min(1,u/0.7);k=1-(1-k)**3;v=int(prev+(val-prev)*k)
    txt='$'+f'{v:,}'
    def dr(d):
        outlined(d,(W/2,190),txt,F(120,'Black'),sw=9);outlined(d,(W/2,290),sub,F(46,'Bold'),sw=6)
    return layer(('p',txt,sub),dr,8)
def title_layer():
    def dr(d):
        outlined(d,(W/2,230),"WHAT'S ABOVE",F(96,'Black'),sw=10);outlined(d,(W/2,350),'A 5-STAR HOTEL?',F(96,'Black'),fill=(255,214,70),sw=10)
    return layer('title',dr)
def grid_layer(u):
    def dr(d):
        for i,(x,y,p) in enumerate([(270,120,'$160'),(810,120,'$50,000'),(270,1080,'$100,000'),(810,1080,'$55M')]):
            d.ellipse([x-55,y-10,x+55,y+100],fill=(255,214,70),outline=(0,0,0),width=6);d.text((x,y+45),str(i+1),font=F(80,'Black'),fill=(0,0,0),anchor='mm')
            outlined(d,(x,y+150),p,F(58,'Black'),sw=7)
        d.line([(540,0),(540,H)],fill=(0,0,0),width=8);d.line([(0,960),(W,960)],fill=(0,0,0),width=8)
    return layer('grid',dr)
GROUPS=[]
for c in CH:
    ws=disp(c[1]).upper().split();wt=[len(w)+2+(3 if w[-1] in '.?,:' else 0) for w in ws];tot=sum(wt);st=[];x=c[2]
    for w_ in wt: st.append(x);x+=(c[3]-c[2])*w_/tot
    g=[];
    for j,w in enumerate(ws):
        g.append(j)
        if len(g)==3 or w[-1] in '.?,:' : GROUPS.append((c,[ws[q] for q in g],[st[q] for q in g]));g=[]
    if g: GROUPS.append((c,[ws[q] for q in g],[st[q] for q in g]))
def caption(img,t):
    for i,(c,ws,st) in enumerate(GROUPS):
        end=GROUPS[i+1][2][0] if i+1<len(GROUPS) else c[3]+0.5
        if st[0]-0.03<=t<min(end,c[3]+0.5) or (st[0]-0.03<=t<end and end-st[0]<1.2 and t<c[3]+0.5):
            k=max(j for j in range(len(ws)) if st[j]<=max(t,st[0]))
            def dr(d):
                f=F(92,'Black');txt=' '.join(ws);tw=d.textlength(txt,font=f);sc=min(1,960/tw);f=F(int(92*sc),'Black')
                x=(W-d.textlength(txt,font=f))/2
                for j,w in enumerate(ws):
                    d.text((x,1300),w,font=f,fill=(255,214,70) if j==k else 'white',anchor='lm',stroke_width=10,stroke_fill=(0,0,0));x+=d.textlength(w+' ',font=f)
            img.alpha_composite(layer(('c',i,k),dr,8));return
def overlay(img,t):
    img=img.convert('RGBA');n=seg(t);u=t-SEGS[n]
    if n==0: img.alpha_composite(title_layer())
    elif PRICE[n]: img.alpha_composite(price_layer(n,u))
    elif n==5 and u<(DUR-SEGS[5])-0.62: img.alpha_composite(grid_layer(u))
    if n==5 and u>=(DUR-SEGS[5])-0.62: img.alpha_composite(title_layer())
    else: caption(img,t)
    return img.convert('RGB')
if __name__=='__main__':
    srv=http.server.ThreadingHTTPServer(('127.0.0.1',0),functools.partial(http.server.SimpleHTTPRequestHandler,directory='.'));srv.RequestHandlerClass.log_message=lambda *a:None
    threading.Thread(target=srv.serve_forever,daemon=True).start()
    with sync_playwright() as p:
        br=p.chromium.launch(args=['--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist'])
        pg=br.new_page(viewport={'width':W,'height':H});pg.on('pageerror',lambda e:print('PAGEERR',e))
        pg.add_init_script(f'window.SEGS={json.dumps(SEGS)};window.DUR={DUR};')
        pg.goto(f'http://127.0.0.1:{srv.server_port}/scene.html');pg.wait_for_function('window.READY===true',timeout=90000)
        def grab(t):
            u=pg.evaluate(f'renderAt({t})');return overlay(Image.open(io.BytesIO(base64.b64decode(u.split(',')[1]))),t)
        if len(sys.argv)>1:
            T=[float(x) for x in sys.argv[1:]];c=5;S=Image.new('RGB',(c*216,((len(T)+c-1)//c)*384))
            for i,tt in enumerate(T): S.paste(grab(tt).resize((216,384)),(i%c*216,i//c*384))
            S.save('/tmp/claude-0/hsheet.jpg')
        else:
            ff=subprocess.Popen(['ffmpeg','-y','-loglevel','error','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r',str(FPS),'-i','-','-i','mix.wav','-c:v','libx264','-preset','veryfast','-crf','18','-pix_fmt','yuv420p','-c:a','aac','-b:a','192k','-shortest','-movflags','+faststart','out.mp4'],stdin=subprocess.PIPE)
            t0=time.time()
            for i in range(int(DUR*FPS)): ff.stdin.write(np.asarray(grab(i/FPS)).tobytes())
            ff.stdin.close();ff.wait();print('done',round(time.time()-t0))
        br.close()
