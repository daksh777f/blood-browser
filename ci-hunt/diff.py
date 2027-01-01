import base64, json, pathlib, re, subprocess, sys, time
here = pathlib.Path(__file__).parent.resolve()
def run(cmd):
    try: return subprocess.run(cmd, capture_output=True, timeout=120).stdout.decode('utf-8', 'replace')
    except subprocess.TimeoutExpired: return 'TIMEOUT'
def decode(t):
    m = re.search(r'@@([A-Za-z0-9+/=]+)@@', t)
    return json.loads(base64.b64decode(m.group(1))) if m else {}
def chrome(url):
    return run(['google-chrome', '--headless=new', '--disable-gpu', '--no-sandbox', '--virtual-time-budget=60000', '--dump-dom', url])
def blood(side, url):
    return run([str(here.parent / 'bins' / side), 'html', url, '--wait-for', 'pre'])
server = subprocess.Popen([sys.executable, '-m', 'http.server', '8765', '-d', str(here)], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
time.sleep(1)
url = 'http://127.0.0.1:8765/sw.html'
for side, out in [('chrome', run(['google-chrome','--headless=new','--disable-gpu','--no-sandbox','--timeout=8000','--dump-dom',url])), ('base', blood('base', url)), ('head', blood('head', url))]:
    print('##### service worker', side, re.findall(r'<pre>(.*?)</pre>', out, re.S))
server.terminate()
