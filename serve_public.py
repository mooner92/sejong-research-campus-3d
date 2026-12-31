"""밖에 여는 페이지 서버: python3 serve_public.py [포트=12313] [폴더]
- 이 컴퓨터 안(127.0.0.1)에서만 받는다. 밖에서는 Cloudflare 터널을 거쳐야만 들어온다
- 켤 때 훑어 둔 파일 목록에 있는 것만 내보낸다. 주소로 받은 글자를 파일 경로로 쓰지 않으므로 폴더 밖으로 나갈 수 없다
- GET 과 HEAD 만 받고, 느린 연결은 끊고, 동시에 받는 연결 수를 제한한다. 방문자가 보내는 것은 아무것도 저장하거나 실행하지 않는다"""
import os,re,sys,threading,mimetypes,urllib.parse as U,time
from http.server import ThreadingHTTPServer,BaseHTTPRequestHandler
from email.utils import formatdate
PORT=int(sys.argv[1]) if len(sys.argv)>1 else 12313; ROOT=os.path.realpath(sys.argv[2] if len(sys.argv)>2 else '/srv/public')
TYPE={'.html':'text/html; charset=utf-8','.js':'text/javascript; charset=utf-8','.css':'text/css; charset=utf-8','.svg':'image/svg+xml','.ico':'image/x-icon','.png':'image/png','.jpg':'image/jpeg','.mp4':'video/mp4','.woff2':'font/woff2','.txt':'text/plain; charset=utf-8'}
def scan():
    o={}
    for r,_,F in os.walk(ROOT):
        for f in F:
            p=os.path.join(r,f); e=os.path.splitext(f)[1]
            if e in TYPE and not f.startswith('.') and not os.path.islink(p): s=os.stat(p); o['/'+os.path.relpath(p,ROOT)]=(p,s.st_size,int(s.st_mtime),TYPE[e])
    o['/']=o['/index.html']; return o
FILES=scan(); SLOT=threading.BoundedSemaphore(160)
SAFE={'Content-Security-Policy':"default-src 'none'; script-src 'self'; style-src 'self' 'unsafe-inline'; img-src 'self' data: blob:; media-src 'self' blob:; font-src 'self'; connect-src 'self'; base-uri 'none'; form-action 'none'; frame-ancestors 'none'",'X-Content-Type-Options':'nosniff','X-Frame-Options':'DENY','Referrer-Policy':'no-referrer','Permissions-Policy':'camera=(), microphone=(), geolocation=(), payment=(), usb=()','Cross-Origin-Opener-Policy':'same-origin','Cross-Origin-Resource-Policy':'same-origin','X-Robots-Tag':'noindex, nofollow'}
class H(BaseHTTPRequestHandler):
    protocol_version='HTTP/1.1'; timeout=25
    def version_string(s): return 'web'
    def log_message(s,*a): pass
    def head(s,c,h):
        s.send_response(c)
        for k,v in {**SAFE,**h}.items(): s.send_header(k,v)
        s.end_headers()
    def no(s,c): s.close_connection=True; s.head(c,{'Content-Length':'0','Connection':'close'})
    def send_error(s,code,*a,**k): s.no(code if code in(400,408,414,431) else 405 if code==501 else code)
    def do_HEAD(s): s.do_GET(False)
    def do_GET(s,body=True):
        q=FILES.get(U.unquote(s.path.split('?',1)[0].split('#',1)[0]))
        if not q: return s.no(404)
        p,ty=q[0],q[3]
        try: f=open(p,'rb')
        except OSError: return s.no(404)
        with f: s.give(f,ty,body)
    def give(s,f,ty,body):
        st=os.fstat(f.fileno()); n,t=st.st_size,int(st.st_mtime); tag=f'"{t:x}-{n:x}"'; h={'Content-Type':ty,'Accept-Ranges':'bytes','ETag':tag,'Last-Modified':formatdate(t,usegmt=True),'Cache-Control':'public, max-age=31536000, immutable' if '?v=' in s.path else 'public, max-age=86400' if ty.startswith(('image','font')) else 'no-cache'}
        if s.headers.get('If-None-Match')==tag: return s.head(304,h)
        a,b,c=0,n-1,200; m=re.fullmatch(r'bytes=(\d{0,15})-(\d{0,15})',s.headers.get('Range',''))
        if m and(m[1] or m[2]):
            a,b=(int(m[1]),min(int(m[2] or n-1),n-1)) if m[1] else (max(0,n-int(m[2])),n-1)
            if a>b: h['Content-Range']=f'bytes */{n}'; h['Content-Length']='0'; return s.head(416,h)
            c=206; h['Content-Range']=f'bytes {a}-{b}/{n}'
        h['Content-Length']=str(b-a+1); s.head(c,h)
        if not body: return
        f.seek(a); r=b-a+1
        while r>0:
            d=f.read(min(r,1<<18))
            if not d: break
            s.wfile.write(d); r-=len(d)
class Srv(ThreadingHTTPServer):
    daemon_threads=True; request_queue_size=128
    def process_request(s,rq,ad):
        if not SLOT.acquire(timeout=5): return s.shutdown_request(rq)
        super().process_request(rq,ad)
    def process_request_thread(s,rq,ad):
        try: super().process_request_thread(rq,ad)
        finally: SLOT.release()
    def handle_error(s,*a): pass
def again():
    global FILES
    while True: time.sleep(60); FILES=scan() or FILES          # 공개판을 새로 만들면 1분 안에 따라간다
if __name__=='__main__': threading.Thread(target=again,daemon=True).start(); print(f'http://127.0.0.1:{PORT} 파일 {len(FILES)-1}개',flush=True); Srv(('127.0.0.1',PORT),H).serve_forever()
