"""Serve site/ on this computer only. Tailscale Serve (or any proxy) puts it on the network. Usage: serve.py [port]"""
import functools,http.server,pathlib,sys
SITE=pathlib.Path(__file__).resolve().parent.parent/'site'
class H(http.server.SimpleHTTPRequestHandler):
    extensions_map={**http.server.SimpleHTTPRequestHandler.extensions_map,'.webp':'image/webp','.js':'text/javascript','.json':'application/json'}
    timeout=30  # drop a connection that stalls, because the site may be open to the internet
    def end_headers(self):
        self.send_header('Cache-Control','no-cache');self.send_header('X-Content-Type-Options','nosniff');self.send_header('X-Robots-Tag','noindex');super().end_headers()  # no-cache: browsers check for new prices each time
    def list_directory(self,path):self.send_error(404)
    def log_message(self,*a):pass
if __name__=='__main__':
    http.server.ThreadingHTTPServer(('127.0.0.1',int(sys.argv[1]) if len(sys.argv)>1 else 8780),functools.partial(H,directory=SITE)).serve_forever()
