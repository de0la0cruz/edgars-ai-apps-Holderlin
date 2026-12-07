"""Render a sanitized snapshot; no read access to chat, media or graph nodes."""
from html import escape
import json
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
data = json.loads((HERE / "crew.json").read_text())
lanes = data["lanes"]
assert set(row["id"] for row in lanes) == set(range(1, 8)) and len(lanes) == 7
status_classes = {"In progress": "working", "Blocked": "blocked", "Verified": "verified", "Ready for review": "review"}
cards = []
for lane in lanes:
    num = lane["id"]
    role, status, summary, nxt = (escape(lane[k]) for k in ("role", "status", "summary", "next"))
    css = status_classes[lane["status"]]
    coordinator = " coordinator" if num == 7 else ""
    suffix = '<span class="descriptor">Coordinator · Hölderlin for short</span>' if num == 7 else ""
    cards.append(f'''<article class="card{coordinator}" id="lane-{num}" data-state="{css}">
      <div class="card-head"><span class="role">{role}</span><span class="badge {css}">{status}</span></div>
      <h2>Hölderlin {num}</h2>{suffix}
      <p>{summary}</p>
      <details><summary>Next step</summary><p>{nxt}</p></details>
    </article>''')
html = '''<!doctype html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<meta name="robots" content="noindex,nofollow"><title>Hölderlin Operations</title>
<style>
:root{color-scheme:dark;--bg:#10211d;--ink:#eef2e7;--sub:#bcd0c3;--line:#456253;--green:#c5e388;--gold:#ffda8b;text-size-adjust:100%}
*{box-sizing:border-box}body{margin:0;background:radial-gradient(ellipse at top right,#253f31 0,transparent 42%),var(--bg);color:var(--ink);font:1rem/1.52 system-ui,sans-serif}
main{max-width:75rem;margin:auto;padding:clamp(1.1rem,5vw,3.8rem)}
header{margin:1rem 0 1.5rem}.eyebrow,.role{color:var(--green);font-size:.875rem;font-weight:700;letter-spacing:.1em;text-transform:uppercase}
h1{font:400 clamp(2.55rem,7.5vw,6rem)/.95 Georgia,serif;letter-spacing:-.05em;margin:.35em 0 .22em}
h1 em{font-weight:400;color:var(--green)}p{margin:.55rem 0 1rem;max-width:56ch;color:var(--sub)}
.time{font-size:.9rem;margin-top:1rem}.time strong{color:var(--ink)}
.controls{display:flex;flex-wrap:wrap;gap:.55rem;margin:1.2rem 0 .7rem}.controls button{font:inherit;border:1px solid var(--line);border-radius:2rem;background:#193328;color:var(--ink);padding:.43rem .85rem;min-height:44px;cursor:pointer}.controls button[aria-pressed="true"]{background:var(--green);color:#192819;border-color:var(--green)}
:focus-visible{outline:3px solid var(--gold);outline-offset:3px}#count{font-size:.9rem;min-height:1.4rem}
.grid{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:.85rem}
.card{background:#1a3229;border:1px solid var(--line);border-radius:1rem;padding:1.15rem;min-width:0}.card[hidden]{display:none}
.coordinator{grid-column:1/-1;background:#213c31;border-color:#7d9d73}.card-head{display:flex;justify-content:space-between;gap:.5rem;flex-wrap:wrap;align-items:center}
h2{font:400 1.9rem/1.15 Georgia,serif;margin:.28em 0}.descriptor{color:var(--sub);font-size:.9rem}
.badge{font-size:.875rem;display:inline-block;border-radius:2rem;padding:.24rem .66rem;background:#334a39;color:var(--ink);white-space:normal}
.badge.blocked{color:#ffdbac;background:#5a4129}.badge.working{background:#294b59;color:#d9f1ff}.badge.review{background:#4b3d5c;color:#f4dfff}.badge.verified{background:#37533c;color:#dcffd1}
details{padding:.55rem 0 0;border-top:1px solid var(--line)}summary{cursor:pointer;color:var(--green);font-weight:600;min-height:32px}details p{margin:.45rem 0 0}
footer{margin:1.4rem 0 0;color:var(--sub);font-size:.875rem}
@media(max-width:54rem){.grid{grid-template-columns:repeat(2,minmax(0,1fr))}}
@media(max-width:42rem){.grid{grid-template-columns:minmax(0,1fr)}main{padding:1rem}.card{padding:1rem}header{margin-top:.7rem}}
</style></head>
<body><main><header><div class="eyebrow">Private operations</div>
<h1>Hölderlin <em>Operations</em></h1>
<p>Six worker lanes and one coordinator. Each lane shows the assignment and the next step.</p>
<p class="time"><strong>Snapshot, not a live feed.</strong> Last updated <time datetime="UPDATED_ISO">UPDATED_TEXT UTC</time>.</p></header>
<div class="controls" aria-label="Filter lanes">
<button type="button" data-filter="all" aria-pressed="true">All lanes</button>
<button type="button" data-filter="working" aria-pressed="false">In progress</button>
<button type="button" data-filter="blocked" aria-pressed="false">Blocked</button>
<button type="button" data-filter="review" aria-pressed="false">Ready for review</button>
<button type="button" data-filter="verified" aria-pressed="false">Verified</button>
</div><p id="count" aria-live="polite">7 lanes shown</p>
<section aria-label="Operational lanes" class="grid">CARDS_MARKER</section>
<footer>Lane statuses describe the work, not whether a worker is currently online.</footer>
<script>
const buttons=[...document.querySelectorAll('[data-filter]')];
const cards=[...document.querySelectorAll('[data-state]')];
for(const b of buttons) b.addEventListener('click',()=>{
 for(const item of buttons) item.setAttribute('aria-pressed',String(item===b));
 for(const card of cards) card.hidden=b.dataset.filter!=='all'&&card.dataset.state!==b.dataset.filter;
 const count=cards.filter(x=>!x.hidden).length;
 document.getElementById('count').textContent=count+' lane'+(count===1?'':'s')+' shown';
});
</script></main></body></html>'''
html = html.replace("UPDATED_ISO", escape(data["updated_utc"]))
html = html.replace("UPDATED_TEXT", escape(data["updated_utc"].replace("T", " ")[:16]))
html = html.replace("CARDS_MARKER", "\n".join(cards))
Path(sys.argv[1]).write_text(html, encoding="utf-8")
