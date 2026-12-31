"""미리보기 서버: python3 serve.py [포트]. site/ 폴더만 내보내고, 영상 구간 요청(Range)을 지원한다"""
import os,re,sys
from http.server import ThreadingHTTPServer,SimpleHTTPRequestHandler
ROOT=os.path.join(os.path.dirname(os.path.abspath(__file__)),'site')
class H(SimpleHTTPRequestHandler):
    protocol_version='HTTP/1.1'; extensions_map={**SimpleHTTPRequestHandler.extensions_map,'.webm':'video/webm','.mp4':'video/mp4','.woff2':'font/woff2','.js':'text/javascript; charset=utf-8'}
    def __init__(s,*a,**k): super().__init__(*a,directory=ROOT,**k)
    def list_directory(s,p): s.send_error(404)
    def end_headers(s): s.send_header('Cache-Control','no-cache'); s.send_header('Accept-Ranges','bytes'); s.send_header('X-Content-Type-Options','nosniff'); super().end_headers()
    def log_message(s,*a): pass
    def outside(s):
        """Cloudflare 터널로 들어온 요청은 받지 않는다. 밖에 여는 것은 serve_public.py(12313) 하나뿐이다"""
        if not any(k in s.headers for k in('Cf-Ray','Cf-Connecting-Ip','Cdn-Loop')): return False
        b='<!doctype html><meta charset="utf-8"><title>원내용 주소</title><body style="font:17px/1.7 sans-serif;padding:40px;background:#0b1018;color:#fff">이 주소는 원내용입니다. 터널의 서비스 주소를 http://localhost:12313 으로 바꿔 주세요.'.encode(); s.send_response(403); s.send_header('Content-Type','text/html; charset=utf-8'); s.send_header('Content-Length',str(len(b))); s.end_headers(); s.command!='HEAD' and s.wfile.write(b); return True
    def do_HEAD(s): s.outside() or super().do_HEAD()
    def do_GET(s):
        if s.outside(): return
        m=re.fullmatch(r'bytes=(\d*)-(\d*)',s.headers.get('Range','')); p=s.translate_path(s.path)
        if not m or not os.path.isfile(p) or not(m[1] or m[2]): return super().do_GET()
        n=os.path.getsize(p); a,b=(int(m[1]),int(m[2]) if m[2] else n-1) if m[1] else (max(0,n-int(m[2])),n-1); b=min(b,n-1)
        if a>b: s.send_response(416); s.send_header('Content-Range',f'bytes */{n}'); s.send_header('Content-Length','0'); return s.end_headers()
        s.send_response(206); s.send_header('Content-Type',s.guess_type(p)); s.send_header('Content-Range',f'bytes {a}-{b}/{n}'); s.send_header('Content-Length',str(b-a+1)); s.end_headers()
        with open(p,'rb') as f:
            f.seek(a); r=b-a+1
            while r>0:
                d=f.read(min(r,1<<18))
                if not d: break
                try: s.wfile.write(d)
                except (BrokenPipeError,ConnectionResetError): return
                r-=len(d)
if __name__=='__main__':
    port=int(sys.argv[1]) if len(sys.argv)>1 else 12312; print(f'http://0.0.0.0:{port}',flush=True); ThreadingHTTPServer(('0.0.0.0',port),H).serve_forever()
