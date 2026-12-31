#!/bin/bash
# Load public pages once each and keep the JSON notes (script errors, settle warnings).
BB=${BB:-$HOME/.local/bin/blood-browser}
out=${OUT:-$HOME/work/sites}; mkdir -p $out
for u in en.wikipedia.org/wiki/Web_browser github.com/context-dot-dev/blood-browser news.ycombinator.com \
  www.bbc.com www.theguardian.com stackoverflow.com/questions developer.mozilla.org/en-US/docs/Web/HTML \
  react.dev vuejs.org svelte.dev angular.dev nextjs.org tailwindcss.com www.npmjs.com/package/react \
  pypi.org/project/requests stripe.com/pricing supabase.com/pricing vercel.com www.cloudflare.com \
  www.apple.com www.amazon.com www.reddit.com/r/programming www.youtube.com linear.app www.notion.com; do
  n=$(echo "$u" | tr '/.' '__')
  timeout 60 $BB markdown --json --timeout 45000 "https://$u" >$out/$n.json 2>$out/$n.err
  echo "$n $? $(wc -c <$out/$n.json)"
done
python3 - "$out" <<'E'
import json,sys,glob,os
for f in sorted(glob.glob(sys.argv[1]+"/*.json")):
    try: d=json.load(open(f))
    except Exception: print(os.path.basename(f),"NOJSON",open(f[:-4]+"err").read()[:150]); continue
    n=d.get("notes") or []
    print(os.path.basename(f)[:-5], d.get("status"), len(d.get("content") or ""), [x[:150] for x in n][:4])
E
