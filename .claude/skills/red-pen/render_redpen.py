#!/usr/bin/env python3
"""render_redpen.py — turn a Red Pen findings JSON into the reviewable HTML page.

Usage:  python3 render_redpen.py <findings.json> <out.html>

The JSON contract (every key optional except meta.title, groups, items):

{
  "meta": {
    "title":   "Draft 1 Red Pen",          # <title> and H1. Short noun phrase.
    "eyebrow": "Research paper · 2 March",
    "lede":    "one sentence on what was reviewed and by whom",
    "alarm":   {"title": "...", "body": "<p>html</p>"},   # optional red banner, top
    "howto":   "<b>How to use this.</b> ...",             # optional grey box
    "footer":  "provenance line(s), html"
  },
  "groups": [ {"id":"A","title":"...","sub":"..."} ],
  "items":  [ {
      "group":"A", "sev":"block|fix|polish", "who":"ai|you|both",
      "effort":"2 min|10 min|30 min|1 hr+",
      "plain":"one plain-English sentence, no jargon",
      "where":"file / section / property",
      "quote":"exact offending text, verbatim",
      "why":"the full explanation",
      "fix":"the exact change to make",
      "tag":"optional badge e.g. 'verified by me' / 'I could not verify this'"
  } ],
  "panels": [                                # optional trailing sections
      {"id":"G","title":"Where you stand","sub":"...",
       "table":{"head":["Criterion","Band","Blocking"],
                "rows":[["<b>X</b>","<span class='v no'>Attempting</span>","..."]]}},
      {"id":"H","title":"Checked and clean","sub":"...","note":"<ul><li>..</li></ul>","good":true},
      {"id":"I","title":"What I could not verify","note":"<ul><li>..</li></ul>"}
  ]
}

Items are numbered 1..N in the order they appear, grouped by `groups` order.
Numbering is generated, never hand-written — cross-references in prose go stale
the moment an item is inserted, so refer to items by number only in `panels`
AFTER a render, or regenerate. Owner: cantos. Accessible by: all.
"""
import json, sys, html

def build(spec):
    meta   = spec.get("meta", {})
    groups = spec.get("groups", [])
    panels = spec.get("panels", [])
    items  = []
    order  = {g["id"]: k for k, g in enumerate(groups)}
    n = 0
    for g in groups:
        for it in spec["items"]:
            if it.get("group") != g["id"]:
                continue
            n += 1
            d = dict(it); d["n"] = n
            items.append(d)
    # any item whose group is unknown still gets rendered, at the end
    for it in spec["items"]:
        if it.get("group") not in order:
            n += 1
            d = dict(it); d["n"] = n
            items.append(d)

    C = {
        "block":  sum(1 for i in items if i.get("sev") == "block"),
        "fix":    sum(1 for i in items if i.get("sev") == "fix"),
        "polish": sum(1 for i in items if i.get("sev") == "polish"),
        "ai":     sum(1 for i in items if i.get("who") == "ai"),
        "total":  len(items),
    }

    def E(s):
        return html.escape(s or "", quote=False)

    P = []
    P.append(HEAD.replace("__TITLE__", E(meta.get("title", "Red Pen"))))
    P.append('<div class="wrap"><header>')
    if meta.get("eyebrow"):
        P.append('<p class="eyebrow">%s</p>' % meta["eyebrow"])
    P.append("<h1>%s</h1>" % E(meta.get("title", "Red Pen")))
    if meta.get("lede"):
        P.append('<p class="lede">%s</p>' % meta["lede"])
    P.append("</header>")

    al = meta.get("alarm")
    if al:
        P.append('<div class="alarm"><h2>%s</h2>%s</div>' % (E(al.get("title", "")), al.get("body", "")))
    if meta.get("howto"):
        P.append('<div class="how">%s</div>' % meta["howto"])

    P.append('<div class="counts">')
    for cls, key, label in (("r", "block", "Blocking"), ("a", "fix", "Should fix"),
                            ("s", "polish", "Polish"), ("g", "ai", "I can do alone")):
        P.append('<div class="count %s"><span class="n">%d</span><span class="l">%s</span></div>' % (cls, C[key], label))
    P.append("</div>")

    P.append('<div class="bar">'
             '<button class="chip" data-f="all" aria-pressed="true">All %d</button>'
             '<button class="chip" data-f="block" aria-pressed="false">Blocking only</button>'
             '<button class="chip" data-f="ai" aria-pressed="false">AI can do</button>'
             '<button class="chip" data-f="you" aria-pressed="false">Needs you</button>'
             '<button class="chip" data-f="quick" aria-pressed="false">2-minute fixes</button>'
             '<button class="chip" data-f="dismissed" aria-pressed="false">Dismissed</button>'
             '<button class="chip act" id="selai">Tick all AI-doable</button>'
             '<button class="chip act" id="clr">Clear all</button>'
             "</div>" % C["total"])
    P.append('<div id="list"></div>')

    for pn in panels:
        P.append('<div class="gh"><span class="gid">%s</span><h2>%s</h2></div>' % (E(pn.get("id", "")), E(pn.get("title", ""))))
        if pn.get("sub"):
            P.append('<p class="gsub">%s</p>' % pn["sub"])
        if pn.get("table"):
            t = pn["table"]
            P.append('<div class="tw"><table><thead><tr>')
            for h in t.get("head", []):
                P.append("<th>%s</th>" % E(h))
            P.append("</tr></thead><tbody>")
            for row in t.get("rows", []):
                P.append("<tr>" + "".join("<td>%s</td>" % c for c in row) + "</tr>")
            P.append("</tbody></table></div>")
        if pn.get("note"):
            P.append('<div class="note%s">%s</div>' % (" g" if pn.get("good") else "", pn["note"]))

    if meta.get("footer"):
        P.append("<footer>%s</footer>" % meta["footer"])
    P.append("</div>")

    P.append('<div class="out"><div id="outwrap"><textarea id="out" readonly></textarea>'
             '<p class="hint">Copied to your clipboard. If it did not copy, select the box and copy manually, '
             "then paste it into the chat.</p></div></div>")
    P.append('<div class="dock">'
             '<span class="cnt"><b id="nai">0</b> for AI &middot; <b id="nmine">0</b> mine &middot; '
             '<b id="ndis">0</b> dismissed</span>'
             '<button class="btn" id="copy">Copy handoff</button>'
             '<button class="btn sec" id="expand">Expand all detail</button></div>')

    P.append(SCRIPT
             .replace("__DATA__", json.dumps(items, ensure_ascii=False).replace("</", "<\\/"))
             .replace("__GROUPS__", json.dumps(groups, ensure_ascii=False))
             .replace("__KEY__", json.dumps(spec.get("meta", {}).get("storageKey", "redpen-v1"))))
    return "\n".join(P)


HEAD = r'''<!doctype html>
<meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>__TITLE__</title>
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Newsreader:opsz,wght@6..72,400;6..72,600&family=IBM+Plex+Sans:wght@400;500;600&family=IBM+Plex+Mono:wght@400;500&display=swap">
<style>
:root{--paper:#F7F7F4;--card:#FFF;--ink:#16181A;--ink2:#4A4F55;--ink3:#7C838B;
--rule:#E0E0DA;--rule2:#CFCFC7;--red:#C2352F;--reds:#FBEDEC;--redl:#EBC9C6;
--amb:#8A6410;--ambs:#FBF4E4;--ambl:#E8D9B4;--sl:#5C6672;--sls:#F0F1F2;--sll:#DADDE0;
--good:#2F6B4F;--goods:#EDF4F0;--sel:#EAF1F7;--selb:#4A7FB0}
@media (prefers-color-scheme:dark){:root:not([data-theme="light"]){
--paper:#131416;--card:#1B1D20;--ink:#EDEDE8;--ink2:#B3B8BE;--ink3:#868D95;
--rule:#2C2F33;--rule2:#3B3F45;--red:#F08279;--reds:#2A1A19;--redl:#4C2B28;
--amb:#E0B45E;--ambs:#26200F;--ambl:#463A1D;--sl:#9AA4B0;--sls:#1F2226;--sll:#33383E;
--good:#7FC4A0;--goods:#16241D;--sel:#16222E;--selb:#5C90C0}}
:root[data-theme="dark"]{--paper:#131416;--card:#1B1D20;--ink:#EDEDE8;--ink2:#B3B8BE;--ink3:#868D95;
--rule:#2C2F33;--rule2:#3B3F45;--red:#F08279;--reds:#2A1A19;--redl:#4C2B28;
--amb:#E0B45E;--ambs:#26200F;--ambl:#463A1D;--sl:#9AA4B0;--sls:#1F2226;--sll:#33383E;
--good:#7FC4A0;--goods:#16241D;--sel:#16222E;--selb:#5C90C0}
*{box-sizing:border-box}
body{background:var(--paper);color:var(--ink);font-family:"IBM Plex Sans",-apple-system,BlinkMacSystemFont,"Segoe UI",sans-serif;font-size:16px;line-height:1.6;-webkit-font-smoothing:antialiased}
.wrap{max-width:860px;margin:0 auto;padding:40px 22px 150px}
h1,h2{font-family:Newsreader,Georgia,serif;font-weight:600;text-wrap:balance;margin:0}
h1{font-size:clamp(2rem,5vw,2.9rem);line-height:1.08;letter-spacing:-.015em}
h2{font-size:1.4rem;line-height:1.2}
p{margin:0 0 .85em}
a{color:var(--red)}
.mono{font-family:"IBM Plex Mono",monospace}
.eyebrow{font-family:"IBM Plex Mono",monospace;font-size:.7rem;letter-spacing:.14em;text-transform:uppercase;color:var(--ink3);margin:0 0 10px}
.lede{font-size:1.06rem;color:var(--ink2);max-width:64ch;margin:14px 0 0}
header{border-bottom:2px solid var(--ink);padding-bottom:24px;margin-bottom:28px}
.alarm{background:var(--reds);border:1px solid var(--redl);border-left:4px solid var(--red);padding:20px 22px;margin:0 0 28px;border-radius:3px}
.alarm h2{color:var(--red);margin-bottom:6px}
.alarm p:last-child{margin-bottom:0}
.how{background:var(--sls);border:1px solid var(--sll);border-radius:3px;padding:16px 18px;margin:0 0 28px;font-size:.93rem;color:var(--ink2)}
.how b{color:var(--ink)}
.counts{display:grid;grid-template-columns:repeat(auto-fit,minmax(130px,1fr));gap:10px;margin:0 0 26px}
.count{background:var(--card);border:1px solid var(--rule);border-radius:3px;padding:12px 14px}
.count .n{font-family:Newsreader,Georgia,serif;font-size:1.8rem;line-height:1;font-variant-numeric:tabular-nums;display:block}
.count .l{font-family:"IBM Plex Mono",monospace;font-size:.64rem;letter-spacing:.09em;text-transform:uppercase;color:var(--ink3);margin-top:6px;display:block}
.count.r{border-left:3px solid var(--red)}.count.r .n{color:var(--red)}
.count.a{border-left:3px solid var(--amb)}.count.a .n{color:var(--amb)}
.count.s{border-left:3px solid var(--sl)}.count.s .n{color:var(--sl)}
.count.g{border-left:3px solid var(--good)}.count.g .n{color:var(--good)}
.bar{display:flex;flex-wrap:wrap;gap:8px;align-items:center;margin:0 0 26px}
.chip{font-family:"IBM Plex Mono",monospace;font-size:.7rem;letter-spacing:.05em;padding:6px 12px;border:1px solid var(--rule2);background:var(--card);color:var(--ink2);border-radius:99px;cursor:pointer;transition:.12s}
.chip:hover{border-color:var(--ink3)}
.chip[aria-pressed="true"]{background:var(--ink);color:var(--paper);border-color:var(--ink)}
.chip.act{border-color:var(--selb);color:var(--selb)}
.chip:focus-visible{outline:2px solid var(--red);outline-offset:2px}
.gh{border-bottom:1px solid var(--rule2);padding-bottom:9px;margin:38px 0 8px;display:flex;align-items:baseline;gap:11px}
.gh .gid{font-family:"IBM Plex Mono",monospace;font-size:.74rem;color:var(--red);font-weight:500}
.gsub{color:var(--ink2);font-size:.93rem;margin:0 0 18px;max-width:68ch}
.item{background:var(--card);border:1px solid var(--rule);border-radius:3px;padding:14px 16px 14px 18px;margin:0 0 10px;position:relative}
.item::before{content:"";position:absolute;left:0;top:0;bottom:0;width:3px;border-radius:3px 0 0 3px}
.item.block::before{background:var(--red)}.item.fix::before{background:var(--amb)}.item.polish::before{background:var(--sl)}
.item.on{background:var(--sel);border-color:var(--selb)}
.item.dis{opacity:.42}
.item.dis::before{background:var(--rule2)}
.item.dis .plain{text-decoration:line-through;text-decoration-color:var(--ink3);text-decoration-thickness:1px}
.top{display:flex;gap:12px;align-items:flex-start}
.num{font-family:"IBM Plex Mono",monospace;font-size:.78rem;font-weight:500;color:var(--ink3);flex:0 0 auto;min-width:26px;padding-top:2px;font-variant-numeric:tabular-nums}
.item.on .num{color:var(--selb)}
.mid{flex:1;min-width:0}
.plain{font-size:1.02rem;font-weight:500;margin:0 0 7px;line-height:1.42}
.chips{display:flex;flex-wrap:wrap;gap:5px;align-items:center}
.t{font-family:"IBM Plex Mono",monospace;font-size:.6rem;letter-spacing:.08em;text-transform:uppercase;padding:2px 6px;border-radius:2px;font-weight:500}
.t.b{background:var(--reds);color:var(--red);border:1px solid var(--redl)}
.t.f{background:var(--ambs);color:var(--amb);border:1px solid var(--ambl)}
.t.p{background:var(--sls);color:var(--sl);border:1px solid var(--sll)}
.t.e{background:transparent;color:var(--ink3);border:1px solid var(--rule2)}
.t.w{background:var(--goods);color:var(--good);border:1px solid var(--good)}
.t.u{background:transparent;color:var(--ink3);border:1px dashed var(--rule2)}
.acts{flex:0 0 auto;display:flex;flex-direction:column;gap:5px;align-items:stretch}
.pill{display:flex;align-items:center;gap:6px;cursor:pointer;user-select:none;padding:5px 9px;
border:1px solid var(--rule2);border-radius:99px;background:var(--paper);transition:.12s;white-space:nowrap}
.pill:hover{border-color:var(--selb)}
.pill span{font-family:"IBM Plex Mono",monospace;font-size:.62rem;letter-spacing:.06em;text-transform:uppercase;color:var(--ink3)}
.pill input{appearance:none;-webkit-appearance:none;width:13px;height:13px;border:1.5px solid var(--rule2);border-radius:2px;background:var(--card);position:relative;cursor:pointer;margin:0;flex:0 0 auto}
.pill input:focus-visible{outline:2px solid var(--red);outline-offset:2px}
.item.on .pill.ai{background:var(--selb);border-color:var(--selb)}
.item.on .pill.ai span{color:#fff}
.item.on .pill.ai input{background:#fff;border-color:#fff}
.item.on .pill.ai input::after{content:"";position:absolute;left:4px;top:0;width:3px;height:7px;border:solid var(--selb);border-width:0 2px 2px 0;transform:rotate(42deg)}
.pill.dm:hover{border-color:var(--red)}
.item.dis .pill.dm{background:var(--ink3);border-color:var(--ink3)}
.item.dis .pill.dm span{color:var(--paper)}
.item.dis .pill.dm input{background:var(--paper);border-color:var(--paper)}
.item.dis .pill.dm input::after{content:"";position:absolute;left:4px;top:0;width:3px;height:7px;border:solid var(--ink3);border-width:0 2px 2px 0;transform:rotate(42deg)}
.more{margin-top:9px;margin-left:38px}
.more summary{font-family:"IBM Plex Mono",monospace;font-size:.66rem;letter-spacing:.09em;text-transform:uppercase;color:var(--ink3);cursor:pointer;list-style:none;padding:2px 0}
.more summary::-webkit-details-marker{display:none}
.more summary::before{content:"\25B8 ";color:var(--red)}
.more[open] summary::before{content:"\25BE ";color:var(--red)}
.more summary:hover{color:var(--ink2)}
.det{padding:10px 0 2px;font-size:.92rem}
.where{font-family:"IBM Plex Mono",monospace;font-size:.69rem;color:var(--ink3);margin:0 0 7px;word-break:break-word}
.q{font-family:"IBM Plex Mono",monospace;font-size:.77rem;line-height:1.5;background:var(--sls);border-left:2px solid var(--rule2);padding:7px 10px;margin:0 0 8px;overflow-x:auto;white-space:pre-wrap;word-break:break-word;color:var(--ink2)}
.why{margin:0 0 8px;color:var(--ink2)}
.fixp{margin:0;color:var(--ink)}
.fixp::before{content:"\2192  ";color:var(--red);font-weight:600}
.tw{overflow-x:auto;border:1px solid var(--rule);border-radius:3px;background:var(--card);margin-top:14px}
table{border-collapse:collapse;width:100%;font-size:.88rem;min-width:540px}
th,td{text-align:left;padding:10px 13px;border-bottom:1px solid var(--rule);vertical-align:top}
th{font-family:"IBM Plex Mono",monospace;font-size:.64rem;letter-spacing:.09em;text-transform:uppercase;color:var(--ink3);font-weight:500;background:var(--sls)}
tr:last-child td{border-bottom:none}
.v{font-family:"IBM Plex Mono",monospace;font-size:.71rem;font-weight:500;white-space:nowrap}
.v.no{color:var(--red)}.v.part{color:var(--amb)}.v.yes{color:var(--good)}
.note{background:var(--sls);border:1px solid var(--sll);border-radius:3px;padding:16px 18px;font-size:.92rem;color:var(--ink2);margin-top:14px}
.note.g{background:var(--goods);border-color:var(--good)}
.note strong{color:var(--ink)}
.note ul{margin:.5em 0 0;padding-left:1.1em}.note li{margin-bottom:.45em}
footer{border-top:1px solid var(--rule2);margin-top:48px;padding-top:18px;font-family:"IBM Plex Mono",monospace;font-size:.69rem;color:var(--ink3);line-height:1.7}
.dock{position:fixed;left:0;right:0;bottom:0;background:var(--card);border-top:1px solid var(--rule2);
padding:11px 22px;display:flex;gap:12px;align-items:center;justify-content:center;flex-wrap:wrap;z-index:50;box-shadow:0 -3px 14px rgba(0,0,0,.07)}
.dock .cnt{font-family:"IBM Plex Mono",monospace;font-size:.76rem;color:var(--ink2)}
.dock .cnt b{color:var(--selb);font-variant-numeric:tabular-nums}
.btn{font-family:"IBM Plex Sans",sans-serif;font-size:.83rem;font-weight:500;padding:8px 16px;border-radius:3px;border:1px solid var(--ink);background:var(--ink);color:var(--paper);cursor:pointer;transition:.12s}
.btn:hover{opacity:.87}
.btn.sec{background:transparent;color:var(--ink)}
.btn:focus-visible{outline:2px solid var(--red);outline-offset:2px}
.out{max-width:860px;margin:0 auto;padding:0 22px}
#outwrap{display:none;margin:22px 0 0}
#outwrap.show{display:block}
textarea{width:100%;height:240px;font-family:"IBM Plex Mono",monospace;font-size:.76rem;line-height:1.55;padding:12px;border:1px solid var(--rule2);border-radius:3px;background:var(--card);color:var(--ink);resize:vertical}
.hint{font-size:.82rem;color:var(--ink3);margin:7px 0 0}
@media (prefers-reduced-motion:reduce){*{transition:none!important}}
@media(max-width:600px){.top{flex-wrap:wrap}.acts{order:3;margin-left:38px;flex-direction:row}.more{margin-left:0}}
</style>
'''

SCRIPT = r'''<script>
var ITEMS=__DATA__, GROUPS=__GROUPS__, KEY=__KEY__;
var st={};
try{st=JSON.parse(localStorage.getItem(KEY)||'{}')}catch(e){st={}}
var SEV={block:['b','Blocking'],fix:['f','Should fix'],polish:['p','Polish']};
var WHO={ai:['w','AI can do'],you:['e','Needs you'],both:['e','Both']};
var filter='all';
function esc(s){var d=document.createElement('div');d.textContent=s==null?'':s;return d.innerHTML}
function save(){try{localStorage.setItem(KEY,JSON.stringify(st))}catch(e){}}
function pass(i){
  var s=st[i.n];
  if(filter==='dismissed')return s==='dis';
  if(s==='dis'&&filter!=='all')return false;
  if(filter==='all')return true;
  if(filter==='block')return i.sev==='block';
  if(filter==='ai')return i.who==='ai';
  if(filter==='you')return i.who==='you'||i.who==='both';
  if(filter==='quick')return i.effort==='2 min';
  return true;
}
function card(i){
  var s=st[i.n];
  var d=document.createElement('div');
  d.className='item '+(i.sev||'fix')+(s==='ai'?' on':'')+(s==='dis'?' dis':'');
  var sv=SEV[i.sev]||SEV.fix, wh=WHO[i.who]||WHO.both;
  var tags='<span class="t '+sv[0]+'">'+sv[1]+'</span>'+
           (i.effort?'<span class="t e">'+esc(i.effort)+'</span>':'')+
           '<span class="t '+wh[0]+'">'+wh[1]+'</span>'+
           (i.tag?'<span class="t u">'+esc(i.tag)+'</span>':'');
  d.innerHTML=
   '<div class="top"><div class="num">'+i.n+'</div><div class="mid">'+
   '<p class="plain">'+esc(i.plain)+'</p><div class="chips">'+tags+'</div></div>'+
   '<div class="acts">'+
     '<label class="pill ai"><input type="checkbox" class="cai" '+(s==='ai'?'checked':'')+
       ' aria-label="AI handle item '+i.n+'"><span>AI handle</span></label>'+
     '<label class="pill dm"><input type="checkbox" class="cdm" '+(s==='dis'?'checked':'')+
       ' aria-label="Dismiss item '+i.n+'"><span>Dismiss</span></label>'+
   '</div></div>'+
   '<details class="more"><summary>detail</summary><div class="det">'+
   (i.where?'<p class="where">'+esc(i.where)+'</p>':'')+
   (i.quote?'<p class="q">'+esc(i.quote)+'</p>':'')+
   (i.why?'<p class="why">'+esc(i.why)+'</p>':'')+
   (i.fix?'<p class="fixp">'+esc(i.fix)+'</p>':'')+
   '</div></details>';
  var ai=d.querySelector('.cai'), dm=d.querySelector('.cdm');
  ai.addEventListener('change',function(){
    if(ai.checked){st[i.n]='ai';dm.checked=false}else{delete st[i.n]}
    save();render();
  });
  dm.addEventListener('change',function(){
    if(dm.checked){st[i.n]='dis';ai.checked=false}else{delete st[i.n]}
    save();render();
  });
  return d;
}
function render(){
  var host=document.getElementById('list');host.innerHTML='';
  GROUPS.forEach(function(g){
    var mine=ITEMS.filter(function(i){return i.group===g.id&&pass(i)});
    if(!mine.length)return;
    var h=document.createElement('div');h.className='gh';
    h.innerHTML='<span class="gid">'+esc(g.id)+'</span><h2>'+esc(g.title)+'</h2>';
    host.appendChild(h);
    if(g.sub){var s=document.createElement('p');s.className='gsub';s.textContent=g.sub;host.appendChild(s)}
    mine.forEach(function(i){host.appendChild(card(i))});
  });
  var a=0,dd=0;
  ITEMS.forEach(function(i){if(st[i.n]==='ai')a++;else if(st[i.n]==='dis')dd++});
  document.getElementById('nai').textContent=a;
  document.getElementById('ndis').textContent=dd;
  document.getElementById('nmine').textContent=ITEMS.length-a-dd;
}
document.querySelectorAll('.chip[data-f]').forEach(function(b){
  b.addEventListener('click',function(){
    filter=b.dataset.f;
    document.querySelectorAll('.chip[data-f]').forEach(function(x){x.setAttribute('aria-pressed',x===b?'true':'false')});
    render();
  });
});
document.getElementById('selai').addEventListener('click',function(){
  ITEMS.forEach(function(i){if(i.who==='ai'&&st[i.n]!=='dis')st[i.n]='ai'});save();render();
});
document.getElementById('clr').addEventListener('click',function(){st={};save();render()});
document.getElementById('expand').addEventListener('click',function(){
  var all=document.querySelectorAll('details.more');
  var closed=Array.prototype.some.call(all,function(x){return !x.open});
  all.forEach(function(x){x.open=closed});
  this.textContent=closed?'Collapse all detail':'Expand all detail';
});
document.getElementById('copy').addEventListener('click',function(){
  var ai=[],mine=[],dis=[];
  ITEMS.forEach(function(i){(st[i.n]==='ai'?ai:st[i.n]==='dis'?dis:mine).push(i)});
  function blk(name,arr){
    var L=[name+' ('+arr.length+'): '+(arr.length?arr.map(function(i){return i.n}).join(', '):'none')];
    arr.forEach(function(i){L.push('  '+i.n+' - '+i.plain)});
    return L.join('\n');
  }
  var txt=['Red Pen handoff','',blk('AI HANDLE',ai),'',blk("I'LL DO",mine),'',blk('DISMISSED - do not touch',dis)].join('\n');
  var w=document.getElementById('outwrap'), t=document.getElementById('out');
  t.value=txt;w.classList.add('show');t.focus();t.select();
  try{if(navigator.clipboard&&navigator.clipboard.writeText)navigator.clipboard.writeText(txt)}catch(e){}
  w.scrollIntoView({behavior:'smooth',block:'center'});
});
render();
</script>'''

if __name__ == "__main__":
    if len(sys.argv) != 3:
        print(__doc__); sys.exit(2)
    spec = json.load(open(sys.argv[1]))
    out = build(spec)
    open(sys.argv[2], "w").write(out)
    print("wrote %s (%d bytes, %d items)" % (sys.argv[2], len(out), len(spec["items"])))
