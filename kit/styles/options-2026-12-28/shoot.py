import sys,threading,functools,http.server,base64
from playwright.sync_api import sync_playwright
class Q(http.server.SimpleHTTPRequestHandler):
    def log_message(s,*a):pass
s=http.server.ThreadingHTTPServer(('127.0.0.1',0),functools.partial(Q,directory='.'));threading.Thread(target=s.serve_forever,daemon=True).start()
with sync_playwright() as p:
    b=p.chromium.launch(args=['--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist'])
    for job in sys.argv[1:]:
        page,st=job.split(':');g=b.new_page(viewport={'width':1080,'height':1920});g.on('pageerror',lambda e:print('ERR',e,flush=True))
        g.goto(f'http://127.0.0.1:{s.server_port}/{page}?s={st}');g.wait_for_function('window.READY===true',timeout=90000)
        u=g.evaluate("document.querySelector('canvas').toDataURL('image/png')");open(f'out_{st}.png','wb').write(base64.b64decode(u.split(',')[1]));print('ok',st,flush=True);g.close()
    b.close()
