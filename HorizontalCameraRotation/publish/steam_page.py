"""Draw Steam markup as a local HTML page that looks like a Workshop item page.

An approximation for checking structure, not Steam's own renderer.
"""
import base64, html, re

SIMPLE = {"h1": ("<h1>", "</h1>"), "h2": ("<h2>", "</h2>"), "h3": ("<h3>", "</h3>"), "b": ("<b>", "</b>"), "i": ("<i>", "</i>"),
          "u": ("<u>", "</u>"), "strike": ("<s>", "</s>"), "spoiler": ('<span class="spoiler">', "</span>"), "code": ("<pre>", "</pre>"),
          "table": ("<table>", "</table>"), "tr": ("<tr>", "</tr>"), "th": ("<th>", "</th>"), "td": ("<td>", "</td>")}
BLOCK = "h1|h2|h3|list|olist|quote|code|table|hr"


def to_html(text):
    # Steam drops the line break that follows a block element.
    text = re.sub(rf"(\[/(?:{BLOCK})\])\n", r"\1", text)
    text = re.sub(r"(\[(?:list|olist|table|tr)\]|\[/(?:tr|th|td)\])\s*\n\s*", r"\1", text)
    text = re.sub(r"\n\s*(\[\*\]|\[/(?:list|olist|table)\])", r"\1", text)
    out, lists, raw, image = [], [], False, False
    for part in re.split(r"(\[/?(?:[a-z0-9]+|\*)(?:=[^\]]*)?\])", text):
        m = re.fullmatch(r"\[(/?)([a-z0-9]+|\*)(?:=([^\]]*))?\]", part)
        if raw and not (m and m[1] and m[2] == "noparse"):
            m = None
        if not m:
            safe = html.escape(part)
            if not raw and not image:
                safe = re.sub(r"(?<![\"'=])(https?://[^\s<]+)", r'<a href="\1">\1</a>', safe)
            out.append(safe.replace("\n", "<br>"))
            continue
        close, tag, arg = bool(m[1]), m[2], m[3]
        if tag == "noparse":
            raw = not close
        elif tag in SIMPLE:
            out.append(SIMPLE[tag][close])
        elif tag == "*":
            if lists and lists[-1][1]:
                out.append("</li>")
            if lists:
                lists[-1][1] = True
            out.append("<li>")
        elif tag in ("list", "olist"):
            name = "ul" if tag == "list" else "ol"
            if not close:
                lists.append([name, False])
                out.append(f"<{name}>")
            elif lists:
                out.append(("</li>" if lists.pop()[1] else "") + f"</{name}>")
        elif tag == "url":
            out.append("</a>" if close else f'<a href="{html.escape(arg or "", quote=True)}">')
        elif tag == "quote":
            who = f"<div class=who>Originally posted by <b>{html.escape(arg)}</b>:</div>" if arg else ""
            out.append("</blockquote>" if close else f"<blockquote>{who}")
        elif tag == "img":
            image = not close
            out.append('">' if close else '<img class=bb src="')
        elif tag == "hr":
            out.append("" if close else "<hr>")
        else:
            out.append(f'<mark title="unknown Steam markup">{html.escape(part)}</mark>')
    return "".join(out)


STYLE = """
body{margin:0;background:#1b2838;color:#acb2b8;font:14px/1.5 "Motiva Sans",Arial,Helvetica,sans-serif}
main{max-width:940px;margin:0 auto;padding:24px}
.title{color:#fff;font-size:26px;margin:0 0 14px}
.top{display:flex;gap:16px;flex-wrap:wrap;margin-bottom:18px}
img.bb{max-width:100%}.top img{width:200px;height:200px;object-fit:contain;background:#0e1a27;image-rendering:auto}
.side{background:#0e1a27;padding:12px 16px;flex:1;min-width:240px}
.side a,.tag{color:#67c1f5}.note{color:#8f98a0;font-size:12px}
nav{display:flex;gap:4px}
nav button{background:#22384f;color:#acb2b8;border:0;padding:9px 14px;font:inherit;cursor:pointer}
nav button[aria-selected=true]{background:#0e1a27;color:#fff}
nav button:focus-visible{outline:2px solid #67c1f5}
section{background:#0e1a27;padding:18px 20px;overflow-wrap:anywhere}
section[hidden]{display:none}
h1,h2,h3{font-weight:400;color:#5aa9d6;margin:0 0 8px;line-height:1.25}
section h1{font-size:20px}section h2{font-size:18px}section h3{font-size:16px}
a{color:#fff;text-decoration:underline}
hr{border:0;border-top:1px solid #4d5a66;margin:12px 0}
ul,ol{margin:6px 0 12px;padding-left:28px}
table{border-collapse:collapse;margin:8px 0;max-width:100%}th,td{border:1px solid #4d5a66;padding:5px 9px;text-align:left}th{color:#fff}
blockquote{margin:8px 0;padding:10px 12px;border:1px solid #4d5a66}.who{font-size:12px;margin-bottom:6px}
pre{background:#111c28;border:1px solid #4d5a66;padding:10px;overflow:auto;white-space:pre-wrap}
.spoiler{background:#000;color:#000}.spoiler:hover{color:#fff}
.blocked{color:#ffb86b}mark{background:#b33;color:#fff}
"""


def page(cfg, live, icon, version, problems):
    esc = html.escape
    img = f'<img alt="Preview image" src="data:image/{icon.suffix[1:]};base64,{base64.b64encode(icon.read_bytes()).decode()}">' if icon.exists() else ""
    views = [("New description", cfg["description"]), ("Change note", cfg["changenote"]), ("Live description", live["description"])]
    tabs = "".join(f'<button role=tab aria-selected={"true" if n == 0 else "false"} data-n={n}>{t}</button>' for n, (t, _) in enumerate(views))
    bodies = "".join(f'<section role=tabpanel{" hidden" if n else ""}>{to_html(b) if b else "<span class=note>(empty)</span>"}</section>' for n, (_, b) in enumerate(views))
    blocked = "".join(f"<div class=blocked>Blocked: {esc(p)}</div>" for p in problems)
    return f"""<!doctype html><html lang=en><meta charset=utf-8><meta name=viewport content="width=device-width,initial-scale=1">
<title>{esc(cfg['title'])} preview</title><style>{STYLE}</style><main>
<p class=note>Local preview. An approximation of Steam's page, nothing was uploaded.</p>
<div class=title>{esc(cfg['title'])}</div><div class=top>{img}<div class=side>
<div>Tags: <span class=tag>{esc(', '.join(cfg['tags']))}</span> <span class=note>(live: {esc(', '.join(live['tags']) or 'none')})</span></div>
<div>Version in the repository: {esc(str(version))}</div><div>Description: {len(cfg['description'].encode('utf-8'))} of 7999 bytes</div>
<div><a href="https://steamcommunity.com/sharedfiles/filedetails/?id={cfg['workshop_id']}">Live Workshop page</a></div>{blocked}</div></div>
<nav role=tablist>{tabs}</nav>{bodies}</main>
<script>const b=[...document.querySelectorAll('nav button')],s=[...document.querySelectorAll('section')];
b.forEach((x,n)=>x.onclick=()=>b.forEach((y,m)=>{{y.setAttribute('aria-selected',m===n);s[m].hidden=m!==n}}));</script></html>"""
