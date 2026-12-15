import ast, json, os, sys, webbrowser, threading, argparse
from pathlib import Path
from http.server import ThreadingHTTPServer, BaseHTTPRequestHandler
from urllib.parse import urlparse, parse_qs
import mimetypes, secrets
from universal import scan
def main():
 parser=argparse.ArgumentParser(); parser.add_argument('directory',nargs='?',default='.'); parser.add_argument('--port',type=int,default=0); parser.add_argument('--no-browser',action='store_true'); args=parser.parse_args(); root=Path(args.directory).resolve()
 if not root.is_dir(): parser.error('Directory does not exist')
 token=secrets.token_urlsafe(24); indexed=set(); lock=threading.Lock()
 class Handler(BaseHTTPRequestHandler):
  def do_GET(self):
   path=urlparse(self.path).path
   if self.headers.get('Host') != f'127.0.0.1:{server.server_port}': self.send_error(403); return
   if path=='/api/scan':
    if self.headers.get('Sec-Fetch-Site')=='cross-site': self.send_error(403); return
    with lock:
     result=scan(root); indexed.clear(); indexed.update(n['id'] for n in result['nodes'])
    data=json.dumps(result).encode(); mime='application/json'
   elif path=='/api/preview':
    q=parse_qs(urlparse(self.path).query); name=q.get('file',[''])[0]
    if q.get('token',[''])[0]!=token or name not in indexed: self.send_error(403); return
    try:
     file=(root/name).resolve(); file.relative_to(root)
     if not file.is_file(): raise ValueError()
     ext=file.suffix.lower(); images={'.png','.jpg','.jpeg','.webp','.gif','.bmp','.ico'}
     if ext in images:
      with file.open('rb') as stream: data=stream.read(8*1024*1024+1)
      if len(data)>8*1024*1024: self.send_error(413); return
      mime=mimetypes.guess_type(file.name)[0] or 'application/octet-stream'
     else:
      with file.open('rb') as stream: raw=stream.read(128*1024+1)
      data=json.dumps({'text':raw[:128*1024].decode('utf-8','replace'),'truncated':len(raw)>128*1024}).encode(); mime='application/json'
    except (OSError,ValueError): self.send_error(404); return
   elif path=='/': data=Path(__file__).with_name('index.html').read_text().replace('__PREVIEW_TOKEN__',token).encode(); mime='text/html; charset=utf-8'
   else: self.send_error(404); return
   self.send_response(200); self.send_header('Content-Type',mime); self.send_header('Content-Length',str(len(data))); self.send_header('Cache-Control','no-store'); self.send_header('X-Content-Type-Options','nosniff'); self.send_header('Cross-Origin-Resource-Policy','same-origin'); self.send_header('Referrer-Policy','no-referrer'); self.end_headers(); self.wfile.write(data)
 server=ThreadingHTTPServer(('127.0.0.1',args.port),Handler); url=f'http://127.0.0.1:{server.server_port}'; print('RepoMap:',url,flush=True)
 if not args.no_browser: threading.Timer(.4,lambda:webbrowser.open(url)).start()
 try: server.serve_forever()
 except KeyboardInterrupt: pass
 finally: server.server_close()
if __name__=='__main__': main()
