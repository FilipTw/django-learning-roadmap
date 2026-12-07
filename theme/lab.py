"""Laboratorium: prawdziwe Django uruchamiane w przeglądarce (Pyodide).

Kod użytkownika staje się plikiem myapp/models.py. Po każdym „Zastosuj” powstaje nowa,
pusta baza SQLite w pamięci z tabelami tych modeli. Działa też w zwykłym CPythonie (testy).
"""
import code
import contextlib
import io
import json
import os
import re
import sys
import traceback
import types

# Pyodide ma zawsze uruchomioną pętlę asyncio; w jednowątkowej przeglądarce zapytania synchroniczne są bezpieczne.
os.environ.setdefault("DJANGO_ALLOW_ASYNC_UNSAFE", "true")
BASE = os.environ.get("LAB_HOME", "/home/pyodide/labapp")
os.makedirs(os.path.join(BASE, "myapp"), exist_ok=True)
for name, body in (("__init__.py", ""), ("models.py", "")):
    with open(os.path.join(BASE, "myapp", name), "w") as fh:
        fh.write(body)
if BASE not in sys.path:
    sys.path.insert(0, BASE)

import django  # noqa: E402
from django.conf import settings  # noqa: E402

if not settings.configured:
    settings.configure(
        DEBUG=True,
        INSTALLED_APPS=["myapp"],
        DATABASES={"default": {"ENGINE": "django.db.backends.sqlite3", "NAME": ":memory:"}},
        DEFAULT_AUTO_FIELD="django.db.models.BigAutoField",
        USE_TZ=False,
        TIME_ZONE="UTC",
        LANGUAGE_CODE="pl",
        USE_I18N=True,
        SECRET_KEY="lab",
    )
    django.setup()

from django.apps import apps  # noqa: E402
from django.core import checks as dj_checks  # noqa: E402
from django.db import connection, models, reset_queries  # noqa: E402
from django.utils import translation  # noqa: E402

translation.activate("pl")
STATE = {"ns": None, "console": None, "models": []}


def _short_exc():
    et, ev, tb = sys.exc_info()
    if isinstance(ev, SyntaxError):
        return f"SyntaxError: {ev.msg} (linia {ev.lineno})"
    frames = [f for f in traceback.extract_tb(tb) if f.filename in ("models.py", "<konsola>", "<zadanie>")]
    where = f" (linia {frames[-1].lineno})" if frames and frames[-1].filename == "models.py" else ""
    return f"{et.__name__}: {ev}{where}"


def _reset_app():
    cfg = apps.get_app_config("myapp")
    apps.all_models["myapp"].clear()
    cfg.models = apps.all_models["myapp"]
    apps._pending_operations.clear()
    apps.clear_cache()
    from django.db.backends.base.base import BaseDatabaseWrapper
    BaseDatabaseWrapper.close(connection)  # SQLite w pamięci: zamknięcie = nowa, pusta baza
    return cfg


def _sql_for(model):
    with connection.schema_editor(collect_sql=True) as se:
        se.create_model(model)
    return se.collected_sql


# ------------------------------------------------------------------ pomocnicy w konsoli
def sql(model):
    """Pokazuje CREATE TABLE, którego Django użyło dla modelu."""
    for s in _sql_for(model):
        print(s)


def tabela(model):
    """Pokazuje wszystkie wiersze tabeli modelu."""
    cols = [f.column for f in model._meta.concrete_fields]
    rows = [[str(v) for v in r] for r in model.objects.values_list(*[f.attname for f in model._meta.concrete_fields])]
    width = [max([len(c)] + [len(r[i]) for r in rows]) for i, c in enumerate(cols)]
    line = lambda vals: " │ ".join(v.ljust(width[i]) for i, v in enumerate(vals))
    print(model._meta.db_table)
    print(line(cols))
    print("─┼─".join("─" * w for w in width))
    for r in rows:
        print(line(r))
    if not rows:
        print("(pusta tabela)")


def pola(model):
    """Wypisuje pola modelu z typem i najważniejszymi opcjami."""
    for f in model._meta.get_fields():
        if f.auto_created and not f.concrete:
            print(f"{f.name:<18} relacja odwrotna od {f.related_model.__name__}")
            continue
        opts = [o for o in ("null", "blank", "unique", "primary_key") if getattr(f, o, False)]
        ml = getattr(f, "max_length", None)
        if ml:
            opts.insert(0, f"max_length={ml}")
        print(f"{f.name:<18} {type(f).__name__}" + (f"  ({', '.join(opts)})" if opts else ""))


def example_create(model):
    """Przykładowe wywołanie create() dla modelu (do podpowiedzi w konsoli)."""
    args = []
    for f in model._meta.concrete_fields:
        if f.auto_created or f.primary_key and isinstance(f, models.AutoField) or f.has_default() or getattr(f, "auto_now_add", False) or getattr(f, "auto_now", False) or f.null:
            continue
        if f.is_relation:
            return ""
        if f.choices:
            v = repr(f.choices[0][0])
        elif isinstance(f, (models.IntegerField, models.FloatField)):
            v = "1"
        elif isinstance(f, models.BooleanField):
            v = "True"
        elif isinstance(f, models.DateTimeField):
            v = '"2026-12-07 12:00"'
        elif isinstance(f, models.DateField):
            v = '"2026-12-07"'
        elif isinstance(f, models.DecimalField):
            v = '"9.99"'
        elif isinstance(f, models.EmailField):
            v = '"jan@example.com"'
        else:
            v = '"' + {"first_name": "Jan", "last_name": "Kowalski", "name": "Fiat", "title": "Lalka"}.get(f.name, "tekst") + '"'
        args.append(f"{f.name}={v}")
    return f"{model.__name__}.objects.create({', '.join(args)})"


HELPERS = {"sql": sql, "tabela": tabela, "pola": pola, "models": models, "connection": connection}


# ------------------------------------------------------------------ zastosowanie models.py
def apply(src):
    """Wykonuje kod jako myapp/models.py, zakłada tabele i uruchamia system checks."""
    cfg = _reset_app()
    mod = types.ModuleType("myapp.models")
    mod.__file__ = os.path.join(BASE, "myapp", "models.py")
    sys.modules["myapp.models"] = mod
    out = {"ok": True, "error": None, "models": [], "checks": [], "stdout": ""}
    buf = io.StringIO()
    try:
        with contextlib.redirect_stdout(buf):
            exec(compile(src, "models.py", "exec"), mod.__dict__)
    except Exception:
        out.update(ok=False, error=_short_exc(), stdout=buf.getvalue())
        STATE["ns"] = None
        return json.dumps(out)
    created = []
    try:
        with connection.schema_editor() as se:
            for m in cfg.get_models():
                if m._meta.proxy or not m._meta.managed:
                    continue
                se.create_model(m)
                created.append(m._meta.db_table)
    except Exception:
        out.update(ok=False, error=_short_exc())
    for m in cfg.get_models():
        kind = "proxy" if m._meta.proxy else ("niezarządzany" if not m._meta.managed else "")
        out["models"].append({"name": m.__name__, "table": m._meta.db_table, "kind": kind, "create": "" if m._meta.abstract else example_create(m)})
    try:
        for e in dj_checks.run_checks(app_configs=[cfg]):
            if e.id in ("models.W042",):
                continue
            obj = getattr(e, "obj", None)
            if hasattr(obj, "model") and hasattr(obj, "name"):
                where = f"{obj.model.__name__}.{obj.name}"
            elif isinstance(obj, type):
                where = obj.__name__
            else:
                where = ""
            out["checks"].append({"id": e.id, "level": "błąd" if e.is_serious() else "ostrzeżenie", "msg": str(e.msg), "hint": e.hint or "", "where": where})
    except Exception:
        out["checks"].append({"id": "?", "level": "błąd", "msg": _short_exc(), "hint": "", "where": ""})
    out["stdout"] = buf.getvalue()
    ns = dict(HELPERS)
    ns.update({k: v for k, v in mod.__dict__.items() if not k.startswith("__")})
    STATE["ns"] = ns
    STATE["console"] = None
    STATE["models"] = [m["name"] for m in out["models"]]
    return json.dumps(out)


# ------------------------------------------------------------------ konsola
class _Console(code.InteractiveConsole):
    def showsyntaxerror(self, filename=None, **kw):
        et, ev, _ = sys.exc_info()
        self.write(f"SyntaxError: {getattr(ev, 'msg', ev)}\n")

    def showtraceback(self):
        et, ev, _ = sys.exc_info()
        self.write(f"{et.__name__}: {ev}\n")

    def write(self, data):
        sys.stdout.write(data)


def run(line):
    """Wykonuje jedną linię (albo blok) jak konsola Pythona. Zwraca wynik i zapytania SQL."""
    if STATE["ns"] is None:
        return json.dumps({"out": "Najpierw zastosuj poprawny models.py.\n", "sql": [], "more": False, "error": True})
    if STATE["console"] is None:
        STATE["console"] = _Console(STATE["ns"], filename="<konsola>")
    reset_queries()
    buf = io.StringIO()
    with contextlib.redirect_stdout(buf), contextlib.redirect_stderr(buf):
        more = STATE["console"].push(line)
    qs = [q["sql"] for q in connection.queries if not q["sql"].startswith(("SAVEPOINT", "RELEASE SAVEPOINT", "PRAGMA", "BEGIN", "COMMIT"))]
    text = buf.getvalue()
    err = bool(re.match(r"^[A-Za-z_.]*(Error|Exception|DoesNotExist|MultipleObjectsReturned)\b", text.splitlines()[-1] if text.strip() else ""))
    return json.dumps({"out": text, "sql": qs, "more": more, "error": err})


def run_block(src):
    """Wykonuje sesję w stylu >>> / ... (z dokumentacji) linia po linii."""
    results = []
    cur = []
    for raw in src.splitlines():
        if raw.startswith(">>> ") or raw == ">>>":
            if cur:
                results.append("\n".join(cur))
            cur = [raw[4:]]
        elif raw.startswith("... ") or raw == "...":
            cur.append(raw[4:])
        elif not cur and raw.strip().startswith("#"):
            continue
    if cur:
        results.append("\n".join(cur))
    out = []
    for stmt in results:
        lines = stmt.split("\n")
        r = None
        for i, ln in enumerate(lines):
            r = json.loads(run(ln))
        if r and r["more"]:
            r = json.loads(run(""))
        out.append({"in": stmt, **(r or {})})
    return json.dumps(out)


# ------------------------------------------------------------------ zadania
def check(src, setup, items):
    """Zastosowuje kod i sprawdza listę warunków [[opis, wyrażenie], ...]."""
    res = json.loads(apply(src))
    res["items"] = []
    if not res["ok"] or STATE["ns"] is None:
        res["items"] = [{"label": lab, "ok": False, "why": "kod się nie uruchomił"} for lab, _ in items]
        return json.dumps(res)
    ns = dict(STATE["ns"])
    if setup:
        try:
            with contextlib.redirect_stdout(io.StringIO()):
                exec(compile(setup, "<zadanie>", "exec"), ns)
        except Exception:
            res["setup_error"] = _short_exc()
    for label, expr in items:
        try:
            with contextlib.redirect_stdout(io.StringIO()):
                ok = bool(eval(compile(expr, "<zadanie>", "eval"), ns))
            res["items"].append({"label": label, "ok": ok, "why": "" if ok else "warunek niespełniony"})
        except Exception:
            res["items"].append({"label": label, "ok": False, "why": _short_exc()})
    res["passed"] = all(i["ok"] for i in res["items"])
    return json.dumps(res)


READY = json.dumps({"python": sys.version.split()[0], "django": django.get_version()})
