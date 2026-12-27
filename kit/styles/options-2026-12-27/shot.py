import sys,json,threading,functools,http.server,subprocess,os,numpy as np,soundfile as sf,base64
from playwright.sync_api import sync_playwright
FPS=24; os.chdir('/tmp/opt')
TXT={r[0]:r[2] for r in json.load(open('lines.json'))}
START={'b':[.1,None,None],'c':[.1,None,None],'d':[.35,None,None]}; GAP={'b':[0,.45,.4],'c':[0,.55,1.5],'d':[0,.12,2.2]}; TAIL={'b':1.7,'c':3.7,'d':2.6}
def data(fake=False):
    D={}
    for k in 'bcd':
        t=START[k][0]; L=[]
        for i in range(3):
            id=f'{k}{i+1}'; f=f'{id}.wav'; d=sf.info(f).duration if os.path.exists(f) else len(TXT[id])/15; t+=GAP[k][i]; L.append(dict(id=id,t=round(t,3),d=round(d,3),x=TXT[id])); t+=d
        D[k]=L; D['dur_'+k]=round(t+TAIL[k],2)
        n=int(D['dur_'+k]*FPS)+3; env=[0]*n
        for l in L:
            if not os.path.exists(l['id']+'.wav'): continue
            v,r=sf.read(l['id']+'.wav')
            for i in range(int(l['d']*FPS)+1):
                w=v[int(i/FPS*r):int((i+1)/FPS*r)]
                if len(w): env[min(n-1,int(l['t']*FPS)+i)]=round(float(min(1,np.sqrt((w**2).mean())*4.2)),3)
        D['env_'+k]=env
    return D
def run(page,k,times,out=None):
    D=data()
    if k=='p': D['env']=[]; D['dur']=json.load(open('web/pick.json'))['dur']
    else: D['env']=D['env_'+k]; D['dur']=D['dur_'+k]
    class Q(http.server.SimpleHTTPRequestHandler):
        def log_message(s,*a):pass
    s=http.server.ThreadingHTTPServer(('127.0.0.1',0),functools.partial(Q,directory='/tmp/opt/web'));threading.Thread(target=s.serve_forever,daemon=True).start()
    with sync_playwright() as p:
        b=p.chromium.launch(args=['--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist']);g=b.new_page(viewport={'width':1080,'height':1920});g.on('pageerror',lambda e:print('ERR',e,flush=True));g.add_init_script('window.DATA='+json.dumps(D))
        g.goto(f'http://127.0.0.1:{s.server_port}/{page}.html');g.wait_for_function('window.READY===true',timeout=40000)
        def fr(t): g.evaluate(f'renderAt({t})'); return g.screenshot(type='jpeg',quality=94)
        if times:
            from PIL import Image;import io
            S=Image.new('RGB',(len(times)*300 if len(times)<8 else (len(times)+1)//2*300,533*(1 if len(times)<8 else 2)));c=S.width//300
            for i,t in enumerate(times): S.paste(Image.open(io.BytesIO(fr(t))).resize((300,533)),(i%c*300,i//c*533))
            S.save(f'/tmp/opt/{page}.jpg')
        else:
            ff=subprocess.Popen(['ffmpeg','-y','-loglevel','error','-f','image2pipe','-c:v','mjpeg','-r',str(FPS),'-i','-','-c:v','libx264','-preset','veryfast','-crf','20','-pix_fmt','yuv420p',out],stdin=subprocess.PIPE)
            for i in range(int(D['dur']*FPS)): ff.stdin.write(fr(i/FPS))
            ff.stdin.close();ff.wait()
        b.close()
    return D
if __name__=='__main__':
    run(sys.argv[1],sys.argv[2],[float(x) for x in sys.argv[3:]],f'/tmp/opt/{sys.argv[2]}_v.mp4')
