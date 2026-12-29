import sys,json,threading,functools,http.server,subprocess,base64,io
from playwright.sync_api import sync_playwright
SEGS=[0, 2.505, 7.396, 12.158, 15.812, 20.746, 24.72, 32.076, 36.507, 41.555]
CH=json.load(open('chunks.json'));DUR=float(subprocess.check_output(['ffprobe','-v','error','-show_entries','format=duration','-of','csv=p=0','mix.wav']).decode())
D=dict(segs=SEGS,chunks=CH,dur=DUR)
class Q(http.server.SimpleHTTPRequestHandler):
    def log_message(s,*a):pass
s=http.server.ThreadingHTTPServer(('127.0.0.1',0),functools.partial(Q,directory='.'));threading.Thread(target=s.serve_forever,daemon=True).start()
with sync_playwright() as p:
    b=p.chromium.launch();g=b.new_page(viewport={'width':1080,'height':1920});g.on('pageerror',lambda e:print('ERR',e,flush=True));g.on('console',lambda m:print('CON',m.text,flush=True))
    g.add_init_script('window.DATA='+json.dumps(D));g.goto(f'http://127.0.0.1:{s.server_port}/scene.html');g.wait_for_function('window.READY===true',timeout=40000)
    def fr(t):
        g.evaluate(f'renderAt({t})');u=g.evaluate("document.getElementById('c').toDataURL('image/jpeg',0.93)");return base64.b64decode(u.split(',')[1])
    if len(sys.argv)>1:
        from PIL import Image
        T=[float(x) for x in sys.argv[1:]];c=5;S=Image.new('RGB',(c*216,((len(T)+c-1)//c)*384))
        for i,t in enumerate(T): S.paste(Image.open(io.BytesIO(fr(t))).resize((216,384)),(i%c*216,i//c*384))
        S.save('/tmp/claude-0/psheet.jpg')
    else:
        ff=subprocess.Popen(['ffmpeg','-y','-loglevel','error','-f','image2pipe','-c:v','mjpeg','-r','30','-i','-','-i','mix.wav','-c:v','libx264','-preset','veryfast','-crf','20','-pix_fmt','yuv420p','-c:a','aac','-b:a','192k','-shortest','-movflags','+faststart','out.mp4'],stdin=subprocess.PIPE)
        for i in range(int(DUR*30)+1): ff.stdin.write(fr(i/30))
        ff.stdin.close();ff.wait();print('done')
    b.close()
