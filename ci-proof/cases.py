import json, re, subprocess, sys, tempfile, os, html
CSS = "<style>.f{display:flex}.g{display:grid}.if{display:inline-flex}.fl{float:right}.a{position:absolute;left:200px}.ib{display:inline-block;padding:0 4px}.c{display:contents}</style>"
S = "<span>Releases</span><span>21</span>"
CASES = {
 "flex": f"<div class=f>{S}</div>", "grid": f"<div class=g>{S}</div>", "inline-flex": f"<span class=if>{S}</span>",
 "float": "<p>Sale<span class=fl>-20%</span></p>", "absolute": "<p>Sale<span class=a>-20%</span></p>",
 "padded-inline-block": "<p><i class=ib>a</i><i class=ib>b</i></p>", "plain-spans": f"<div>{S}</div>",
 "br-in-flex": "<div class=f><span>a</span><br><span>b</span></div>", "contents-in-flex": f"<div class=f><span class=c>{S}</span></div>",
 "empty-absolute-in-word": "<p>wo<span class=a></span>rd</p>", "flex-in-cell": f"<table><tr><td>x<td><div class=f>{S}</div></table>",
}
def run(args):
    return subprocess.run(args, capture_output=True, text=True, timeout=90).stdout
chrome, bins = sys.argv[1], sys.argv[2:]
for name, body in CASES.items():
    page = f"<!doctype html>{CSS}<body>{body}<script>var t=document.body.innerText;document.body.textContent='@@'+JSON.stringify(t)+'@@'</script>"
    f = tempfile.NamedTemporaryFile("w", suffix=".html", delete=False); f.write(page); f.close()
    dom = run([chrome, "--headless=new", "--no-sandbox", "--dump-dom", "file://" + f.name])
    m = re.search(r"@@(.*?)@@", dom, re.S)
    want = json.loads(html.unescape(m[1])).strip() if m else None
    got = [run([b, "text", "--html", CSS + body]).strip() for b in bins]
    print(f"CASE {name}: chrome={want!r} " + " ".join(f"{os.path.basename(b)}={g!r}" for b, g in zip(bins, got)))
