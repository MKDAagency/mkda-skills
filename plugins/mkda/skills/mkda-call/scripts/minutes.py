#!/usr/bin/env python3
"""Meeting minutes from a JSON file: a PDF to work on, an HTML file to open as an editable document, and Markdown.

Usage:
  python3 minutes.py data.json OUTPUT_DIR [--lang en|it] [--accent "#1E3B34"] [--second "#8A6630"] [--brand NAME] [--no-pdf]
  python3 minutes.py --selftest

The PDF needs Chrome or Chromium (found on its own, or set CHROME). Without it, use --no-pdf.
data.json: see references/minutes.md.
"""
import argparse, html, json, os, shutil, subprocess, sys, tempfile
from pathlib import Path

e = html.escape
INK, GREY, LINE, SOFT = "#1C1D1B", "#6E6C67", "#DCE3DF", "#EEF2EF"

L = {
    "en": dict(kind="Meeting minutes", steps="Next steps", actions="actions", action="Action", who="Who", due="By",
               analysis="Analysis", good="What went well", improve="What to improve", signals="Buying signals",
               objections="Objections", summary="In short", voices="What each person said", notes="Notes to work on",
               transcript="Transcript", outcome="Outcome"),
    "it": dict(kind="Verbale della call", steps="Prossimi passi", actions="azioni", action="Azione", who="Chi", due="Entro",
               analysis="Analisi", good="Cosa è andato bene", improve="Cosa migliorare", signals="Segnali d'acquisto",
               objections="Obiezioni", summary="In breve", voices="Cosa ha detto ciascuno", notes="Note per lavorarci",
               transcript="Trascrizione", outcome="Esito"),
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


def css(A, B, brand):
    return f"""
    @page {{ size: A4; margin: 17mm 17mm 20mm;
      @bottom-left {{ content: "{brand}"; font: 7.5pt 'Public Sans', Arial, sans-serif; color: {GREY}; }}
      @bottom-right {{ content: counter(page) " / " counter(pages); font: 7.5pt 'Public Sans', Arial, sans-serif; color: {GREY}; }} }}
    @page :first {{ @bottom-left {{ content: none; }} }}
    * {{ box-sizing: border-box; }}
    html {{ -webkit-print-color-adjust: exact; print-color-adjust: exact; }}
    body {{ margin: 0; color: {INK}; font: 9.6pt/1.5 'Public Sans', Arial, sans-serif; }}
    .serif {{ font-family: 'Newsreader', Georgia, serif; }}

    .top {{ display: flex; justify-content: space-between; align-items: baseline; padding-bottom: 9px; border-bottom: 1.5px solid {A}; }}
    .mark {{ font-weight: 700; letter-spacing: .02em; color: {A}; font-size: 10pt; }}
    .kind {{ color: {GREY}; font-size: 8.6pt; }}
    h1 {{ font: 500 30pt/1.04 'Newsreader', Georgia, serif; letter-spacing: -.012em; margin: 22px 0 0; color: {A}; }}
    h1 span {{ display: block; font-style: italic; font-weight: 400; color: {INK}; font-size: 21pt; margin-top: 3px; }}
    .role {{ color: {GREY}; margin: 10px 0 0; max-width: 90ch; }}
    dl.meta {{ display: grid; grid-template-columns: 1.25fr .8fr .7fr 2fr; margin: 18px 0 0; border-top: 1px solid {LINE}; border-bottom: 1px solid {LINE}; }}
    dl.meta div {{ padding: 8px 12px 9px; border-left: 1px solid {LINE}; }}
    dl.meta div:first-child {{ border-left: 0; padding-left: 0; }}
    dt {{ color: {GREY}; font-size: 7.8pt; }}
    dd {{ margin: 1px 0 0; font-weight: 600; font-size: 9.2pt; }}
    .esito {{ margin: 20px 0 6px; padding: 2px 0 2px 16px; border-left: 3px solid {B}; font: 400 13.5pt/1.42 'Newsreader', Georgia, serif; max-width: 60ch; }}

    h2 {{ font: 600 15pt/1.2 'Newsreader', Georgia, serif; color: {A}; margin: 26px 0 10px; break-after: avoid; }}
    h2 small {{ font: 400 8.6pt 'Public Sans', Arial, sans-serif; color: {GREY}; margin-left: 8px; }}
    table.passi {{ width: 100%; border-collapse: collapse; }}
    .passi th {{ text-align: left; font-weight: 500; font-size: 7.8pt; color: {GREY}; padding: 0 8px 6px 0; border-bottom: 1px solid {A}; }}
    .passi td {{ padding: 10px 8px 10px 0; border-bottom: 1px solid {LINE}; vertical-align: top; }}
    .passi tr {{ break-inside: avoid; }}
    .check {{ width: 22px; }}
    .check i {{ display: block; width: 13px; height: 13px; border: 1.5px solid {A}; border-radius: 3px; margin-top: 2px; }}
    .az b {{ display: block; font-size: 10pt; }}
    .az span {{ color: #4A4945; font-size: 8.9pt; }}
    .chi {{ width: 86px; }}
    .pill {{ display: inline-block; padding: 2px 9px; border-radius: 20px; font-size: 8pt; font-weight: 600; color: #fff; }}
    .pill.a {{ background: {A}; }} .pill.b {{ background: {B}; }}
    .entro {{ width: 104px; font-size: 8.6pt; color: #4A4945; }}

    .breve p {{ font: 400 11pt/1.6 'Newsreader', Georgia, serif; margin: 0 0 9px; max-width: 70ch; }}
    .voci {{ display: grid; grid-template-columns: 1fr 1fr; gap: 26px; margin-top: 4px; }}
    .voce h3 {{ margin: 0 0 6px; font-size: 9.6pt; padding-bottom: 5px; border-bottom: 2px solid; }}
    .voce.a h3 {{ color: {A}; }} .voce.b h3 {{ color: {B}; }}
    .voce ul, .lista {{ margin: 0; padding-left: 15px; }}
    .voce li, .lista li {{ margin-bottom: 5px; }}
    .terne {{ display: grid; grid-template-columns: 1fr 1fr; gap: 14px 26px; }}
    .blocco {{ background: {SOFT}; border-radius: 6px; padding: 12px 14px 8px; break-inside: avoid; }}
    .blocco.wide {{ grid-column: 1 / -1; background: none; padding: 0; }}
    .blocco h3 {{ margin: 0 0 7px; font: 600 10.5pt 'Newsreader', Georgia, serif; color: {A}; }}

    .trascrizione {{ margin-top: 8px; }}
    .nota {{ color: {GREY}; font-size: 8.4pt; margin: -4px 0 12px; }}
    .t {{ display: grid; grid-template-columns: 40px 1fr; gap: 12px; margin-bottom: 9px; }}
    .t time {{ color: {GREY}; font-size: 8pt; font-variant-numeric: tabular-nums; padding-top: 2px; }}
    .t p {{ orphans: 3; widows: 3; margin: 0; font: 400 10.2pt/1.55 'Newsreader', Georgia, serif; max-width: 76ch; }}
    .t b {{ font: 600 8.8pt 'Public Sans', Arial, sans-serif; margin-right: 6px; }}
    .t.a b {{ color: {A}; }} .t.b b {{ color: {B}; }}
    """


def side(name, d):
    return "a" if name.split()[0] == d["parties"][0].split()[0] else "b"


def analysis(d, t):
    a = d.get("analysis") or {}
    return [(t[label], a[k]) for k, label in ANALYSIS if a.get(k)]


def ul(items, cls="lista"):
    return f"<ul class={cls}>" + "".join(f"<li>{e(x)}</li>" for x in items) + "</ul>"


def render_pdf_html(d, t, A, B, brand):
    o = [f"<!doctype html><html><meta charset=utf-8><title>{e(d['title'])}</title><style>{css(A, B, e(brand))}</style><body>"]
    o.append(f"<div class=top><span class=mark>{e(brand)}</span><span class=kind>{t['kind']}</span></div>")
    o.append(f"<h1>{e(d['title'])}<span>{e(d.get('title2', ''))}</span></h1><p class=role>{e(d.get('subtitle', ''))}</p><dl class=meta>")
    o += [f"<div><dt>{e(k)}</dt><dd>{e(v)}</dd></div>" for k, v in d.get("meta", [])]
    o.append(f"</dl><p class=esito>{e(d['outcome'])}</p>")
    steps = d.get("steps", [])
    o.append(f"<h2>{t['steps']}<small>{len(steps)} {t['actions']}</small></h2><table class=passi><thead><tr><th></th>"
             f"<th>{t['action']}</th><th>{t['who']}</th><th>{t['due']}</th></tr></thead><tbody>")
    for s in steps:
        o.append(f"<tr><td class=check><i></i></td><td class=az><b>{e(s['what'])}</b><span>{e(s.get('detail', ''))}</span></td>"
                 f"<td class=chi><span class='pill {side(s['who'], d)}'>{e(s['who'])}</span></td><td class=entro>{e(s.get('due', ''))}</td></tr>")
    o.append("</tbody></table>")
    if analysis(d, t):
        o.append(f"<h2>{t['analysis']}</h2><div class=terne>")
        o += [f"<div class=blocco><h3>{e(h)}</h3>{ul(p)}</div>" for h, p in analysis(d, t)]
        o.append("</div>")
    o.append(f"<h2>{t['summary']}</h2><div class=breve>" + "".join(f"<p>{e(p)}</p>" for p in d.get("summary", [])) + "</div>")
    if d.get("voices"):
        o.append(f"<h2>{t['voices']}</h2><div class=voci>")
        o += [f"<div class='voce {side(n, d)}'><h3>{e(n)}</h3>{ul(p, 'x')}</div>" for n, p in d["voices"]]
        o.append("</div>")
    if d.get("sections"):
        o.append(f"<h2>{t['notes']}</h2><div class=terne>")
        o += [f"<div class=blocco><h3>{e(h)}</h3>{ul(p)}</div>" for h, p in d["sections"]]
        o.append("</div>")
    if d.get("transcript") or d.get("transcript_note"):
        o.append(f"<section class=trascrizione><h2>{t['transcript']}</h2><p class=nota>{e(d.get('transcript_note', ''))}</p>")
        o += [f"<div class='t {side(c, d)}'><time>{e(h)}</time><p><b>{e(c)}</b>{e(x)}</p></div>" for h, c, x in d.get("transcript", [])]
        o.append("</section>")
    return "".join(o) + "</body></html>"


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


def build(d, outdir, lang="en", accent="#1E3B34", second="#8A6630", brand="", pdf=True):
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
        with tempfile.NamedTemporaryFile("w", suffix=".html", delete=False, encoding="utf-8") as f:
            f.write(render_pdf_html(d, t, accent, second, brand))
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
        assert "Hi &lt;b&gt;" in page and "Buying signals" in page and "Notes to work on" not in page
        bare = {k: d[k] for k in ("file", "title", "parties", "outcome")}
        assert "Transcript" not in render_md(bare, L["en"])
    print("selftest ok")


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("data", nargs="?"); p.add_argument("outdir", nargs="?")
    p.add_argument("--lang", default="en"); p.add_argument("--accent", default="#1E3B34"); p.add_argument("--second", default="#8A6630")
    p.add_argument("--brand", default=""); p.add_argument("--no-pdf", action="store_true"); p.add_argument("--selftest", action="store_true")
    a = p.parse_args()
    if a.selftest:
        selftest(); sys.exit()
    if not (a.data and a.outdir):
        p.error("data.json and OUTPUT_DIR are required")
    for f in build(json.loads(Path(a.data).read_text(encoding="utf-8")), a.outdir, a.lang, a.accent, a.second, a.brand, not a.no_pdf):
        print(f)
