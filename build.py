#!/usr/bin/env python3
"""Buduje serwis z tematów w folderze topics/.

  python build.py                    strona do publikacji -> _site/ (GitHub Pages)
  python build.py --single SLUG      jeden samodzielny plik HTML tematu -> _dist/SLUG.html
  python build.py --drafts           buduje też tematy, których folder zaczyna się od „_”
  python build.py --check-tasks      sprawdza zadania: rozwiązanie musi przejść, kod startowy nie

Podgląd lokalny:  python -m http.server -d _site 8000   i otwórz http://localhost:8000
"""
import argparse
import importlib.util
import re
import shutil
import sys
import tomllib
from html import escape as E
from pathlib import Path

import markdown
from pygments import highlight
from pygments.formatters import HtmlFormatter
from pygments.lexers import get_lexer_by_name

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT))
from engine.art import ART  # noqa: E402
from engine.bundle import build_bundle  # noqa: E402
from engine.gloss import Glossary, nbsp, typo  # noqa: E402
from engine.icons import icon, sprite  # noqa: E402
import json  # noqa: E402

THEME = ROOT / "theme"
FENCE = re.compile(r"^```(\w*)\n(.*?)^```[ \t]*$", re.M | re.S)
PLAYM = re.compile(r"^<!-- play:(\w+) -->\n", re.M)
LABEL = {"python": "Python", "pycon": "Konsola Pythona", "sql": "SQL", "bash": "Terminal", "text": "Tekst",
         "html": "HTML", "django": "Szablon Django", "html+django": "Szablon Django", "js": "JavaScript", "json": "JSON",
         "toml": "TOML", "yaml": "YAML", "css": "CSS", "shell": "Terminal", "console": "Terminal"}
KIND = {"NOTE": ("note", "Warto wiedzieć", "info"), "TIP": ("tip", "Wskazówka", "lightbulb"), "IMPORTANT": ("imp", "Ważne", "star"),
        "WARNING": ("warn", "Ostrożnie", "triangle-alert"), "CAUTION": ("caut", "Pułapka", "shield-alert")}
PL = str.maketrans("ąćęłńóśźż", "acelnoszz")
# liczniki w nagłówku: ikona i odmiana (1 / 2–4 / 5+)
STAT = {"tem": ("library", "temat", "tematy", "tematów"),
        "roz": ("book-open", "rozdział", "rozdziały", "rozdziałów"),
        "int": ("mouse-pointer-click", "interaktywny przykład", "interaktywne przykłady", "interaktywnych przykładów"),
        "zad": ("flask-conical", "zadanie do zakodowania", "zadania do zakodowania", "zadań do zakodowania"),
        "pyt": ("list-checks", "pytanie kontrolne", "pytania kontrolne", "pytań kontrolnych")}


def odm(n, one, few, many):
    """Polska odmiana po liczebniku: 1 rozdział, 2 rozdziały, 5 rozdziałów, 22 rozdziały."""
    if n == 1:
        return one
    return few if n % 10 in (2, 3, 4) and n % 100 not in (12, 13, 14) else many


def fail(msg):
    sys.exit(f"BŁĄD: {msg}")


# ------------------------------------------------------------------ Markdown (wersja do pobrania / GitHub)
def gh_anchor(t):
    t = t.strip().lower().replace("`", "")
    return re.sub(r"[^\w\- ]", "", t).replace(" ", "-")


def h2_list(text):
    out, in_code = [], False
    for line in text.splitlines():
        if line.startswith("```"):
            in_code = not in_code
        elif not in_code and line.startswith("## "):
            out.append(line[3:].strip())
    return out


def public_markdown(src, glossary_md=""):
    toc = "**Spis treści**\n\n" + "\n".join(f"- [{h}](#{gh_anchor(h)})" for h in h2_list(src))
    md = src.replace("[[TOC]]", toc).replace("<!-- glossary -->", glossary_md)
    md = re.sub(r"^%% fig:\w+\n", "", md, flags=re.M)
    return re.sub(r"^<!-- play:\w+ -->\n\n?", "", md, flags=re.M)


# ------------------------------------------------------------------ pomocnicze
def slug(value, sep="-"):
    v = re.sub(r"^\d+(\.\d+)?\.?\s+", "", value.lower()).translate(PL)
    v = re.sub(r"[^a-z0-9\s-]", "", v)
    return re.sub(r"[\s-]+", "-", v).strip("-")


def load_widgets(tdir):
    f = tdir / "widgets.py"
    if not f.exists():
        return {}
    spec = importlib.util.spec_from_file_location(f"widgets_{tdir.name.replace('-', '_')}", f)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return getattr(mod, "FIG", {})


def split_title(title):
    """Tytuł rozbity na litery do animacji; ostatnie słowo w kolorze akcentu."""
    words, out, i = title.split(), [], 0
    for wi, w in enumerate(words):
        letters = ""
        for ch in w:
            letters += f'<span class="ch" style="--i:{i}">{E(ch)}</span>'
            i += 1
        acc = " acc" if wi == len(words) - 1 and len(words) > 1 else ""
        out.append(f'<span class="w{acc}">{letters}</span>')
    return " ".join(out)


def nlabel(s):
    return (f'<span class="num">{s["num"]}</span>' if s["num"] else "") + s["label"]


def plain(html):
    return re.sub(r"<[^>]+>", "", html)


def marquee(terms):
    one = "".join(f'<span>{E(t)}</span><i aria-hidden="true">◆</i>' for t in terms)
    return f'<div class="marq" aria-hidden="true"><div class="mq">{one}{one}</div></div>'


def quiz_html(key, name, items):
    out = ""
    for qi, it in enumerate(items):
        bt = "".join(f'<button type="button" class="opt" data-i="{oi}"><span class="ol">{"ABCDEF"[oi]}</span>{E(o)}</button>'
                     for oi, o in enumerate(it["options"]))
        out += (f'<li class="qz-i" data-qid="{key}{qi}" data-ans="{it["answer"]}"><p class="qz-q">{E(it["q"])}</p><div class="qz-o">{bt}</div>'
                f'<p class="qz-ex" hidden><b class="qz-v"></b> {E(it["why"])}</p></li>')
    n = len(items)
    word = "pytanie" if n == 1 else "pytania" if n < 5 else "pytań"
    return (f'<section class="quiz" id="quiz-{key}" data-part="{key}" aria-label="Quiz: {E(name)}"><div class="qz-in">'
            f'<div class="qz-h"><div><p class="qz-k">Sprawdź się</p><p class="qz-t">{E(name)}: {n} {word}</p></div>'
            f'<p class="qz-s"><b data-o="score">0</b>/<span>{n}</span></p></div><ol class="qz-l">{out}</ol>'
            f'<div class="qz-f"><p class="qz-m" data-o="msg" aria-live="polite">Wybierz odpowiedź. Wyjaśnienie pojawi się od razu.</p>'
            f'<button type="button" class="btn ghost" data-act="retry">Od nowa</button></div></div></section>')


def md_inline(text):
    return markdown.markdown(text)


def task_html(key, idx, t):
    tid = f"zadanie-{key}-{idx + 1}"
    data = {k: t.get(k, "") for k in ("starter", "solution", "setup")}
    data["checks"] = t["checks"]
    checks = "".join(f'<li><i class="dot" aria-hidden="true"></i><span>{E(lab)}</span><small class="why"></small></li>' for lab, _ in t["checks"])
    return (f'<section class="task" id="{tid}" data-task="{E(json.dumps(data, ensure_ascii=False))}" aria-label="Zadanie: {E(t["title"])}"><div class="tk-in">'
            f'<div class="tk-l"><p class="tk-k">{icon("flask-conical")}Zadanie do zakodowania</p><h3 class="tk-t">{E(t["title"])}</h3>'
            f'<span class="tk-badge" hidden>{icon("trophy")}Zaliczone</span><div class="tk-p">{md_inline(t["prompt"])}</div>'
            f'<p class="tk-ch">Warunki</p><ol class="tk-c">{checks}</ol>'
            f'<div class="tk-hint" hidden>{icon("lightbulb")}<div>{md_inline(t.get("hint", ""))}</div></div></div>'
            f'<div class="tk-r"><div class="tk-bar"><span>{icon("file-code")}myapp/models.py</span><span class="tk-keys">Ctrl + Enter = sprawdź</span></div>'
            f'<div class="tk-ed"></div><div class="tk-act"><button type="button" class="btn" data-act="check">{icon("play")}<span>Sprawdź</span></button>'
            f'<button type="button" class="btn ghost" data-act="hint" aria-expanded="false">{icon("lightbulb")}<span>Podpowiedź</span></button>'
            f'<button type="button" class="btn ghost" data-act="to-lab">{icon("terminal")}<span>Otwórz w konsoli</span></button>'
            f'<button type="button" class="lnkb" data-act="solution">Pokaż rozwiązanie</button><button type="button" class="lnkb" data-act="reset">Od nowa</button></div>'
            f'<div class="tk-out" aria-live="polite"></div></div></div></section>')


# ------------------------------------------------------------------ temat
def build_topic(tdir):
    meta = tomllib.loads((tdir / "topic.toml").read_text(encoding="utf-8"))
    src = (tdir / "content.md").read_text(encoding="utf-8")
    fig = load_widgets(tdir)
    for k in ("title", "lead", "description"):
        if k not in meta:
            fail(f"{tdir.name}/topic.toml: brak pola {k}")
    if "\n## " not in src:
        fail(f"{tdir.name}/content.md: brak nagłówków ## (rozdziałów)")

    blocks = []

    def put(h):
        blocks.append(h)
        return f"\n\nZZBLOCK{len(blocks) - 1}ZZ\n\n"

    def take(m):
        lang, code = m.group(1) or "text", m.group(2)
        if lang == "mermaid":
            fm = re.search(r"%% fig:(\w+)", code)
            if not fm:
                return put("")  # diagram bez odpowiednika na stronie
            if fm.group(1) not in fig:
                fail(f"{tdir.name}: brak FIG['{fm.group(1)}'] w widgets.py")
            return put(fig[fm.group(1)] or "")
        try:
            lexer = get_lexer_by_name(lang)
        except Exception:
            lexer = get_lexer_by_name("text")
        hl = highlight(code, lexer, HtmlFormatter(nowrap=True))
        run = ""
        if lang == "python" and "from django.db import models" in code and "class " in code:
            run = ' data-run="models"'
        elif lang == "pycon":
            run = ' data-run="pycon"'
        return put(f'<div class="code"{run} data-nogl><div class="bar"><span>{icon("code-xml")}{LABEL.get(lang, lang)}</span>'
                   f'<button class="copy" type="button">{icon("copy")}<span>Kopiuj</span></button></div><pre><code>{hl.rstrip()}</code></pre></div>')

    def take_play(m):
        name = m.group(1)
        if name not in fig:
            fail(f"{tdir.name}: brak FIG['{name}'] w widgets.py (znacznik play:{name})")
        return put(f"<!--P:{name}-->" + (fig[name] or ""))

    body_md = src[src.index("\n## ") + 1:]
    body_md = FENCE.sub(take, body_md)
    body_md = PLAYM.sub(take_play, body_md)
    if "<!-- glossary -->" in body_md:
        body_md = body_md.replace("<!-- glossary -->", put("<!--GLOSS-->").strip())
    body_md = re.sub(r"(^>[^\n]*\n)\n(?=>)", r"\1\nZZSEPZZ\n\n", body_md, flags=re.M)

    conv = markdown.Markdown(extensions=["tables", "toc", "sane_lists"], extension_configs={"toc": {"slugify": slug}})
    body = conv.convert(body_md)
    body = re.sub(r"<blockquote>\s*<p>\[!(\w+)\]\s*(.*?)</blockquote>",
                  lambda m: f'<aside class="call {KIND[m.group(1)][0]}"><p class="cl">{icon(KIND[m.group(1)][2])}{KIND[m.group(1)][1]}</p><p>{m.group(2)}</aside>', body, flags=re.S)
    bulb = icon("lightbulb")
    body = re.sub(r"<blockquote>\s*<p><strong>Po ludzku:</strong>\s*(.*?)</blockquote>",
                  lambda m: f'<aside class="plain"><span class="bulb">{bulb}</span><div><p class="cl">Po ludzku</p><p>{m.group(1)[:1].upper()}{m.group(1)[1:]}</div></aside>',
                  body, flags=re.S)
    body = body.replace("<table>", '<div class="tw"><table class="stack">').replace("</table>", "</table></div>")
    body = body.replace("<p>ZZSEPZZ</p>", "")
    for i, b in enumerate(blocks):
        body = body.replace(f"<p>ZZBLOCK{i}ZZ</p>", b)
    # widżet kroków (steps) zastępuje tabelę Markdown, która stoi zaraz po nim
    body = re.sub(r'(<!--P:\w+-->(?:(?!<!--P:).)*?data-play="steps".*?</figure>)\s*<div class="tw"><table class="stack">.*?</table></div>',
                  r"\1", body, flags=re.S)
    body = re.sub(r"<!--P:\w+-->", "", body)
    if "ZZBLOCK" in body or "ZZSEPZZ" in body:
        fail(f"{tdir.name}: znacznik w złym miejscu (np. kod wewnątrz listy)")

    # nagłówki: id -> (poziom, numer rozdziału, etykieta)
    heads, cur_num = {}, None
    for hm in re.finditer(r'<h([23]) id="([^"]+)">(.*?)</h\1>', body, re.S):
        txt = plain(hm.group(3)).strip()
        if hm.group(1) == "2":
            nm = re.match(r"(\d+)\.\s*(.*)", txt, re.S)
            cur_num, txt = (nm.group(1), nm.group(2)) if nm else (None, txt)
        heads[hm.group(2)] = (int(hm.group(1)), cur_num, txt)
    gl = Glossary(meta.get("glossary", []), heads, fail)
    body = tldr_cards(body, meta.get("tldr", []), gl, fail)
    if meta.get("glossary"):
        body = gl.link(body, set(meta.get("glossary_skip", [])))
    body = body.replace("<!--GLOSS-->", gl.grid(icon) if meta.get("glossary") else "")

    # rozdziały
    secs = []
    for ch in re.split(r"(?=<h2 )", body)[1:]:
        m = re.match(r'<h2 id="([^"]+)">(.*?)</h2>', ch, re.S)
        nm = re.match(r"(\d+)\.\s*(.*)", m.group(2), re.S)
        num, label = (int(nm.group(1)), nm.group(2)) if nm else (None, m.group(2))
        secs.append({"id": m.group(1), "num": num, "label": label, "rest": ch[m.end():]})

    parts = sorted(meta.get("parts", []), key=lambda p: p["start"])
    starts = {p["start"]: p for p in parts}
    part_of, cur, seen_num = {}, None, False
    for s in secs:
        if s["num"] in starts:
            cur = starts[s["num"]]
        if s["num"]:
            seen_num = True
        part_of[s["id"]] = cur if (s["num"] or (seen_num and cur)) else None
    last_of = {}
    for s in secs:
        if part_of[s["id"]]:
            last_of[part_of[s["id"]]["start"]] = s["id"]

    main, menu, sheet, k = [], [], [], 0

    def close_sheet():
        if sheet:
            main.append('<div class="sheet">' + "\n".join(sheet) + "</div>")
            sheet.clear()

    first = [s for s in secs if part_of[s["id"]] is None]
    if first:
        links = ""
        for x in first:
            links += f'<a href="#{x["id"]}" data-id="{x["id"]}" style="--k:{k}"><i class="ck" aria-hidden="true"></i>{nlabel(x)}</a>'
            k += 1
        menu.append(f'<div class="mp"><p class="mp-h"><span>0</span>Start</p>{links}</div>')

    for s in secs:
        P = part_of[s["id"]]
        if s["num"] in starts:
            close_sheet()
            members = [x for x in secs if part_of[x["id"]] is P]
            chips = "".join(f'<a href="#{x["id"]}">{nlabel(x)}</a>' for x in members)
            key = P["roman"].lower()
            pno = parts.index(P) + 1
            main.append(
                f'<section class="cover stick sc-{P.get("scheme", "green")}" id="czesc-{key}" aria-label="Część {P["roman"]}: {E(P["name"])}"><div class="cv-in">'
                f'<div class="cv-tx"><p class="cv-n" aria-hidden="true"><span>Część</span>{pno:02d}</p><p class="cv-t" role="heading" aria-level="2">{E(P["name"])}</p>'
                f'<p class="cv-d">{E(P["desc"])}</p><nav class="cv-c" aria-label="Rozdziały części {P["roman"]}">{chips}</nav></div>'
                f'<div class="cv-art">{ART[P.get("art", "table")]}</div></div>{marquee(P.get("terms", []))}</section>')
            links = ""
            for x in members:
                links += f'<a href="#{x["id"]}" data-id="{x["id"]}" style="--k:{k}"><i class="ck" aria-hidden="true"></i>{nlabel(x)}</a>'
                k += 1
            for ti, t in enumerate(P.get("task", [])):
                links += f'<a class="mp-t" href="#zadanie-{key}-{ti + 1}" data-task="zadanie-{key}-{ti + 1}" style="--k:{k}"><i class="ck" aria-hidden="true"></i>{icon("flask-conical")}Zadanie: {E(t["title"])}</a>'
                k += 1
            q = f'<a class="mp-q" href="#quiz-{key}" style="--k:{k}">Sprawdź się <b data-qscore="{key}">0/{len(P.get("quiz", []))}</b></a>' if P.get("quiz") else ""
            k += 1
            menu.append(f'<div class="mp"><p class="mp-h"><span>{P["roman"]}</span>{E(P["name"])}</p>{links}{q}</div>')
        pname = f'{P["roman"]} {P["name"]}' if P else "Start"
        gut = ""
        if s["num"]:
            gut = (f'<div class="gut" aria-hidden="true"><div class="gut-in"><b>{s["num"]:02d}</b><span>{E(P["name"] if P else "")}</span>'
                   f'<i class="gut-bar"><i></i></i></div></div>')
        tl = " tldr" if s is secs[0] and not s["num"] else ""
        ic_name = meta.get("icons", {}).get(str(s["num"])) if s["num"] else None
        ic_name = ic_name or meta.get("icons", {}).get(plain(s["label"]).strip())
        badge = f'<span class="chi">{icon(ic_name)}</span>' if ic_name else ""
        sheet.append(f'<section class="sec{tl}" data-sec="{s["id"]}" data-label="{E(plain(s["label"]))}" data-num="{s["num"] or ""}" data-part="{E(pname)}">'
                     f'{gut}<h2 id="{s["id"]}">{badge}<span>{nlabel(s)}</span></h2>{s["rest"]}</section>')
        if P and last_of.get(P["start"]) == s["id"]:
            for ti, t in enumerate(P.get("task", [])):
                sheet.append(task_html(P["roman"].lower(), ti, t))
            if P.get("quiz"):
                sheet.append(quiz_html(P["roman"].lower(), P["name"], P["quiz"]))
    close_sheet()

    n_play = sum(1 for b in blocks if 'data-play="' in b) + (1 if (tdir / "hero.html").exists() and 'data-play="' in (tdir / "hero.html").read_text(encoding="utf-8") else 0)
    n_q = sum(len(p.get("quiz", [])) for p in parts)
    n_t = sum(len(p.get("task", [])) for p in parts)
    n_ch = sum(1 for s in secs if s["num"])
    stats = {"roz": n_ch, "int": n_play, "zad": n_t, "pyt": n_q}
    hero_pic = ((tdir / "hero.html").read_text(encoding="utf-8") if meta.get("hero") and (tdir / "hero.html").exists()
                else f'<div class="hero-art sc-{meta.get("scheme", "green")}">{ART[meta.get("art", "table")]}</div>')
    return {"slug": tdir.name, "meta": meta, "main": typo("\n".join(main)), "menu": "".join(menu), "nsec": len(secs), "nq": n_q,
            "stats": stats, "hero": hero_pic, "md": public_markdown(src, gl.markdown_table() if meta.get("glossary") else ""),
            "gloss": gl.data_json() if meta.get("glossary") else "", "js": (tdir / "widgets.js") if (tdir / "widgets.js").exists() else None}


def stats_html(stats):
    out, i = "", 0
    for k, v in stats.items():
        if not v:
            continue
        ic, *forms = STAT[k]
        out += (f'<li style="--i:{i}"><span class="st-ic">{icon(ic)}</span><b data-count="{v}">{v}</b>'
                f'<span class="st-l">{odm(v, *forms)}</span></li>')
        i += 1
    return out


def tldr_cards(body, cfg, gl, fail):
    """Pierwsza lista w rozdziale bez numeru na początku („W 60 sekund”) -> karty.
    Punkt zaczyna się od **pogrubionego tytułu**; ikona i link do rozdziału: tldr = [...] w topic.toml."""
    first = re.search(r'<h2 id="[^"]+">(.*?)</h2>', body, re.S)
    if not first or re.match(r"\s*\d+\.", plain(first.group(1))):
        return body
    end = body.find("<h2 ", first.end())
    seg = body[first.end():end if end > 0 else len(body)]
    um = re.search(r"<ul>(.*?)</ul>", seg, re.S)
    if not um:
        return body
    lis, cards = re.findall(r"<li>(.*?)</li>", um.group(1), re.S), []
    for i, li in enumerate(lis):
        c = cfg[i] if i < len(cfg) else {}
        m = re.match(r"\s*<strong>(.*?)</strong>\s*(.*)", li, re.S)
        title, rest = (re.sub(r"\.\s*$", "", m.group(1)), m.group(2)) if m else ("", li)
        go = ""
        if c.get("see"):
            if c["see"] not in gl.h:
                fail(f"topic.toml: tldr nr {i + 1} wskazuje see = \"{c['see']}\", a takiego nagłówka nie ma")
            go = f'<a class="tg-go" href="#{c["see"]}">{E(gl.label(c["see"], short=True))}{icon("arrow-right")}</a>'
        t_html = f'<p class="tg-t" data-nogl>{title}</p>' if title else ""
        art = f'<div class="tg-art sc-green" aria-hidden="true" data-nogl>{ART[c["art"]]}</div>' if c.get("art") in ART else ""
        cards.append(f'<li style="--i:{i}"><div class="tg-top"><span class="tg-ic">{icon(c.get("icon", "sparkles"))}</span>'
                     f'<span class="tg-n">{i + 1:02d}</span></div>{t_html}<p class="tg-d">{rest}</p>{go}{art}</li>')
    new = f'<ul class="tg">{"".join(cards)}</ul>'
    a = first.end() + um.start()
    return body[:a] + new + body[a + len(um.group(0)):]


def render_topic(t, site, single=False):
    m = t["meta"]
    tpl = (THEME / "page.html").read_text(encoding="utf-8")
    css = (THEME / "style.css").read_text(encoding="utf-8")
    app = (THEME / "app.js").read_text(encoding="utf-8")
    wjs = t["js"].read_text(encoding="utf-8") if t["js"] else ""
    labjs = lab_js()
    if single:
        head = f"<style>\n{css}\n</style>"
        scripts = (f"<script>\n{wjs}\n</script>\n" if wjs else "") + f"<script>\n{app}\n</script>\n<script>\n{labjs}\n</script>"
        assets = ""
        home = ""
        dl = ""
    else:
        head = '<link rel="stylesheet" href="../assets/style.css">'
        scripts = ('<script src="widgets.js"></script>\n' if wjs else "") + '<script src="../assets/app.js"></script>\n<script src="../assets/lab.js"></script>'
        assets = "../assets/"
        home = f'<a class="home" href="../">← {E(site["title"])}</a>'
        dl = f'<p><a href="{t["slug"]}.md" download>Pobierz całość jako Markdown</a></p>'
    rep = {
        "LANG": site.get("lang", "pl"), "TITLE": E(m["title"]), "DESC": E(m["description"]), "SLUG": t["slug"],
        "KICKER": E(m.get("kicker", "")), "TITLE_HTML": split_title(m["title"]), "LEAD": nbsp(E(m["lead"])),
        "STATS": stats_html(t["stats"]), "HERO_PIC": t["hero"], "MAIN": t["main"], "MENU": t["menu"],
        "NSEC": str(t["nsec"]), "NQ": str(t["nq"]), "SOURCE": E(m.get("source", "")), "SOURCE_NAME": E(m.get("source_name", m.get("source", ""))),
        "VERIFIED": E(m.get("verified", "")), "HEAD": head, "SCRIPTS": scripts, "HOME": home, "DOWNLOAD": dl,
        "SITE_TITLE": E(site["title"]), "SITE_NOTE": E(site.get("note", "")), "ASSETS": assets, "SPRITE": sprite(),
        "GLOSS": f'<script type="application/json" id="gl-data">{t["gloss"]}</script>' if t["gloss"] else "",
    }
    for k, v in rep.items():
        tpl = tpl.replace("{{" + k + "}}", v)
    if "{{" in tpl:
        fail("page.html: nieznany znacznik " + re.search(r"\{\{\w+\}\}", tpl).group(0))
    return tpl


def lab_bundle():
    """Django dla laboratorium jako JSON (zip w base64): plik danych, który serwuje każdy hosting."""
    import base64
    zbytes, dj = build_bundle()
    data = json.dumps({"django": dj, "zip": base64.b64encode(zbytes).decode("ascii")})
    return data, dj, len(zbytes)


def lab_js():
    lab_py = (THEME / "lab.py").read_text(encoding="utf-8")
    return (THEME / "lab.js").read_text(encoding="utf-8").replace('"__LAB_PY__"', json.dumps(lab_py))


def render_home(topics, site):
    tpl = (THEME / "home.html").read_text(encoding="utf-8")
    cards = ""
    for t in topics:
        m = t["meta"]
        meta = "".join(f"<li><b>{v}</b> {odm(v, *STAT[k][1:])}</li>" for k, v in t["stats"].items() if v)
        cards += (f'<a class="tcard sc-{m.get("scheme", "green")} tilt" href="{t["slug"]}/">'
                  f'<div class="tc-art">{ART[m.get("art", "table")]}</div><div class="tc-tx">'
                  f'<p class="tc-k">{E(m.get("source_name", ""))}</p><h2 style="view-transition-name:t-{t["slug"]}">{E(m["title"])}</h2>'
                  f'<p class="tc-d">{nbsp(E(m["description"]))}</p><ul class="tc-m">{meta}</ul>'
                  f'<div class="tc-p" data-slug="{t["slug"]}" data-nsec="{t["nsec"]}" data-nq="{t["nq"]}"><span><i></i></span><small>Jeszcze nie zaczęte</small></div>'
                  f'<span class="tc-go">Czytaj {icon("arrow-right")}</span></div></a>')
    total = {"tem": len(topics), **{k: sum(t["stats"][k] for t in topics) for k in ("roz", "int", "zad", "pyt")}}
    rep = {"LANG": site.get("lang", "pl"), "SITE_TITLE": E(site["title"]), "TAGLINE": E(site.get("tagline", "")),
           "INTRO": nbsp(E(site.get("intro", ""))), "NOTE": E(site.get("note", "")), "CARDS": cards, "STATS": stats_html(total),
           "TITLE_HTML": split_title(site["title"]), "SPRITE": sprite(),
           "I_READ": icon("book-open"), "I_CLICK": icon("mouse-pointer-click"), "I_CODE": icon("flask-conical"), "I_QUIZ": icon("list-checks"),
           "I_GO": icon("arrow-right")}
    for k, v in rep.items():
        tpl = tpl.replace("{{" + k + "}}", v)
    return tpl


def check_tasks(dirs):
    import os
    import tempfile
    os.environ["LAB_HOME"] = tempfile.mkdtemp(prefix="lab-")
    sys.path.insert(0, str(THEME))
    import lab  # noqa: PLC0415
    bad = 0
    for d in dirs:
        meta = tomllib.loads((d / "topic.toml").read_text(encoding="utf-8"))
        for p in meta.get("parts", []):
            for t in p.get("task", []):
                sol = json.loads(lab.check(t["solution"], t.get("setup", ""), t["checks"]))
                sta = json.loads(lab.check(t["starter"], t.get("setup", ""), t["checks"]))
                ok = sol.get("passed") and not sta.get("passed")
                bad += not ok
                marks = "".join("✓" if i["ok"] else "✗" for i in sol["items"])
                print(f"{'OK ' if ok else 'ŹLE'} {d.name} / {t['title']}: rozwiązanie {marks}, start {'przechodzi (za łatwe!)' if sta.get('passed') else 'nie przechodzi'}")
                for i in sol["items"]:
                    if not i["ok"]:
                        print(f"      ✗ {i['label']}: {i['why']}")
                if sol.get("error"):
                    print(f"      błąd rozwiązania: {sol['error']}")
    if bad:
        fail(f"{bad} zadań do poprawy")


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--single", metavar="SLUG", help="zbuduj jeden samodzielny plik HTML tematu")
    ap.add_argument("--drafts", action="store_true", help="buduj też foldery zaczynające się od _")
    ap.add_argument("--check-tasks", action="store_true", help="sprawdź zadania w zwykłym Pythonie (wymaga Django)")
    a = ap.parse_args()
    site = tomllib.loads((ROOT / "site.toml").read_text(encoding="utf-8"))
    dirs = sorted(d for d in (ROOT / "topics").iterdir()
                  if d.is_dir() and (d / "topic.toml").exists() and (a.drafts or a.single or not d.name.startswith("_")))
    if a.check_tasks:
        check_tasks(dirs)
        return
    if a.single:
        d = ROOT / "topics" / a.single
        if not d.exists():
            fail(f"nie ma tematu topics/{a.single}")
        t = build_topic(d)
        out = ROOT / "_dist" / t["slug"]
        out.mkdir(parents=True, exist_ok=True)
        (out / "index.html").write_text(render_topic(t, site, single=True), encoding="utf-8")
        (out / "django-lab.json").write_text(lab_bundle()[0], encoding="ascii")
        print(f"OK  _dist/{t['slug']}/index.html + django-lab.json (wgraj oba pliki razem)")
        return
    topics = sorted((build_topic(d) for d in dirs), key=lambda t: (t["meta"].get("order", 99), t["slug"]))
    out = ROOT / "_site"
    if out.exists():
        shutil.rmtree(out)
    (out / "assets").mkdir(parents=True)
    for f in ("style.css", "app.js"):
        shutil.copy(THEME / f, out / "assets" / f)
    (out / "assets" / "lab.js").write_text(lab_js(), encoding="utf-8")
    data, dj, zlen = lab_bundle()
    (out / "assets" / "django-lab.json").write_text(data, encoding="ascii")
    print(f"OK  laboratorium: Django {dj}, {zlen / 1e6:.1f} MB (zip) w django-lab.json")
    (out / ".nojekyll").write_text("")
    (out / "index.html").write_text(render_home(topics, site), encoding="utf-8")
    for t in topics:
        td = out / t["slug"]
        td.mkdir()
        (td / "index.html").write_text(render_topic(t, site), encoding="utf-8")
        (td / f"{t['slug']}.md").write_text(t["md"], encoding="utf-8")
        if t["js"]:
            shutil.copy(t["js"], td / "widgets.js")
        print(f"OK  {t['slug']}: {t['stats']}")
    print(f"Gotowe: _site/ ({len(topics)} {odm(len(topics), 'temat', 'tematy', 'tematów')})")


if __name__ == "__main__":
    main()
