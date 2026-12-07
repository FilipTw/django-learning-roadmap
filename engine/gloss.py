"""Słowniczek: dymek z definicją przy pojęciach w tekście.

Dane pochodzą z [[glossary]] w topic.toml. Builder:
  1. owija pierwsze wystąpienie pojęcia w każdym rozdziale w <a class="gl">,
     z pominięciem nagłówków, kodu w blokach, rycin, linków i rozdziału, który pojęcie wyjaśnia;
  2. zamienia znacznik <!-- glossary --> w treści na siatkę wszystkich pojęć;
  3. wkłada dane dymków do strony jako JSON (czyta je app.js).
"""
import html
import json
import re

from pygments import highlight
from pygments.formatters import HtmlFormatter
from pygments.lexers import PythonLexer

SKIP_TAGS = {"h1", "h2", "h3", "h4", "h5", "h6", "pre", "a", "figure", "svg", "script", "style", "button",
             "th", "textarea", "select", "label", "summary"}
VOID = {"br", "img", "input", "hr", "meta", "link", "source", "wbr", "col", "area", "embed", "track", "use",
        "path", "circle", "rect", "line", "polyline", "polygon", "ellipse"}
TOKEN = re.compile(r"(<!--.*?-->|<[^>]+>)", re.S)
TAG = re.compile(r"<(/?)([a-zA-Z][\w-]*)(.*?)(/?)>\Z", re.S)
LOWER = re.compile(r"[a-ząćęłńóśźż]")
SORT = str.maketrans({"ą": "a~", "ć": "c~", "ę": "e~", "ł": "l~", "ń": "n~", "ó": "o~", "ś": "s~", "ź": "z~", "ż": "z~~"})


def inline(text):
    """`kod` -> <code>, reszta jako zwykły tekst."""
    parts = re.split(r"`([^`]+)`", text)
    return "".join(f"<code>{html.escape(p)}</code>" if i % 2 else html.escape(p) for i, p in enumerate(parts))


def key_of(g, i):
    return g.get("key") or re.sub(r"[^a-z0-9]+", "-", g["term"].lower().translate(str.maketrans("ąćęłńóśźż", "acelnoszz"))).strip("-") or f"g{i}"


class Glossary:
    def __init__(self, items, headings, fail):
        """items: lista z topic.toml; headings: {id: (poziom, numer rozdziału, etykieta)}."""
        self.items, self.terms, self.h = items, [], headings
        for i, g in enumerate(items):
            for k in ("term", "def", "see"):
                if k not in g:
                    fail(f"topic.toml: pojęcie nr {i + 1} w [[glossary]] nie ma pola {k}")
            for h in g.get("home", []):
                if h not in headings:
                    fail(f"topic.toml: pojęcie „{g['term']}” ma home = \"{h}\", a takiego nagłówka nie ma")
            if g["see"] not in headings:
                fail(f"topic.toml: pojęcie „{g['term']}” wskazuje see = \"{g['see']}\", a takiego nagłówka nie ma. "
                     f"Dostępne: {', '.join(headings)}")
            pats = []
            for p in g.get("match", []):
                try:
                    pats.append(re.compile(rf"(?<![\w-])(?:{p})(?![\w-])", re.I if LOWER.search(p) else 0))
                except re.error as e:
                    fail(f"topic.toml: zły wzorzec „{p}” przy pojęciu „{g['term']}”: {e}")
            home = {g["see"], *g.get("home", [])}
            home |= {self.parent(h) for h in home}  # wyjaśnione w podrozdziale = cały rozdział bez dymka
            self.terms.append({"key": key_of(g, i), "g": g, "pats": pats, "code": set(g.get("code", [])), "home": home})

    def parent(self, sid):
        """id rozdziału (h2), w którym leży nagłówek sid."""
        last = None
        for k, (lvl, _, _) in self.h.items():
            if lvl == 2:
                last = k
            if k == sid:
                return last
        return sid

    # ---------------------------------------------------------------- etykiety
    def label(self, sid, short=False):
        lvl, num, text = self.h[sid]
        m = re.match(r"(\d+(?:\.\d+)+)\s+(.*)", text)
        if m:
            return f"Rozdział {m.group(1)}" if short else f"Rozdział {m.group(1)} · {m.group(2)}"
        if num:
            return f"Rozdział {num}" if short else f"Rozdział {num} · {text}"
        return text

    # ---------------------------------------------------------------- linkowanie
    def link(self, body, skip_sections=()):
        out, toks = [], TOKEN.split(body)
        st = {"h2": None, "h3": None, "seen": set()}
        skipping, depth, i = None, 0, 0

        def ok(t):
            return (t["key"] not in st["seen"] and st["h2"] not in t["home"] and st["h3"] not in t["home"]
                    and st["h2"] is not None and st["h2"] not in skip_sections)

        def wrap(t, inner):
            st["seen"].add(t["key"])
            return f'<a class="gl" href="#{t["g"]["see"]}" data-g="{t["key"]}">{inner}</a>'

        def text(s):
            cands = []
            for t in self.terms:
                if not ok(t):
                    continue
                best = min((m for m in (p.search(s) for p in t["pats"]) if m), key=lambda m: m.start(), default=None)
                if best:
                    cands.append((best.start(), best.end(), t))
            cands.sort(key=lambda c: (c[0], c[0] - c[1]))
            res, pos = [], 0
            for a, b, t in cands:
                if a < pos or t["key"] in st["seen"]:
                    continue
                res += [s[pos:a], wrap(t, s[a:b])]
                pos = b
            return "".join(res) + s[pos:]

        while i < len(toks):
            tok = toks[i]
            m = TAG.match(tok) if tok.startswith("<") and not tok.startswith("<!--") else None
            if m:
                close, name, attrs, selfc = m.group(1) == "/", m.group(2).lower(), m.group(3), m.group(4) == "/"
                if not close and name in ("h2", "h3"):
                    idm = re.search(r'\bid="([^"]+)"', attrs)
                    if idm and name == "h2":
                        st.update(h2=idm.group(1), h3=None, seen=set())
                    elif idm:
                        st["h3"] = idm.group(1)
                if skipping:
                    if name == skipping and not selfc:
                        depth += -1 if close else 1
                        if depth == 0:
                            skipping = None
                elif not close and not selfc and name not in VOID and (name in SKIP_TAGS or "data-nogl" in attrs):
                    skipping, depth = name, 1
                elif name == "code" and not close:
                    j = i + 1
                    while j < len(toks) and toks[j].lower() != "</code>":
                        j += 1
                    inner = "".join(toks[i + 1:j])
                    txt = html.unescape(TOKEN.sub("", inner)).strip()
                    hit = next((t for t in self.terms if txt in t["code"] and ok(t)), None)
                    chunk = tok + inner + "</code>"
                    out.append(wrap(hit, chunk) if hit else chunk)
                    i = j + 1
                    continue
                out.append(tok)
            elif tok.startswith("<") or skipping:
                out.append(tok)
            else:
                out.append(text(tok))
            i += 1
        return "".join(out)

    # ---------------------------------------------------------------- dane dla dymków
    def data_json(self):
        fmt = HtmlFormatter(nowrap=True)
        d = {}
        for t in self.terms:
            g = t["g"]
            ex = highlight(g["ex"], PythonLexer(), fmt).rstrip() if g.get("ex") else ""
            d[t["key"]] = {"t": inline(g["term"]), "d": typo(inline(g["def"])), "x": ex, "s": g["see"], "l": self.label(g["see"])}
        return json.dumps(d, ensure_ascii=False).replace("</", "<\\/")

    def sorted(self):
        return sorted(self.terms, key=lambda t: t["g"]["term"].lower().strip("_`. ").translate(SORT))

    # ---------------------------------------------------------------- siatka i Markdown
    def grid(self, icon):
        cards = []
        for t in self.sorted():
            g = t["g"]
            cards.append(f'<li id="pojecie-{t["key"]}"><p class="gs-t">{inline(g["term"])}</p><p class="gs-d">{inline(g["def"])}</p>'
                         f'<a class="gs-go" href="#{g["see"]}">{html.escape(self.label(g["see"], short=True))}{icon("arrow-right")}</a></li>')
        return f'<p class="gs-tip">{icon("mouse-pointer-click")}Te same pojęcia mają w tekście kropkowane podkreślenie. Najedź na nie (albo stuknij), a zobaczysz definicję.</p><ul class="gs">{"".join(cards)}</ul>'

    def markdown_table(self):
        rows = "\n".join(f"| {t['g']['term']} | {t['g']['def']} |" for t in self.sorted())
        return "| Pojęcie | Znaczenie |\n|---|---|\n" + rows


# ---------------------------------------------------------------- typografia
SIEROTKA = re.compile(r"(?<![\w\-])([aiouwzAIOUWZ]) (?=\S|\Z)")
NO_TYPO = {"pre", "code", "script", "style", "textarea", "svg", "kbd"}


def nbsp(text):
    """Twarda spacja po jednoliterowym słowie (a, i, o, u, w, z), żeby nie zostawało na końcu wiersza."""
    return SIEROTKA.sub("\\1\u00a0", text)


def typo(body):
    """nbsp() w tekście strony z pominięciem kodu."""
    out, skipping, depth = [], None, 0
    for tok in TOKEN.split(body):
        m = TAG.match(tok) if tok.startswith("<") and not tok.startswith("<!--") else None
        if m:
            close, name, selfc = m.group(1) == "/", m.group(2).lower(), m.group(4) == "/"
            if skipping:
                if name == skipping and not selfc:
                    depth += -1 if close else 1
                    if depth == 0:
                        skipping = None
            elif not close and not selfc and name in NO_TYPO:
                skipping, depth = name, 1
            out.append(tok)
        elif tok.startswith("<") or skipping:
            out.append(tok)
        else:
            out.append(nbsp(tok))
    return "".join(out)
