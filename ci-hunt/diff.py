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
for name in ['diff4.html', 'diff5.html']:
    url = (here / name).as_uri()
    want = decode(chrome(url))
    for side in ['base', 'head']:
        got = decode(blood(side, url))
        diffs = [k for k in want if want[k] != got.get(k)]
        print(f'##### {name} {side}: {len(want)} checks, {len(diffs)} differ')
        for k in diffs:
            print(f'{k}\n   chrome: {want[k]!r}\n   blood : {got.get(k)!r}')
server = subprocess.Popen([sys.executable, '-m', 'http.server', '8765', '-d', str(here)], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
time.sleep(1)
url = 'http://127.0.0.1:8765/sw.html'
for side, out in [('chrome', chrome(url)), ('base', blood('base', url)), ('head', blood('head', url))]:
    print('##### service worker', side, re.findall(r'<pre>(.*?)</pre>', out, re.S))
server.terminate()
