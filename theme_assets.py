"""Shared editorial theme for the case study — a refined, readable document look.
Light (warm paper) by default, elegant dark mode, one persistent toggle.
Imported by build.py, render_md.py, build_index.py — every page self-contained."""

CSS = r"""
:root{
  --bg:#faf8f4; --surface:#ffffff; --raised:#fffefb; --ink:#22201c; --ink-soft:#413d37;
  --muted:#6f6a62; --faint:#928c82; --line:#e7e1d6; --line-soft:#efeae1;
  --accent:#3a4bd6; --accent-ink:#2f3db3; --accent-wash:#eef0fe;
  --del-fg:#a01c14; --del-wash:#fbeeec; --ins-fg:#0f7a3d; --ins-wash:#eaf6ee;
  --cmt-fg:#8a5a10; --cmt-wash:#fdf3e4; --cmt-line:#f0d9b6;
  --code-bg:#f2efe8; --changed-wash:#fcf8ee; --changed-bar:#d9a441;
  --shadow:0 1px 2px rgba(34,32,28,.05),0 8px 24px -12px rgba(34,32,28,.14);
  --serif:Charter,"Bitstream Charter","Sitka Text",Cambria,"Iowan Old Style","Palatino Linotype",Palatino,Georgia,"Times New Roman",serif;
  --sans:"Inter var",Inter,system-ui,-apple-system,BlinkMacSystemFont,"Segoe UI",Roboto,Helvetica,sans-serif;
  --mono:"SF Mono",ui-monospace,SFMono-Regular,Menlo,Consolas,monospace;
}
html.dark{
  --bg:#15161a; --surface:#1c1e24; --raised:#22242b; --ink:#e9e5dd; --ink-soft:#cfc9bf;
  --muted:#9a948a; --faint:#7c766c; --line:#2c2e36; --line-soft:#25272e;
  --accent:#9aa8ff; --accent-ink:#b8c2ff; --accent-wash:#1c2033;
  --del-fg:#ff9a90; --del-wash:#2e1a18; --ins-fg:#6fd39a; --ins-wash:#152a1f;
  --cmt-fg:#e6bd6a; --cmt-wash:#2a2417; --cmt-line:#4a3f22;
  --code-bg:#22242b; --changed-wash:#211d13; --changed-bar:#7a6220;
  --shadow:0 1px 2px rgba(0,0,0,.3),0 10px 30px -14px rgba(0,0,0,.6);
}
*{box-sizing:border-box}
html{color-scheme:light;scroll-behavior:smooth}html.dark{color-scheme:dark}
body{margin:0;background:var(--bg);color:var(--ink);font-family:var(--serif);
  font-size:18px;line-height:1.72;-webkit-font-smoothing:antialiased;text-rendering:optimizeLegibility;
  transition:background .25s ease,color .25s ease}
::selection{background:var(--accent-wash);color:var(--accent-ink)}
:root{--measure:820px}
html[data-width="narrow"]{--measure:640px}
html[data-width="cozy"]{--measure:820px}
html[data-width="wide"]{--measure:1120px}
html[data-width="full"]{--measure:none}
.wrap{max-width:var(--measure,820px);margin:0 auto;padding:76px clamp(24px,5vw,64px) 120px}
/* headings in sans for a crisp editorial contrast */
h1,h2,h3,h4{font-family:var(--sans);color:var(--ink);letter-spacing:-.018em;line-height:1.2}
h1{font-size:2.35rem;font-weight:750;margin:.2em 0 .35em}
h1::after{content:"";display:block;width:54px;height:3px;margin-top:.5rem;border-radius:3px;background:var(--accent)}
h2{font-size:1.42rem;font-weight:680;margin:2.4em 0 .8em;padding-bottom:.42em;border-bottom:1px solid var(--line)}
h3{font-size:1.12rem;font-weight:660;margin:1.8em 0 .5em}
p{margin:0 0 1.05em}
strong,b{font-weight:680;color:var(--ink)}
a{color:var(--accent);text-decoration:none;text-underline-offset:2px}
a:hover{text-decoration:underline}
.muted,.sub{color:var(--muted);font-family:var(--sans)}
.sub{font-size:1.02rem;margin:0 0 1.6em;line-height:1.6}
.back{display:inline-block;font-family:var(--sans);font-size:.82rem;color:var(--faint);margin-bottom:1.4em;letter-spacing:.01em}
.back:hover{color:var(--accent);text-decoration:none}
ul,ol{padding-left:1.3em;margin:0 0 1.05em}li{margin:.35em 0}
code{background:var(--code-bg);padding:.12em .4em;border-radius:5px;font-family:var(--mono);font-size:.86em}
pre{background:var(--code-bg);border:1px solid var(--line);border-radius:12px;padding:16px 18px;overflow:auto;line-height:1.5;font-size:.9rem}
pre code{background:none;padding:0}
blockquote{border-left:3px solid var(--accent);background:var(--accent-wash);margin:1.4em 0;
  padding:.9em 1.2em;border-radius:0 12px 12px 0;font-style:italic;color:var(--ink-soft)}
blockquote p:last-child{margin:0}
hr{border:0;height:1px;background:var(--line);margin:2.2em 0}
/* editorial tables — light, horizontal-rule driven */
table{width:100%;border-collapse:collapse;margin:1.4em 0;font-family:var(--sans);font-size:.9rem;line-height:1.55}
thead th{text-align:left;font-weight:640;color:var(--muted);font-size:.72rem;text-transform:uppercase;
  letter-spacing:.06em;padding:.7em .8em;border-bottom:2px solid var(--line)}
td{padding:.8em .8em;border-bottom:1px solid var(--line-soft);vertical-align:top;color:var(--ink-soft)}
tbody tr:hover td{background:var(--accent-wash)}
tbody tr:last-child td{border-bottom:0}
/* redline highlighting — Word conventions: underline for inserts, strike for deletes */
del{color:var(--del-fg);text-decoration:line-through;text-decoration-thickness:1.5px;
  background:var(--del-wash);border-radius:3px;padding:0 2px}
ins{color:var(--ins-fg);text-decoration:underline;text-decoration-thickness:1.5px;text-underline-offset:2px;
  background:var(--ins-wash);border-radius:3px;padding:0 2px}
.cmt{font-family:var(--sans);display:inline-block;background:var(--cmt-wash);color:var(--cmt-fg);
  border:1px solid var(--cmt-line);border-radius:20px;padding:.05em .55em;font-size:.66rem;font-weight:600;
  vertical-align:.08em;letter-spacing:.02em}
/* document paragraph view */
.doc-legend{font-family:var(--sans);color:var(--muted);font-size:.9rem;margin:0 0 1.6em;line-height:1.7}
.para{display:flex;gap:16px;padding:.5em 0;border-bottom:1px solid var(--line-soft);font-size:.96rem;line-height:1.66}
.para.ch{background:var(--changed-wash);border-left:3px solid var(--changed-bar);border-radius:8px;
  padding:.7em .9em;margin:.4em 0}
.pid{flex:none;width:50px;font-family:var(--mono);font-size:.66rem;color:var(--faint);padding-top:.35em;user-select:none}
.ptxt{flex:1;min-width:0}
.capp{padding:.6em 0;border-bottom:1px solid var(--line-soft);font-size:.94rem;color:var(--ink-soft)}
.capp .cmt{margin-right:.55em}
/* landing cards */
.cards{margin:1.1em 0}
.cards a{display:block;background:var(--surface);border:1px solid var(--line);border-radius:14px;
  padding:1em 1.15em;margin:.7em 0;box-shadow:var(--shadow);transition:transform .12s ease,border-color .12s ease,box-shadow .12s ease}
.cards a:hover{transform:translateY(-2px);border-color:var(--accent);text-decoration:none;
  box-shadow:0 2px 4px rgba(34,32,28,.06),0 16px 32px -14px rgba(58,75,214,.3)}
.cards a b{font-family:var(--sans);display:block;color:var(--ink);font-size:1rem;font-weight:640;letter-spacing:-.01em}
.cards a .d{font-family:var(--sans);color:var(--muted);font-size:.86rem;margin-top:.15em}
.links a{font-family:var(--sans);margin-right:1em;font-size:.9rem;white-space:nowrap}
.pill{font-family:var(--sans);display:inline-block;font-size:.72rem;font-weight:640;padding:.12em .7em;
  border-radius:20px;letter-spacing:.01em}
.pill.vendor{background:var(--ins-wash);color:var(--ins-fg)}
.pill.customer{background:var(--accent-wash);color:var(--accent-ink)}
.note{background:var(--raised);border:1px solid var(--line);border-left:3px solid var(--accent);
  border-radius:0 12px 12px 0;padding:1em 1.2em;font-family:var(--sans);font-size:.92rem;line-height:1.6;
  color:var(--ink-soft);margin:1.5em 0;box-shadow:var(--shadow)}
.note b{color:var(--ink)}
/* fixed control cluster (width + theme) */
.controls{position:fixed;top:16px;right:18px;z-index:1000;display:flex;gap:8px}
.ctrl{display:inline-flex;align-items:center;gap:.4em;background:var(--surface);color:var(--ink-soft);
  border:1px solid var(--line);border-radius:22px;padding:.5em .85em;font-family:var(--sans);font-size:.78rem;
  font-weight:550;cursor:pointer;box-shadow:var(--shadow);transition:transform .12s ease,border-color .12s ease}
.ctrl:hover{transform:translateY(-1px);border-color:var(--accent)}
.ctrl .k{color:var(--faint);font-size:.9em}
.foot{margin-top:4em;padding-top:1.4em;border-top:1px solid var(--line);font-family:var(--sans);
  font-size:.8rem;color:var(--faint)}
@media(max-width:640px){.wrap{padding:64px 20px 90px}h1{font-size:1.95rem}body{font-size:17px}}
"""

JS_HEAD = r"""
(function(){try{var d=document.documentElement;
if(localStorage.getItem('cc-theme')==='dark')d.classList.add('dark');
var w=localStorage.getItem('cc-width');if(w)d.setAttribute('data-width',w);}catch(e){}})();
"""
JS_BODY = r"""
(function(){var root=document.documentElement,box=document.createElement('div');box.className='controls';
var WIDTHS=['narrow','cozy','wide','full'],WLAB={narrow:'Narrow',cozy:'Cozy',wide:'Wide',full:'Full'};
function curW(){return root.getAttribute('data-width')||'cozy';}
var w=document.createElement('button');w.className='ctrl';
function uW(){w.innerHTML='<span class="k">↔</span> '+WLAB[curW()];}
w.onclick=function(){var n=WIDTHS[(WIDTHS.indexOf(curW())+1)%WIDTHS.length];
root.setAttribute('data-width',n);try{localStorage.setItem('cc-width',n);}catch(e){}uW();};
var b=document.createElement('button');b.className='ctrl';
function uT(){var d=root.classList.contains('dark');b.innerHTML='<span class="k">'+(d?'☀':'☾')+'</span> '+(d?'Light':'Dark');}
b.onclick=function(){var d=root.classList.toggle('dark');
try{localStorage.setItem('cc-theme',d?'dark':'light');}catch(e){}uT();};
box.appendChild(w);box.appendChild(b);document.body.appendChild(box);uW();uT();})();
"""

FOOT = ('<div class="foot">Crosby RedlineBench · case study · '
        'synthetic data — safe to share · <a href="{root}index.html">index</a></div>')

def page(title, body, depth=0, back=True):
    root = "../" * depth
    back_html = (f'<a class="back" href="{root}index.html">← case study index</a>' if back else "")
    foot = FOOT.format(root=root)
    return (f"<!doctype html><html lang=en><head><meta charset=utf-8>"
            f'<meta name=viewport content="width=device-width,initial-scale=1">'
            f"<title>{title}</title><style>{CSS}</style><script>{JS_HEAD}</script></head>"
            f'<body><main class="wrap">{back_html}{body}{foot}</main>'
            f"<script>{JS_BODY}</script></body></html>")
