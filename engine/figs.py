"""Klocki do budowania rysunków i interaktywnych przykładów.

Każda funkcja zwraca gotowy HTML. Tematy importują je w swoim widgets.py:

    from engine.figs import *

Wbudowane zachowania JS (theme/app.js) uruchamiają się po atrybucie data-play:
    pick   – klikalne wiersze tabel (dbt(..., attrs=[...]) + console())
    steps  – przykład krok po kroku (steps_widget)
    flow   – trasa + terminal odtwarzany krok po kroku (flow_widget)
    tree   – drzewko decyzji (tree_widget)
    seq    – animowana kolejność wyszukiwania (seq_strip + przycisk data-act="play")
"""
import json
from html import escape as E

__all__ = ["E", "dbt", "lnk", "fig", "route", "cls", "ARR", "rel_card", "diamond", "console",
           "seq_strip", "steps_widget", "flow_widget", "tree_widget", "two"]


def dbt(name, cols, rows, hl=(), tag="", mod="", rowhl=(), attrs=None):
    """Tabela bazy danych. attrs: lista słowników na wiersz (id, ref, q, r) dla widżetu pick."""
    th = "".join(f'<th class="{"h" if c in hl else ""}">{c}</th>' for c in cols)
    body = ""
    for ri, r in enumerate(rows):
        a = attrs[ri] if attrs else {}
        at = "".join(f' data-{k}="{E(v)}"' for k, v in a.items())
        cl = ["r"] if ri in rowhl else []
        if a:
            cl.append("pick")
            at += ' tabindex="0" role="button"'
        c = f' class="{" ".join(cl)}"' if cl else ""
        tds = "".join(f'<td class="{"h" if cols[i] in hl else ""}">{v}</td>' for i, v in enumerate(r))
        body += f"<tr{c}{at}>{tds}</tr>"
    t = f"<span>{tag}</span>" if tag else ""
    return (f'<div class="dbt {mod}"><div class="dbh"><b>{name}</b>{t}</div>'
            f'<div class="dbs"><table class="raw"><thead><tr>{th}</tr></thead><tbody>{body}</tbody></table></div></div>')


def lnk(a, b, label=""):
    """Łącznik między tabelami, np. lnk("1", "N")."""
    return f'<div class="lnk"><span>{a}</span><i></i><span>{b}</span><small>{label}</small></div>'


def fig(inner, cap, play=None, extra=""):
    """Ramka rysunku. play = nazwa zachowania JS (dodaje plakietkę „Interaktywne”)."""
    p = f' data-play="{play}"' if play else ""
    badge = '<span class="live">Interaktywne</span>' if play else ""
    return f'<figure class="fx{" play" if play else ""}"{p}{extra}><div class="in">{badge}{inner}</div><figcaption>{cap}</figcaption></figure>'


def two(a, b):
    return f'<div class="two"><div>{a}</div><div>{b}</div></div>'


def route(steps, hl=None):
    """Trasa ze stacjami: [("kod", "opis"), ...]."""
    lis = "".join(f'<li class="{"hl" if i == hl else ""}"><code>{a}</code><span>{b}</span></li>' for i, (a, b) in enumerate(steps))
    return f'<ol class="route" style="--n:{len(steps)}">{lis}</ol>'


def cls(name, sub="", ab=False):
    """Prostokąt klasy (ab=True: przerywana ramka, np. klasa abstrakcyjna)."""
    s = f"<small>{sub}</small>" if sub else ""
    return f'<div class="cls{" ab" if ab else ""}">{name}{s}</div>'


ARR = '<div class="arr" aria-hidden="true">↓</div>'


def _rel_svg(kind):
    L, R, ys = 46, 154, (22, 60, 98)
    if kind == "fk":
        lefts, edges = [60], [(60, y) for y in ys]
    elif kind == "m2m":
        lefts, edges = list(ys), [(22, 22), (22, 60), (60, 60), (60, 98), (98, 22), (98, 98)]
    else:
        lefts, edges = list(ys), [(y, y) for y in ys]
    lines = "".join(f'<line pathLength="1" x1="{L}" y1="{a}" x2="{R}" y2="{b}"/>' for a, b in edges)
    ld = "".join(f'<circle class="l" cx="{L}" cy="{y}" r="9"/>' for y in lefts)
    rd = "".join(f'<circle class="r" cx="{R}" cy="{y}" r="9"/>' for y in ys)
    return f'<svg viewBox="0 0 200 120" aria-hidden="true"><g class="e">{lines}</g>{ld}{rd}</svg>'


def rel_card(title, code, kind, left, right, note):
    """Karta relacji; kind: "fk", "m2m" albo "o2o"."""
    return (f'<div class="rc tilt"><h5>{title}</h5><code>{code}</code>{_rel_svg(kind)}'
            f'<div class="ends"><span>{left}</span><span>{right}</span></div><p>{note}</p></div>')


def diamond(top, left, right, bottom):
    return (f'<div class="dia"><div class="t">{top}</div><div class="ar" aria-hidden="true"><span>↙</span><span>↘</span></div>'
            f'{left}{right}<div class="ar" aria-hidden="true"><span>↘</span><span>↙</span></div><div class="t">{bottom}</div></div>')


def console(q, r):
    """Mini konsola Pythona pod tabelami (widżet pick podmienia jej treść)."""
    return f'<div class="cons" aria-live="polite"><code class="cq">{E(q)}</code><code class="cr">{E(r)}</code></div>'


def seq_strip(who, seq, win, res):
    lis = "".join(f'<li class="{"win" if s == win else ""}">{s}</li>' for s in seq)
    return f'<div class="ord" data-win="{win}"><span class="k">{who}</span><ol>{lis}</ol><b>{res}</b></div>'


def steps_widget(table, cols, steps, cap, hl=(), tag=""):
    """Przykład krok po kroku. steps = [(kod, wynik, wiersze)], wiersz = [komórki..., "new"|"upd"|""]."""
    btns = "".join(
        f'<li><button type="button" class="stp{" on" if i == 0 else ""}" data-step="{i}"><span class="sn">Krok {i + 1}</span>'
        f'<code>{E(c)}</code><span class="sr">{r}</span></button></li>' for i, (c, r, _) in enumerate(steps))
    th = "".join(f'<th class="{"h" if c in hl else ""}">{c}</th>' for c in cols)
    data = E(json.dumps({"hl": [cols.index(c) for c in hl], "states": [s[2] for s in steps]}))
    t = f"<span>{tag}</span>" if tag else ""
    inner = (f'<div class="fr"><ol class="steps">{btns}</ol><div><div class="dbt"><div class="dbh"><b>{table}</b>{t}</div>'
             f'<div class="dbs"><table class="raw"><thead><tr>{th}</tr></thead><tbody data-o="rows"></tbody></table></div></div>'
             f'<div class="row-btns"><button type="button" class="btn" data-act="next">Dalej</button>'
             f'<button type="button" class="btn ghost" data-act="reset">Od nowa</button></div></div></div>')
    return fig(inner, cap, play="steps", extra=f' data-steps="{data}"')


def flow_widget(stations, lines, plan, cap, button="Uruchom jeszcze raz"):
    """Trasa + terminal. lines = [("cmd"|"out"|"add", tekst)], plan = [(stacja, ile_linii), ...]."""
    term = "".join(f'<span class="tl {k}">{E(t)}</span>' for k, t in lines)
    p = ",".join(f"{a}:{b}" for a, b in plan)
    inner = (route(stations, hl=len(stations) - 1)
             + f'<div class="term"><div class="tbar"><span>Terminal</span><button class="btn" type="button" data-act="run">{button}</button></div>'
             f'<pre aria-live="polite">{term}</pre></div>')
    return fig(inner, cap, play="flow", extra=f' data-plan="{p}"')


def tree_widget(question, branches, cap):
    """Drzewko decyzji. branches = [(id, odpowiedź, liść_html | (pytanie, [gałęzie...]))]."""
    paths = {}

    def walk(q, brs, trail):
        out = f'<div class="q">{q}</div><div class="br">'
        for bid, ans, leaf in brs:
            paths[bid] = trail + [bid]
            out += f'<div class="b" data-path="{bid}"><button type="button" class="ans" data-go="{bid}">{ans}</button>'
            if isinstance(leaf, tuple):
                out += walk(leaf[0], leaf[1], trail + [bid])
            else:
                out += f'<div class="leaf">{leaf}</div>'
            out += "</div>"
        return out + "</div>"

    inner = f'<div class="tree">{walk(question, branches, [])}</div>'
    return fig(inner, cap, play="tree", extra=f' data-paths="{E(json.dumps(paths))}"')
