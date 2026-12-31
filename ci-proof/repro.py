"""Serve two repro pages on loopback and print what a browser computed.

usage: python3 repro.py BROWSER [extra flags]   (BROWSER = chrome or blood-browser path)
"""
import http.server, threading, subprocess, sys, re, html, tempfile

PERF = """<!doctype html><p id=o>pending</p><script>
addEventListener('load', () => setTimeout(() => {
  const names = ['navigationStart','unloadEventStart','redirectStart','fetchStart','domainLookupStart',
    'domainLookupEnd','connectStart','secureConnectionStart','connectEnd','requestStart','responseStart',
    'responseEnd','domLoading','domInteractive','domContentLoadedEventStart','domContentLoadedEventEnd',
    'domComplete','loadEventStart','loadEventEnd'];
  document.getElementById('o').textContent = names.map(n => {
    try { performance.measure('m', n); return n + '=ok'; } catch (e) { return n + '=' + e.name; }
  }).join(' ') + ' | timing.responseStart>0=' + (performance.timing.responseStart > 0);
}, 0));
</script>"""
LABEL = """<!doctype html><p id=o>pending</p><fieldset disabled><label for=c>l</label><input type=checkbox id=c></fieldset><script>document.querySelector('label').click(); o.textContent = 'checked=' + c.checked</script>"""
FLEX = """<!doctype html><p id=o>pending</p><div id=f style="display:flex"><span>Releases</span><span>21</span></div><script>o.textContent = JSON.stringify(f.innerText)</script>"""
PAGE = """<!doctype html><p id=o>pending</p><img src=/slow><script>
navigator.serviceWorker.register('/sw.js');
navigator.serviceWorker.onmessage = e => document.getElementById('o').textContent = e.data;
navigator.serviceWorker.ready.then(r => r.active.postMessage('go'));
</script>"""
SW = """self.addEventListener('message', async e => {
  const names = ['Client','WindowClient','Clients','ServiceWorkerGlobalScope','ExtendableEvent','FetchEvent','ExtendableMessageEvent'];
  let out = names.map(n => n + '=' + typeof self[n]).join(' ');
  try { const list = await self.clients.matchAll({includeUncontrolled: true, type: 'window'});
    out += ' | matchAll=' + list.length + ' proto=' + Object.prototype.toString.call(list[0]) + ' focus=' + typeof list[0]?.focus;
    out += ' instanceof=' + (list[0] instanceof WindowClient);
  } catch (err) { out += ' | ' + err.name + ': ' + err.message; }
  e.source.postMessage(out);
});"""

class H(http.server.BaseHTTPRequestHandler):
    def do_GET(self):
        if self.path == "/slow":
            import time; time.sleep(4)
        body, kind = {"/perf": (PERF, "text/html"), "/sw": (PAGE, "text/html"), "/label": (LABEL, "text/html"), "/flex": (FLEX, "text/html"),
                      "/sw.js": (SW, "text/javascript")}.get(self.path, ("", "text/plain"))
        self.send_response(200 if body else 404)
        self.send_header("Content-Type", kind)
        self.end_headers()
        self.wfile.write(body.encode())
    def log_message(self, *a):
        pass

srv = http.server.ThreadingHTTPServer(("127.0.0.1", 0), H)
threading.Thread(target=srv.serve_forever, daemon=True).start()
exe, flags = sys.argv[1], sys.argv[2:]
for path in ("/perf", "/sw", "/label", "/flex"):
    url = f"http://127.0.0.1:{srv.server_address[1]}{path}"
    if "chrome" in exe.lower() and "blood" not in exe.lower():
        cmd = [exe, "--headless=new", "--no-sandbox", "--disable-gpu", "--user-data-dir=" + tempfile.mkdtemp(),
               "--dump-dom", url]
    else:
        cmd = [exe, "html", "--delay-ms", "1500", *flags, url]
    r = subprocess.run(cmd, capture_output=True, timeout=90)
    m = re.search(r"<p id=\"?o\"?>(.*?)</p>", r.stdout.decode("utf-8", "replace"), re.S)
    print(path, "->", html.unescape(m.group(1)) if m else r.stderr.decode()[-300:])
srv.shutdown()
