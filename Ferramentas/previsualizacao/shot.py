import sys, json, asyncio, subprocess, time, os
from playwright.sync_api import sync_playwright
import threading, functools, http.server, socket
def _servidor():
    s = socket.socket()
    try:
        s.connect(('localhost', 8765)); s.close(); return
    except OSError: pass
    H = functools.partial(http.server.SimpleHTTPRequestHandler, directory='/home/claude')
    H.log_message = lambda *a: None
    srv = http.server.ThreadingHTTPServer(('localhost', 8765), H)
    threading.Thread(target=srv.serve_forever, daemon=True).start()
_servidor()
def run(url, out=None, w=1200, h=900, evalout=False, transparente=False):
    with sync_playwright() as p:
        b = p.chromium.launch(args=["--use-gl=angle","--use-angle=swiftshader","--enable-unsafe-swiftshader"])
        pg = b.new_page(viewport={'width':w,'height':h})
        pg.on('console', lambda m: print('CONSOLE', m.text) if m.type in ('error','warning') else None)
        pg.on('pageerror', lambda e: print('PAGEERR', e))
        pg.goto('http://localhost:8765'+url)
        pg.wait_for_function('window.done===true', timeout=60000)
        r = pg.evaluate('window.out') if evalout else None
        if out: pg.screenshot(path=out, omit_background=transparente)
        b.close(); return r
if __name__=='__main__':
    r = run(sys.argv[1], sys.argv[2] if len(sys.argv)>2 and sys.argv[2]!='-' else None, evalout=True)
    if r: print(json.dumps(r, ensure_ascii=False, indent=0)[:6000])
