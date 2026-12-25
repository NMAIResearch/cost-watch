#!/usr/bin/env python3
"""
build.py - regenerate index.html for the AI Cost Watch interactive tool.

Reads costwatch.json and writes a single self-contained,
dependency-free index.html with the data embedded verbatim. Standard library only.
The head, the foot and the newest issue also stand in the page as plain HTML, so that it can be
read without scripts, by a person or by an AI assistant. render_issue() below and renderEdition()
in the page's script write the same HTML: change both or neither.

Usage (run in your terminal):
  python3 build.py

To add the next issue: append it to "issues" in costwatch.json, add its readings to
the indicators, update "signal_note" and "signal_limit" under "series", and check the
conflict text in this file and the README. Then run this script.
"""
import html, json, pathlib

HERE = pathlib.Path(__file__).resolve().parent
DATA = json.loads((HERE / "costwatch.json").read_text(encoding="utf-8"))

TEMPLATE = r"""<!DOCTYPE html>
<html lang="en" data-theme="light">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>AI Cost Watch (interactive)</title>
<meta name="description" content="__DESCRIPTION__">
<link rel="canonical" href="https://nmairesearch.com/cost-watch/">
<link rel="alternate" type="application/json" href="costwatch.json" title="The data of all issues">
<script type="application/ld+json">__LD__</script>
<style>
  html[data-theme="light"] {
    --fill: #1a365d;
    --fill-fg: #f8fafc;
    --bg: #fff;
    --bg-card: #fff;
    --navy: #1a365d;
    --slate: #4a5568;
    --body: #2d3748;
    --alt: #f7fafc;
    --line: #e2e8f0;
    --good: #15803d;
    --goodbg: #f0fdf4;
    --bad: #b91c1c;
    --badbg: #fef2f2;
    --accent: #2b6cb0;
    --amber: #b45309;
    --amberbg: #fffbeb;
  }
  html[data-theme="dark"] {
    --fill: #1e293b;
    --fill-fg: #f1f5f9;
    --bg: #0f141d;
    --bg-card: #161d2b;
    --navy: #e2e8f0;
    --slate: #a0aec0;
    --body: #e8edf4;
    --alt: #161d2b;
    --line: #2a3444;
    --good: #34d399;
    --goodbg: rgba(52,211,153,0.15);
    --bad: #f87171;
    --badbg: rgba(248,113,113,0.15);
    --accent: #63b3ed;
    --amber: #f59e0b;
    --amberbg: rgba(245,158,11,0.15);
  }
  *{box-sizing:border-box}
  body{font-family:Arial,Helvetica,sans-serif;color:var(--body);margin:0;
    background:var(--bg);line-height:1.5;-webkit-font-smoothing:antialiased}
  .wrap{max-width:1000px;margin:0 auto;padding:28px 22px 64px}
  h1{color:var(--navy);font-size:26px;margin:0 0 4px}
  .sub{color:var(--slate);font-size:14px;margin:0 0 8px;max-width:760px}
  .stamp{color:var(--slate);font-size:12.5px;margin:6px 0 0}
  .stamp a{color:var(--accent);text-decoration:none}
  .stamp a:hover{text-decoration:underline}

  .signal{margin:20px 0 6px;padding:14px 18px;border-radius:8px;
    border:1px solid var(--line);background:var(--alt);display:flex;
    flex-wrap:wrap;gap:6px 18px;align-items:baseline}
  .signal .lab{font-size:11.5px;text-transform:uppercase;letter-spacing:.05em;
    color:var(--slate);font-weight:bold}
  .signal .val{font-size:16px;font-weight:bold;color:var(--good)}
  .signal .val .dot{display:inline-block;width:9px;height:9px;border-radius:50%;
    background:var(--good);margin-right:7px;vertical-align:middle}
  .signal .note{font-size:13px;color:var(--body);flex:1 1 100%;margin-top:4px}

  .controls{display:flex;flex-wrap:wrap;gap:16px;align-items:flex-end;
    margin:18px 0 8px;padding:14px 16px;background:var(--alt);
    border:1px solid var(--line);border-radius:8px}
  .ctl{max-width:100%}
  .ctl label{display:block;font-size:11.5px;text-transform:uppercase;letter-spacing:.04em;
    color:var(--slate);font-weight:bold;margin-bottom:6px}
  .seg{display:inline-flex;border:1px solid var(--navy);border-radius:6px;overflow:hidden;flex-wrap:wrap}
  /* ⛔ Every surface colour here MUST be a theme token. A literal light value stays light in
     dark mode while its text follows --navy, which is #1a365d in light and #ffffff in dark,
     so a hardcoded white background renders white-on-white and the control disappears. */
  .seg button{appearance:none;border:0;background:var(--bg-card);color:var(--navy);
    padding:8px 14px;font-size:13.5px;cursor:pointer;font-family:inherit}
  .seg button+button{border-left:1px solid var(--navy)}
  .seg button.on{background:var(--fill);color:var(--fill-fg);font-weight:bold}
  select{max-width:100%;padding:8px 10px;font-size:14px;font-family:inherit;
    border:1px solid var(--line);border-radius:6px;background:var(--bg-card);color:var(--body);min-width:260px}

  .card{margin-top:16px;border:1px solid var(--line);border-radius:8px;overflow:hidden}
  .card .head{padding:14px 18px;background:var(--alt);border-bottom:1px solid var(--line)}
  .card .head h2{margin:0;color:var(--navy);font-size:18px}
  .card .head .meta{color:var(--slate);font-size:12.5px;margin-top:3px}
  .card .head .meta a{color:var(--accent);text-decoration:none}
  .card .head .meta a:hover{text-decoration:underline}
  .badge{display:inline-block;padding:2px 9px;border-radius:11px;font-size:11.5px;
    font-weight:bold;margin-left:8px;vertical-align:middle}
  .badge.exp{color:var(--good);background:var(--goodbg)}
  .badge.trig{color:var(--bad);background:var(--badbg)}
  .card .body{padding:16px 18px}
  .thread{font-size:14.5px;color:var(--body);border-left:4px solid var(--navy);
    padding:2px 0 2px 14px;margin:0 0 14px}
  .subh{font-size:11.5px;text-transform:uppercase;letter-spacing:.05em;color:var(--slate);
    font-weight:bold;margin:16px 0 8px}
  ul.dev{margin:0;padding-left:20px}
  ul.dev li{margin:0 0 9px;font-size:13.5px}
  ul.watch{margin:0;padding-left:20px}
  ul.watch li{margin:0 0 6px;font-size:13px;color:var(--slate)}
  h3.grp{margin:18px 0 8px;font-size:14.5px;color:var(--navy)}
  .tnote{margin:8px 0 0;font-size:13.5px}
  .net{margin:14px 0 0;padding:12px 14px;background:var(--alt);border-radius:6px;font-size:13.5px}
  .net b{color:var(--navy)}

  table{width:100%;border-collapse:collapse;font-size:13.5px;margin-top:6px}
  thead th{background:var(--fill);color:var(--fill-fg);text-align:left;padding:9px 10px;font-size:12.5px}
  tbody td{padding:9px 10px;border-bottom:1px solid var(--line);vertical-align:top}
  tbody tr:nth-child(even){background:var(--alt)}
  td.val{font-weight:bold;color:var(--navy);white-space:nowrap;font-variant-numeric:tabular-nums}
  td.iss{color:var(--slate);white-space:nowrap}
  table.price th.num,table.price td.num{text-align:right;font-variant-numeric:tabular-nums}
  @media(max-width:600px){
    table.stack thead{position:absolute;width:1px;height:1px;overflow:hidden;clip-path:inset(50%)}
    table.stack,table.stack tbody,table.stack tr{display:block;width:100%}
    table.stack tr{padding:8px 10px;margin:0 0 10px;border-left:3px solid var(--navy);background:var(--alt)}
    table.stack tbody td{display:flex;justify-content:space-between;gap:14px;padding:3px 0;border:0;text-align:right}
    table.stack td::before{content:attr(data-label);color:var(--slate);text-align:left;flex:none;max-width:45%}
    table.stack td:first-child{font-weight:bold;color:var(--navy)}
  }
  @media(max-width:600px){td.val,td.iss{white-space:normal}tbody td,thead th{padding:8px 6px}}
  .foot{margin-top:26px;font-size:12px;color:var(--slate);line-height:1.55}
  .foot b{color:var(--body)}
  .hide{display:none}
  .themebtn{position:fixed;top:14px;right:14px;z-index:99;font:600 11px/1 Arial,Helvetica,sans-serif;
    letter-spacing:.05em;padding:7px 11px;border-radius:5px;cursor:pointer;
    border:1px solid var(--line);background:var(--bg-card,var(--alt));color:var(--slate)}
  .themebtn:hover{border-color:var(--accent);color:var(--accent)}
</style>
<script>(function(){try{var t=localStorage.getItem('nmai-theme');if(t){document.documentElement.setAttribute('data-theme',t);}}catch(e){}})();</script>
</head>
<body>
<div class="wrap">
  <p style="margin:0 0 10px;font-size:13px"><a href="https://nmairesearch.github.io/" style="color:var(--accent);text-decoration:none">&larr; NMAI Research · research portfolio</a></p>
  <h1>AI Cost Watch</h1>
  <p class="sub" id="sub">__SUBTITLE__</p>
  <p class="stamp" id="stamp">Series concept DOI (always resolves to the latest issue): <a href="__CONCEPT_URL__" target="_blank" rel="noopener">__CONCEPT__</a> &middot; __AUTHOR__ &middot; ORCID <a href="https://orcid.org/__ORCID__" target="_blank" rel="noopener">__ORCID__</a> &middot; CC BY 4.0<br><span style="font-style:italic">AI disclosure: this text was drafted with AI assistance. The author directed the work and approved this version for release. The model, and the conflict it creates, are named in the Conflict of interest section of the linked issue.</span></p>

  <div class="signal">
    <span class="lab">Signal</span>
    <span class="val" id="sigval"__SIGNAL_STYLE__><span class="dot"__DOT_STYLE__></span><span id="sigtxt">__SIGNAL__</span></span>
    <span class="note" id="signote">__SIGNAL_NOTE__</span>
  </div>

  <div class="controls">
    <div class="ctl">
      <label>View</label>
      <div class="seg" id="viewseg" role="group" aria-label="View">
        <button data-v="edition" class="on" aria-pressed="true">By issue</button>
        <button data-v="indicator" aria-pressed="false">By indicator across issues</button>
      </div>
    </div>
    <div class="ctl" id="editionctl">
      <label>Issue</label>
      <div class="seg" id="editionseg" role="group" aria-label="Issue"></div>
    </div>
    <div class="ctl hide" id="indicatorctl">
      <label for="indsel">Indicator</label>
      <select id="indsel"></select>
    </div>
  </div>

  <div id="editionview">__NEWEST_ISSUE__</div>
  <div id="indicatorview" class="hide"></div>

  <div class="foot" id="foot"><b>Method.</b> Each issue has a date, and its paper stays as published. Notes added later inside an issue carry their own date; every figure is sourced in the linked paper and marked by the kind of source (vendor claims labelled by the seller's business model, not treated as findings). This page is made by <code>build.py</code> from <a href="costwatch.json" style="color:var(--accent)"><code>costwatch.json</code></a>, which holds the data of all issues; the citable record is the Zenodo DOI per issue, and the series concept DOI above always resolves to the latest. <br><b>Conflict of interest.</b> The series is produced with assistance from an Anthropic model, and Anthropic is among the companies it tracks (Claude pricing, run-rate revenue, the S-1, the Fable/Mythos suspension, custom-chip talks). For Issue 7, models from OpenAI and Google also helped. That issue compares the subscriptions and prices of all three companies with those of others, and a Claude model measured a Claude plan and two ChatGPT plans for it. Any reading that touches Anthropic is non-neutral; primary and vendor-independent sources are preferred. This is independent analysis, not investment advice.</div>
</div>

<script>
const DATA = __DATA__;
const $ = s => document.querySelector(s);
const esc = s => String(s).replace(/[&<>]/g, c => ({'&':'&amp;','<':'&lt;','>':'&gt;'}[c]));
const doiUrl = d => 'https://doi.org/' + String(d).replace(/^10\.5281\/zenodo\./i,'10.5281/zenodo.');

// the chosen button of a group, by colour and for screen readers
const press = (seg, b) => seg.querySelectorAll('button').forEach(x => {
  x.classList.toggle('on', x === b); x.setAttribute('aria-pressed', x === b); });

// edition buttons
const eseg = $('#editionseg');
DATA.issues.forEach((it, ix) => {
  const b = document.createElement('button');
  b.textContent = 'Issue ' + it.n;
  b.dataset.ix = ix;
  b.onclick = () => { press(eseg, b); renderEdition(ix); };
  eseg.appendChild(b);
  if (ix === DATA.issues.length - 1) press(eseg, b);
});

function renderEdition(ix){
  const it = DATA.issues[ix];
  const badge = it.trigger ? '<span class="badge trig">'+esc(it.status)+' &middot; trigger fired</span>'
                           : '<span class="badge exp">'+esc(it.status)+' &middot; no trigger</span>';
  let h = '<div class="card"><div class="head">';
  h += '<h2>Issue ' + it.n + ': ' + esc(it.week) + badge + '</h2>';
  h += '<div class="meta">Published ' + esc(it.pub) + ' &middot; The figures and their sources are in the paper: <a href="' + doiUrl(it.doi)
     + '" target="_blank" rel="noopener">' + esc(it.doi) + '</a></div>';
  h += '</div><div class="body">';
  h += '<p class="thread">' + esc(it.thread) + '</p>';
  (it.tables || []).forEach(t => {
    const side = i => t.right.includes(i) ? ' class="num"' : '';
    h += '<div class="subh">' + esc(t.title) + '</div>' + (t.lead ? '<p class="tnote">' + esc(t.lead) + '</p>' : '') + '<table class="price' + (t.columns.length > 4 ? ' stack' : '') + '"><thead><tr>'
       + t.columns.map((c, i) => '<th' + side(i) + '>' + esc(c) + '</th>').join('') + '</tr></thead><tbody>';
    t.rows.forEach(r => h += '<tr>' + r.map((c, i) => '<td' + side(i) + ' data-label="' + esc(t.columns[i]) + '"><span>' + esc(c) + '</span></td>').join('') + '</tr>');
    h += '</tbody></table>';
    (t.notes || []).forEach(n => h += '<p class="tnote">' + esc(n) + '</p>');
  });
  h += '<div class="subh">What moved</div>';
  let from = 0;
  (it.sections || [{points: it.developments.length}]).forEach(s => {
    if (s.title) h += '<h3 class="grp">' + esc(s.title) + '</h3>';
    h += '<ul class="dev">' + it.developments.slice(from, from += s.points).map(d => '<li>' + esc(d) + '</li>').join('') + '</ul>';
  });
  h += '<div class="net"><b>Net read.</b> ' + esc(it.net_read) + '</div>';
  h += '<div class="subh">Indicators watched next</div><ul class="watch">';
  it.watching.forEach(w => h += '<li>' + esc(w) + '</li>');
  h += '</ul></div></div>';
  $('#editionview').innerHTML = h;
}

// indicator select
const isel = $('#indsel');
DATA.indicators.forEach((ind, ix) => {
  const o = document.createElement('option'); o.value = ix; o.textContent = ind.name + ' (last: Issue ' + Math.max(...ind.readings.map(r => r.issue)) + ')'; isel.appendChild(o);
});
isel.onchange = () => renderIndicator(+isel.value);

function issueMeta(n){ return DATA.issues.find(i => i.n === n) || {}; }
function renderIndicator(ix){
  const ind = DATA.indicators[ix];
  let h = '<div class="card"><div class="head"><h2>' + esc(ind.name) + '</h2>';
  h += '<div class="meta">' + esc(ind.unit) + '</div></div><div class="body">';
  h += '<p class="thread">' + esc(ind.note) + '</p>';
  h += '<table><thead><tr><th>Issue</th><th>Reading</th><th>Detail</th></tr></thead><tbody>';
  ind.readings.forEach(r => {
    const m = issueMeta(r.issue);
    h += '<tr><td class="iss">Issue ' + r.issue + '<br><span style="font-size:11px">' + esc(m.week||'') + '</span></td>'
       + '<td class="val">' + esc(r.value) + '</td>'
       + '<td>' + esc(r.note||'') + '</td></tr>';
  });
  h += '</tbody></table>';
  const seen = ind.readings.map(r=>r.issue);
  const missing = DATA.issues.map(i=>i.n).filter(n=>!seen.includes(n));
  if (missing.length) h += '<p style="font-size:12px;color:var(--slate);margin-top:10px">Not separately logged in issue'
    + (missing.length>1?'s ':' ') + missing.join(', ') + '.</p>';
  h += '</div></div>';
  $('#indicatorview').innerHTML = h;
}

// view toggle
$('#viewseg').querySelectorAll('button').forEach(b => {
  b.onclick = () => {
    press($('#viewseg'), b);
    const ed = b.dataset.v === 'edition';
    $('#editionview').classList.toggle('hide', !ed);
    $('#indicatorview').classList.toggle('hide', ed);
    $('#editionctl').classList.toggle('hide', !ed);
    $('#indicatorctl').classList.toggle('hide', ed);
  };
});

// initial paint
renderEdition(DATA.issues.length - 1);
renderIndicator(0);
</script>
<script>(function(){
  var b=document.createElement('button');b.className='themebtn';
  function lbl(){b.textContent=(document.documentElement.getAttribute('data-theme')==='dark')?'\u25D1 LIGHT':'\u25D1 DARK';}
  b.onclick=function(){var d=document.documentElement.getAttribute('data-theme')==='dark';
    var n=d?'light':'dark';document.documentElement.setAttribute('data-theme',n);
    try{localStorage.setItem('nmai-theme',n);}catch(e){}lbl();};
  lbl();document.body.appendChild(b);
})();</script>
</body>
</html>
"""

esc = lambda s: html.escape(str(s), quote=False)
doi_url = lambda d: "https://doi.org/" + d


def render_issue(it):
    """One issue as HTML: the same as renderEdition() in the page's script."""
    badge = (f'<span class="badge trig">{esc(it["status"])} &middot; trigger fired</span>' if it["trigger"]
             else f'<span class="badge exp">{esc(it["status"])} &middot; no trigger</span>')
    h = ['<div class="card"><div class="head">', f'<h2>Issue {it["n"]}: {esc(it["week"])}{badge}</h2>',
         f'<div class="meta">Published {esc(it["pub"])} &middot; The figures and their sources are in the paper: '
         f'<a href="{doi_url(it["doi"])}" target="_blank" rel="noopener">{esc(it["doi"])}</a></div>',
         '</div><div class="body">', f'<p class="thread">{esc(it["thread"])}</p>']
    for t in it.get("tables", []):
        side = lambda i: ' class="num"' if i in t["right"] else ""
        h.append(f'<div class="subh">{esc(t["title"])}</div>'
                 + (f'<p class="tnote">{esc(t["lead"])}</p>' if t.get("lead") else "")
                 + f'<table class="price{" stack" if len(t["columns"]) > 4 else ""}"><thead><tr>'
                 + "".join(f"<th{side(i)}>{esc(c)}</th>" for i, c in enumerate(t["columns"])) + "</tr></thead><tbody>")
        for r in t["rows"]:
            h.append("<tr>" + "".join(f'<td{side(i)} data-label="{esc(t["columns"][i])}"><span>{esc(c)}</span></td>'
                                      for i, c in enumerate(r)) + "</tr>")
        h.append("</tbody></table>" + "".join(f'<p class="tnote">{esc(n)}</p>' for n in t.get("notes", [])))
    h.append('<div class="subh">What moved</div>')
    start = 0
    for s in it.get("sections") or [{"points": len(it["developments"])}]:
        if s.get("title"):
            h.append(f'<h3 class="grp">{esc(s["title"])}</h3>')
        h.append('<ul class="dev">' + "".join(f"<li>{esc(d)}</li>" for d in it["developments"][start:start + s["points"]]) + "</ul>")
        start += s["points"]
    h.append(f'<div class="net"><b>Net read.</b> {esc(it["net_read"])}</div>'
             '<div class="subh">Indicators watched next</div><ul class="watch">'
             + "".join(f"<li>{esc(w)}</li>" for w in it["watching"]) + "</ul></div></div>")
    return "".join(h)


def main():
    for it in DATA["issues"]:
        if "sections" in it and sum(s["points"] for s in it["sections"]) != len(it["developments"]):
            raise SystemExit(f"Issue {it['n']}: the points under 'sections' do not add up to its developments")
    s, issues = DATA["series"], DATA["issues"]
    newest, fired = issues[-1], [str(i["n"]) for i in issues if i["trigger"]]
    bad = newest["trigger"]
    description = (f'What AI costs: subscriptions, model prices and the spending behind them. Issue {newest["n"]}, '
                   f'{newest["week"][0].lower() + newest["week"][1:]}, with price tables, sources and the data of all issues.')
    ld = {"@context": "https://schema.org", "@type": "Dataset", "name": s["title"], "description": s["subtitle"],
          "url": "https://nmairesearch.com/cost-watch/", "identifier": doi_url(s["concept_doi"]),
          "version": f'Issue {newest["n"]}', "license": "https://creativecommons.org/licenses/by/4.0/",
          "creator": {"@type": "Organization", "name": s["author"], "url": "https://nmairesearch.com/",
                      "sameAs": f'https://orcid.org/{s["orcid"]}'},
          "distribution": {"@type": "DataDownload", "encodingFormat": "application/json",
                           "contentUrl": "https://nmairesearch.com/cost-watch/costwatch.json"}}
    parts = {
        "__DESCRIPTION__": html.escape(description),
        "__LD__": json.dumps(ld, ensure_ascii=False).replace("<", "\\u003c"),
        "__SUBTITLE__": esc(s["subtitle"]),
        "__CONCEPT_URL__": doi_url(s["concept_doi"]),
        "__CONCEPT__": esc(s["concept_doi"]),
        "__AUTHOR__": esc(s["author"]),
        "__ORCID__": esc(s["orcid"]),
        "__SIGNAL_STYLE__": ' style="color:var(--bad)"' if bad else "",
        "__DOT_STYLE__": ' style="background:var(--bad)"' if bad else "",
        "__SIGNAL__": esc(newest["status"][0] + newest["status"][1:].lower() + (", trigger fired" if bad else ", no trigger")),
        "__SIGNAL_NOTE__": f'<b>{esc(s["signal_name"])}.</b> {esc(s["signal_note"])}'
                           + (f' It was seen in Issue {", ".join(fired)}. ' if fired
                              else " It has not been seen in the records read for any issue so far. ")
                           + f'{esc(s.get("signal_limit") or "")} Read across {len(issues)} issues to date.',
        "__NEWEST_ISSUE__": render_issue(newest),
        "__DATA__": json.dumps(DATA, ensure_ascii=False),
    }
    page = TEMPLATE
    for name, text in parts.items():
        if name not in page:
            raise SystemExit(f"the template has no place for {name}")
        page = page.replace(name, text)
    out = HERE / "index.html"
    out.write_text(page, encoding="utf-8")
    print("wrote", out, "(", len(DATA["issues"]), "issues,", len(DATA["indicators"]), "indicators )")

if __name__ == "__main__":
    main()
