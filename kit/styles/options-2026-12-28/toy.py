import threading,functools,http.server,base64,io
from playwright.sync_api import sync_playwright
from PIL import Image,ImageFilter,ImageEnhance,ImageDraw,ImageFont
class Q(http.server.SimpleHTTPRequestHandler):
    def log_message(s,*a):pass
s=http.server.ThreadingHTTPServer(('127.0.0.1',0),functools.partial(Q,directory='.'));threading.Thread(target=s.serve_forever,daemon=True).start()
with sync_playwright() as p:
    b=p.chromium.launch(args=['--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist']);g=b.new_page(viewport={'width':1080,'height':1920})
    g.goto(f'http://127.0.0.1:{s.server_port}/loft.html');g.wait_for_function('window.READY===true',timeout=90000)
    g.evaluate('window.CAMO=[[6.2,9.5,9.8],[0.0,0.4,-0.6]]');u=g.evaluate('window.SHOT()');b.close()
im=Image.open(io.BytesIO(base64.b64decode(u.split(',')[1]))).convert('RGB');im=ImageEnhance.Color(im).enhance(1.35);im=ImageEnhance.Contrast(im).enhance(1.08)
bl=im.filter(ImageFilter.GaussianBlur(14));m=Image.new('L',im.size);md=ImageDraw.Draw(m)
for y in range(1920):
    d=abs(y-1000)/960; v=int(255*min(1,max(0,(d-0.28)/0.35))); md.line([(0,y),(1080,y)],fill=v)
im=Image.composite(bl,im,m);d=ImageDraw.Draw(im)
F=lambda z:ImageFont.truetype('/usr/share/fonts/truetype/google-fonts/ofl/montserrat/Montserrat[wght].ttf',z)
f=F(84);f.set_variation_by_name('Black') if hasattr(f,'set_variation_by_name') else None
def pill(t,y,z,bg,fg):
    f=F(z)
    try:f.set_variation_by_name('Black')
    except Exception:pass
    w=d.textlength(t,font=f);d.rounded_rectangle([540-w/2-36,y-z*.75,540+w/2+36,y+z*.75],radius=int(z*.5),fill=bg);d.text((540,y),t,font=f,fill=fg,anchor='mm')
pill('MONTH 2',240,84,(103,65,217),'white')
f=F(88)
try:f.set_variation_by_name('Black')
except Exception:pass
d.text((540,1600),'YEAST AND FUNGUS',font=f,fill='white',anchor='mm',stroke_width=12,stroke_fill=(20,24,48))
im.save('out_toy.png');print('ok')
