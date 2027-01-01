import http.server,os,re,sys
# python srv.py <video.mp4>, then open http://127.0.0.1:8797/ and run make.js there. Pictures are saved in this folder.
V=sys.argv[1];D=os.path.dirname(os.path.abspath(__file__));N=os.path.getsize(V)
PAGE=b'''<!doctype html><body style="margin:0;background:#222"><video id=v src=/v muted preload=auto style="display:none"></video><canvas id=c></canvas><script>
const v=document.getElementById('v'),c=document.getElementById('c'),x=c.getContext('2d',{willReadFrequently:true});
const ready=new Promise((r,j)=>{v.onloadeddata=r;v.onerror=()=>j(v.error&&v.error.message)});
const seek=t=>new Promise(r=>{v.onseeked=()=>r();v.currentTime=t});
async function sheet(a,b,step,cols,w){await ready;const h=Math.round(w*v.videoHeight/v.videoWidth),n=Math.floor((b-a)/step+1e-6)+1;c.width=cols*w;c.height=Math.ceil(n/cols)*(h+2);x.fillStyle='#222';x.fillRect(0,0,c.width,c.height);x.font='bold 16px Arial';
 for(let i=0;i<n;i++){const t=a+i*step;await seek(t);const X=i%cols*w,Y=Math.floor(i/cols)*(h+2);x.drawImage(v,X,Y,w-2,h);x.fillStyle='#000';x.fillRect(X,Y,62,19);x.fillStyle='#ff0';x.fillText(t.toFixed(1),X+3,Y+15)}return [n,c.width,c.height]}
async function save(name,type='image/jpeg',q=.85){const b=await new Promise(r=>c.toBlob(r,type,q));await fetch('/save/'+name,{method:'POST',body:b});return name+' '+b.size}
const js=document.createElement('script');js.src='/gif.js';document.body.append(js);async function frame(t,name){await ready;await seek(t);c.width=v.videoWidth;c.height=v.videoHeight;x.drawImage(v,0,0);return save(name,'image/png')}
</script>'''
class H(http.server.BaseHTTPRequestHandler):
    protocol_version='HTTP/1.1'
    def log_message(s,*a):pass
    def out(s,b,t,code=200,h=()):
        s.send_response(code);s.send_header('Content-Type',t);s.send_header('Content-Length',str(len(b)));[s.send_header(*k) for k in h];s.end_headers();s.wfile.write(b)
    def do_GET(s):
        if s.path=='/v':
            m=re.match(r'bytes=(\d+)-(\d*)',s.headers.get('Range') or 'bytes=0-');a=int(m[1]);e=min(int(m[2]) if m[2] else N-1,a+4*1024*1024-1,N-1)
            with open(V,'rb') as f:f.seek(a);b=f.read(e-a+1)
            try:s.out(b,'video/mp4',206,[('Accept-Ranges','bytes'),('Content-Range',f'bytes {a}-{e}/{N}')])
            except ConnectionError:pass
        elif s.path=='/':s.out(PAGE,'text/html')
        else:
            p=os.path.join(D,os.path.basename(s.path))
            s.out(open(p,'rb').read(),'application/octet-stream') if os.path.isfile(p) else s.out(b'','text/plain',404)
    def do_POST(s):
        b=s.rfile.read(int(s.headers['Content-Length']));open(os.path.join(D,os.path.basename(s.path)),'wb').write(b);s.out(b'ok','text/plain')
http.server.ThreadingHTTPServer(('127.0.0.1',8797),H).serve_forever()
