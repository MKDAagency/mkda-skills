#!/usr/bin/env python3
"""Meeting minutes from a JSON file: a 16:9 PDF to read on screen, an HTML file to open as an editable document, and Markdown.

Usage:
  python3 minutes.py data.json OUTPUT_DIR [--lang en|it] [--accent "#1E3B34"] [--second "#8A6630"] [--brand NAME] [--logo FILE] [--no-pdf]
  python3 minutes.py --selftest

The PDF needs Chrome or Chromium (found on its own, or set CHROME). Without it, use --no-pdf.
data.json: see references/minutes.md.
"""
import argparse, base64, html, json, mimetypes, os, re, shutil, subprocess, sys, tempfile
from pathlib import Path

e = html.escape
INK, GREY, LINE, SOFT = "#1C1D1B", "#6E6C67", "#DCE3DF", "#EEF2EF"

L = {
    "en": dict(kind="Meeting minutes", steps="Next steps", actions="actions", action="Action", who="Who", due="By",
               analysis="Analysis", good="What went well", improve="What to improve", signals="Buying signals",
               objections="Objections", summary="In short", voices="What each person said", notes="Notes to work on",
               transcript="Transcript", outcome="Outcome", client="For", cont="continued", turns="turns"),
    "it": dict(kind="Verbale della call", steps="Prossimi passi", actions="azioni", action="Azione", who="Chi", due="Entro",
               analysis="Analisi", good="Cosa è andato bene", improve="Cosa migliorare", signals="Segnali d'acquisto",
               objections="Obiezioni", summary="In breve", voices="Cosa ha detto ciascuno", notes="Note per lavorarci",
               transcript="Trascrizione", outcome="Esito", client="Per", cont="continua", turns="interventi"),
}
ANALYSIS = [("went_well", "good"), ("to_improve", "improve"), ("buying_signals", "signals"), ("objections", "objections")]


def find_chrome():
    for c in (os.environ.get("CHROME"), "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome",
              r"C:\Program Files\Google\Chrome\Application\chrome.exe", "/opt/pw-browsers/chromium"):
        if c and Path(c).is_file():
            return c
    for n in ("google-chrome", "chromium", "chromium-browser", "chrome"):
        if shutil.which(n):
            return shutil.which(n)
    return None


def on(color):
    """White or dark text, whichever reads better on this colour."""
    h = color.lstrip("#")
    h = "".join(c * 2 for c in h) if len(h) == 3 else h
    r, g, b = (int(h[i:i + 2], 16) for i in (0, 2, 4))
    return INK if (r * 299 + g * 587 + b * 114) / 1000 > 150 else "#FFFFFF"


def css(A, B):
    serif, sans, fg = "'Newsreader', Georgia, serif", "'Public Sans', Arial, sans-serif", on(A)
    return f"""
    @page {{ size: 1280px 720px; margin: 0; }}
    * {{ box-sizing: border-box; }}
    html {{ -webkit-print-color-adjust: exact; print-color-adjust: exact; }}
    body {{ margin: 0; color: {INK}; font: 15px/1.55 {sans}; }}
    ul {{ margin: 0; padding-left: 18px; }}

    .slide {{ width: 1280px; height: 720px; display: grid; grid-template-columns: 300px 1fr; break-after: page; overflow: hidden; }}
    .slide:last-of-type {{ break-after: auto; }}
    .rail {{ background: {A}; color: {fg}; padding: 44px 34px 34px 40px; display: flex; flex-direction: column; min-width: 0; }}
    .logos {{ display: flex; align-items: center; gap: 14px; }}
    .logos > img {{ max-width: 110px; max-height: 40px; }}
    .brand {{ font-weight: 700; font-size: 17px; }}
    .client img {{ display: block; max-width: 96px; max-height: 22px; }}
    .client.plate {{ background: #fff; border-radius: 5px; padding: 5px 9px; }}
    .kind, .rail small, .rail dt, .pg, .for {{ opacity: .78; font: 400 12.5px {sans}; }}
    .kind {{ margin-top: 10px; }}
    .rail h2 {{ font: 500 38px/1.08 {serif}; margin: 50px 0 0; }}
    .rail small {{ display: block; font-size: 15px; margin-top: 12px; }}
    .rail dl {{ margin: auto 0 0; }}
    .rail dd {{ margin: 1px 0 12px; font-size: 14px; font-weight: 500; line-height: 1.4; }}
    .pg {{ margin-top: 8px; padding-top: 12px; border-top: 1px solid; display: flex; justify-content: space-between; gap: 12px; }}
    .pg b {{ white-space: nowrap; }}
    .main {{ padding: 44px 64px 40px; display: flex; flex-direction: column; min-height: 0; min-width: 0; }}
    .flow {{ flex: 1; min-height: 0; overflow: hidden; }}
    .cols {{ column-count: 2; column-gap: 56px; }}

    .cover h1 {{ font: 500 60px/1.02 {serif}; color: {A}; margin: 8px 0 0; letter-spacing: -.02em; }}
    .cover h1 span {{ display: block; font-style: italic; font-weight: 400; color: {INK}; font-size: 36px; margin-top: 8px; }}
    .role {{ color: {GREY}; font-size: 17px; margin: 22px 0 0; max-width: 62ch; }}
    .cover .logos > img {{ max-width: 190px; max-height: 80px; }}
    .cover .brand {{ font-size: 24px; }}
    .for {{ margin: 34px 0 10px; }}
    .cover .client {{ align-self: flex-start; }}
    .cover .client img {{ max-width: 190px; max-height: 60px; }}
    .outcome {{ margin: auto 0 0; padding: 4px 0 4px 26px; border-left: 4px solid {B}; font: 400 26px/1.38 {serif}; }}
    .outcome small {{ display: block; font: 500 13px {sans}; color: {B}; margin-bottom: 8px; }}

    .thead, .step {{ display: grid; grid-template-columns: 26px 1fr 150px 170px; gap: 0 20px; }}
    .thead {{ font-size: 12.5px; color: {GREY}; padding-bottom: 8px; border-bottom: 1.5px solid {A}; }}
    .step {{ padding: 11px 0 10px; border-bottom: 1px solid {LINE}; }}
    .step i {{ width: 17px; height: 17px; border: 1.8px solid {A}; border-radius: 4px; margin-top: 3px; }}
    .step.b i {{ border-color: {B}; }}
    .step b {{ display: block; font-size: 16.5px; }}
    .step .det, .due {{ color: #4A4945; font-size: 14px; }}
    .pill {{ justify-self: start; align-self: start; padding: 3px 12px; border-radius: 20px; font-size: 13px; font-weight: 600; }}
    .pill.a {{ background: {A}; color: {fg}; }} .pill.b {{ background: {B}; color: {on(B)}; }}

    .short p {{ font: 400 18.5px/1.6 {serif}; margin: 0 0 14px; break-inside: avoid; }}
    .voices {{ display: grid; grid-template-columns: 1fr 1fr; gap: 28px; align-content: start; }}
    .voice {{ background: {SOFT}; border-radius: 6px; border-top: 3px solid {A}; padding: 20px 24px 10px; }}
    .voice h3 {{ margin: 0 0 12px; font-size: 17px; color: {A}; }}
    .voice.b {{ border-color: {B}; }} .voice.b h3 {{ color: {B}; }}
    .voice li, .block li {{ margin-bottom: 10px; font-size: 16px; }}
    .block {{ break-inside: avoid; margin: 0 0 26px; }}
    .block h3 {{ font: 600 22px {serif}; color: {A}; margin: 0 0 10px; padding-bottom: 6px; border-bottom: 1.5px solid; }}
    .block.b h3 {{ color: {B}; }}
    .note {{ color: {GREY}; font-size: 13px; margin: 0 0 16px; }}
    .t {{ break-inside: avoid; margin: 0 0 9px; font: 400 15.5px/1.55 {serif}; }}
    .t time {{ font: 500 12px {sans}; color: {GREY}; margin-right: 8px; }}
    .t b {{ font: 600 13.5px {sans}; margin-right: 6px; color: {A}; }}
    .t.b b {{ color: {B}; }}
    """


# What does not fit in .flow moves to a following page, then the pages are numbered.
JS = """
const over = f => f.scrollHeight > f.clientHeight + 1 || f.scrollWidth > f.clientWidth + 1;
for (const first of [...document.querySelectorAll('.slide')]) {
  let s = first;
  for (let guard = 0; guard < 300; guard++) {
    const f = s.querySelector('.flow');
    if (!f || !over(f) || f.children.length < 2) break;
    const n = s.cloneNode(true), nf = n.querySelector('.flow');
    nf.innerHTML = '';
    n.querySelector('.rail h2 small').textContent = document.body.dataset.cont;
    n.querySelector('.note')?.remove();
    s.after(n);
    while (over(f) && f.children.length > 1) nf.prepend(f.lastElementChild);
    s = n;
  }
}
const all = document.querySelectorAll('.slide');
all.forEach((s, i) => { s.querySelector('.pg b').textContent = (i + 1) + ' / ' + all.length; });
"""


def data_uri(path):
    p = Path(path).expanduser()
    if not p.is_file():
        sys.exit(f"logo not found: {p}")
    return f"data:{mimetypes.guess_type(p.name)[0] or 'image/png'};base64," + base64.b64encode(p.read_bytes()).decode()


def split(text, n=420):
    """Long turns in pieces of whole sentences, so a page can end between two of them."""
    out, cur = [], ""
    for s in re.split(r"(?<=[.?!])\s+", text):
        if cur and len(cur) + len(s) > n:
            out.append(cur); cur = s
        else:
            cur = f"{cur} {s}".strip()
    return out + [cur]


def side(name, d):
    return "a" if name.split()[0] == d["parties"][0].split()[0] else "b"


def analysis(d, t):
    a = d.get("analysis") or {}
    return [(t[label], a[k]) for k, label in ANALYSIS if a.get(k)]


def ul(items, cls="lista"):
    return f"<ul class={cls}>" + "".join(f"<li>{e(x)}</li>" for x in items) + "</ul>"


def render_pdf_html(d, t, A, B, brand, logo=""):
    mine = f"<img src='{logo}' alt='{e(brand)}'>" if logo else f"<span class=brand>{e(brand)}</span>"
    theirs = d.get("_client_logo", "")
    if theirs:
        theirs = f"<div class='client{'' if d.get('client_logo_light') else ' plate'}'><img src='{theirs}' alt='{e(d.get('client', ''))}'></div>"
    facts = lambda rows: "".join(f"<dt>{e(k)}</dt><dd>{e(v)}</dd>" for k, v in rows)
    meta = d.get("meta", [])
    # the rail of every page repeats the first and the last pair: date and who was there
    few = facts(meta[:1] + meta[1:][-1:])

    def slide(title, body, sub=""):
        o.append(f"<section class=slide><aside class=rail><div class=logos>{mine}{theirs}</div><div class=kind>{t['kind']}</div>"
                 f"<h2>{e(title)}<small>{e(sub)}</small></h2><dl>{few}</dl><div class=pg><span>{e(d['title'])}</span><b></b></div></aside>"
                 f"<div class=main>{body}</div></section>")

    o = [f"<!doctype html><html><meta charset=utf-8><title>{e(d['title'])}</title><style>{css(A, B)}</style><body data-cont='{t['cont']}'>"]
    client = theirs or (f"<b>{e(d['client'])}</b>" if d.get("client") else "")
    o.append(f"<section class='slide cover'><aside class=rail><div class=logos>{mine}</div><div class=kind>{t['kind']}</div>"
             + (f"<div class=for>{t['client']}</div>{client}" if client else "")
             + f"<dl>{facts(meta)}</dl><div class=pg><span></span><b></b></div></aside><div class=main>"
             f"<h1>{e(d['title'])}<span>{e(d.get('title2', ''))}</span></h1><p class=role>{e(d.get('subtitle', ''))}</p>"
             f"<p class=outcome><small>{t['outcome']}</small>{e(d['outcome'])}</p></div></section>")
    steps = d.get("steps", [])
    if steps:
        rows = "".join(f"<div class='step {side(s['who'], d)}'><i></i><div><b>{e(s['what'])}</b><div class=det>{e(s.get('detail', ''))}</div></div>"
                       f"<span class='pill {side(s['who'], d)}'>{e(s['who'])}</span><span class=due>{e(s.get('due', ''))}</span></div>" for s in steps)
        slide(t["steps"], f"<div class=thead><span></span><span>{t['action']}</span><span>{t['who']}</span><span>{t['due']}</span></div>"
              f"<div class=flow>{rows}</div>", f"{len(steps)} {t['actions']}")
    block = lambda h, p, c="a": f"<div class='block {c}'><h3>{e(h)}</h3>{ul(p)}</div>"
    if analysis(d, t):
        slide(t["analysis"], "<div class='flow cols'>" + "".join(
            block(h, p, "b" if h in (t["improve"], t["objections"]) else "a") for h, p in analysis(d, t)) + "</div>")
    if d.get("summary"):
        slide(t["summary"], "<div class='flow cols short'>" + "".join(f"<p>{e(p)}</p>" for p in d["summary"]) + "</div>")
    if d.get("voices"):
        slide(t["voices"], "<div class='flow voices'>" + "".join(
            f"<div class='voice {side(n, d)}'><h3>{e(n)}</h3>{ul(p[i:i + 6])}</div>" for n, p in d["voices"] for i in range(0, len(p), 6)) + "</div>")
    if d.get("sections"):
        slide(t["notes"], "<div class='flow cols'>" + "".join(block(h, p) for h, p in d["sections"]) + "</div>")
    if d.get("transcript") or d.get("transcript_note"):
        turns = d.get("transcript", [])
        slide(t["transcript"], f"<p class=note>{e(d.get('transcript_note', ''))}</p><div class='flow cols'>" + "".join(
            f"<p class='t {side(c, d)}'>" + (f"<time>{e(h)}</time><b>{e(c)}</b>" if i == 0 else "") + f"{e(x)}</p>"
            for h, c, text in turns for i, x in enumerate(split(text))) + "</div>", f"{len(turns)} {t['turns']}" if turns else "")
    return "".join(o) + f"<script>{JS}</script></body></html>"


def render_doc_html(d, t, A, B, brand):
    """Plain HTML with inline styles: Google Drive or Word open it as an editable document."""
    col = {"a": A, "b": B}
    serif, sans = "font-family:Georgia,serif", "font-family:Arial,sans-serif"
    h2 = lambda x: f"<h2 style='{serif};color:{A};font-size:15pt;font-weight:normal;margin-top:18pt'>{e(x)}</h2>"
    lst = lambda p: "<ul>" + "".join(f"<li>{e(x)}</li>" for x in p) + "</ul>"
    o = [f"<html><head><meta charset=utf-8></head><body style='{sans};color:{INK};font-size:10pt'>"]
    o.append(f"<p style='color:{A};font-weight:bold'>{e(brand)} <span style='color:{GREY};font-weight:normal'>· {t['kind']}</span></p>")
    o.append(f"<h1 style='{serif};color:{A};font-size:26pt;font-weight:normal;margin:0'>{e(d['title'])}</h1>")
    o.append(f"<p style='{serif};font-size:17pt;font-style:italic;margin:0'>{e(d.get('title2', ''))}</p><p style='color:{GREY}'>{e(d.get('subtitle', ''))}</p>")
    o += [f"<p><span style='color:{GREY};font-size:8pt'>{e(k)}</span><br><b>{e(v)}</b></p>" for k, v in d.get("meta", [])]
    o.append(f"<p style='{serif};font-size:13pt;border-left:3px solid {B};padding-left:12px'>{e(d['outcome'])}</p>")
    o.append(h2(t["steps"]) + "<table style='border-collapse:collapse;width:100%'><tr>" + "".join(
        f"<th style='text-align:left;color:{GREY};font-size:8pt;border-bottom:1px solid {A};padding:4px'>{x}</th>" for x in ["", t["action"], t["who"], t["due"]]) + "</tr>")
    td = f"border-bottom:1px solid {LINE};padding:6px 4px;vertical-align:top"
    for s in d.get("steps", []):
        o.append(f"<tr><td style='{td}'>☐</td><td style='{td}'><b>{e(s['what'])}</b><br>{e(s.get('detail', ''))}</td>"
                 f"<td style='{td};color:{col[side(s['who'], d)]};font-weight:bold'>{e(s['who'])}</td><td style='{td}'>{e(s.get('due', ''))}</td></tr>")
    o.append("</table>")
    for i, (h, p) in enumerate(analysis(d, t)):
        o.append((h2(t["analysis"]) if i == 0 else "") + f"<h3 style='color:{A};font-size:11pt'>{e(h)}</h3>" + lst(p))
    o.append(h2(t["summary"]) + "".join(f"<p style='{serif};font-size:11pt'>{e(p)}</p>" for p in d.get("summary", [])))
    if d.get("voices"):
        o.append(h2(t["voices"]))
        o += [f"<h3 style='color:{col[side(n, d)]};font-size:11pt'>{e(n)}</h3>" + lst(p) for n, p in d["voices"]]
    for h, p in d.get("sections", []):
        o.append(h2(h) + lst(p))
    if d.get("transcript") or d.get("transcript_note"):
        o.append(h2(t["transcript"]) + f"<p style='color:{GREY};font-size:8.5pt'>{e(d.get('transcript_note', ''))}</p>")
        o += [f"<p style='{serif}'><span style='{sans};color:{GREY};font-size:8pt'>{e(h)}</span>&nbsp; "
              f"<b style='{sans};color:{col[side(c, d)]}'>{e(c)}</b>&nbsp; {e(x)}</p>" for h, c, x in d.get("transcript", [])]
    return "".join(o) + "</body></html>"


def render_md(d, t):
    out = [f"# {d['title']} {d.get('title2', '')}".rstrip(), "", d.get("subtitle", ""), ""]
    out += [f"**{k}:** {v}  " for k, v in d.get("meta", [])] + ["", f"**{t['outcome']}:** {d['outcome']}", "", f"## {t['steps']}", ""]
    out += [f"- [ ] **{s['what']}** ({s['who']}, {s.get('due', '')}) {s.get('detail', '')}".rstrip() for s in d.get("steps", [])]
    for h, p in analysis(d, t):
        out += ["", f"## {h}", ""] + [f"- {x}" for x in p]
    out += ["", f"## {t['summary']}", ""] + list(d.get("summary", []))
    for n, p in d.get("voices", []):
        out += ["", f"### {n}", ""] + [f"- {x}" for x in p]
    for h, p in d.get("sections", []):
        out += ["", f"## {h}", ""] + [f"- {x}" for x in p]
    if d.get("transcript") or d.get("transcript_note"):
        out += ["", f"## {t['transcript']}", "", d.get("transcript_note", ""), ""]
        out += sum(([f"**[{h}] {c}:** {x}", ""] for h, c, x in d.get("transcript", [])), [])
    return "\n".join(out) + "\n"


def build(d, outdir, lang="en", accent="#1E3B34", second="#8A6630", brand="", pdf=True, logo="", here="."):
    for k in ("file", "title", "parties", "outcome"):
        if not d.get(k):
            sys.exit(f"data.json: '{k}' is missing")
    t = L.get(lang, L["en"])
    outdir = Path(outdir); outdir.mkdir(parents=True, exist_ok=True)
    base = outdir / d["file"]
    files = [Path(f"{base}.md"), Path(f"{base}.doc.html")]
    files[0].write_text(render_md(d, t), encoding="utf-8")
    files[1].write_text(render_doc_html(d, t, accent, second, brand), encoding="utf-8")
    if pdf:
        chrome = find_chrome()
        if not chrome:
            sys.exit("Chrome not found: set CHROME, or run with --no-pdf")
        if d.get("client_logo"):
            # a relative path starts from the folder of data.json
            d = d | {"_client_logo": data_uri(Path(here) / Path(d["client_logo"]).expanduser())}
        with tempfile.NamedTemporaryFile("w", suffix=".html", delete=False, encoding="utf-8") as f:
            f.write(render_pdf_html(d, t, accent, second, brand, data_uri(logo) if logo else ""))
        target = Path(f"{base}.pdf")
        subprocess.run([chrome, "--headless=new", "--no-sandbox", "--disable-gpu", "--no-pdf-header-footer", "--virtual-time-budget=8000",
                        f"--print-to-pdf={target}", Path(f.name).as_uri()], check=True, capture_output=True)
        if not target.exists() or target.stat().st_size < 5000:
            sys.exit("PDF not created")
        files.insert(0, target)
    return files


def selftest():
    d = {"file": "test", "title": "Call", "parties": ["Ann", "Bo"], "outcome": "Bo waits for a quote.",
         "steps": [{"who": "Ann", "what": "Send the quote", "due": "Friday"}], "summary": ["Short."],
         "analysis": {"buying_signals": ["Asked for prices"], "objections": []}, "transcript": [["10:00", "Bo", "Hi <b>"]]}
    with tempfile.TemporaryDirectory() as tmp:
        md, doc = build(d, tmp, lang="it", pdf=False)
        text = md.read_text(encoding="utf-8")
        assert "Segnali d'acquisto" in text and "Obiezioni" not in text and "- [ ] **Send the quote**" in text, text
        page = render_pdf_html(d, L["en"], "#000", "#111", "Brand")
        assert on("#000") == "#FFFFFF" and on("#F4E9C8") == INK
        assert split("One. Two.", 5) == ["One.", "Two."] and split("") == [""]
        assert "Hi &lt;b&gt;" in page and "Buying signals" in page and "Notes to work on" not in page
        bare = {k: d[k] for k in ("file", "title", "parties", "outcome")}
        assert "Transcript" not in render_md(bare, L["en"])
    print("selftest ok")


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("data", nargs="?"); p.add_argument("outdir", nargs="?")
    p.add_argument("--lang", default="en"); p.add_argument("--accent", default="#1E3B34"); p.add_argument("--second", default="#8A6630")
    p.add_argument("--brand", default=""); p.add_argument("--logo", default=""); p.add_argument("--no-pdf", action="store_true"); p.add_argument("--selftest", action="store_true")
    a = p.parse_args()
    if a.selftest:
        selftest(); sys.exit()
    if not (a.data and a.outdir):
        p.error("data.json and OUTPUT_DIR are required")
    for f in build(json.loads(Path(a.data).read_text(encoding="utf-8")), a.outdir, a.lang, a.accent, a.second, a.brand, not a.no_pdf, a.logo, Path(a.data).resolve().parent):
        print(f)
