"""Paczka Django do laboratorium w przeglądarce (Pyodide).

Pakuje zainstalowane django + asgiref + sqlparse do jednego pliku zip, bez rzeczy,
których laboratorium nie używa (GIS, pliki statyczne admina, tłumaczenia innych języków niż pl i en).
"""
import importlib.util
import io
import zipfile
from pathlib import Path

KEEP_LANG = {"pl", "en"}
SKIP_DIRS = ("django/contrib/gis/", "django/contrib/admin/static/", "django/contrib/admindocs/",
             "django/contrib/postgres/", "django/contrib/flatpages/", "django/contrib/redirects/",
             "django/contrib/sitemaps/", "django/contrib/syndication/", "django/contrib/humanize/static/",
             "django/test/", "django/contrib/staticfiles/")


def _keep(rel):
    if rel.endswith((".pyc", ".po")) or "/__pycache__/" in rel:
        return False
    if any(rel.startswith(d) for d in SKIP_DIRS):
        return False
    parts = rel.split("/")
    if "locale" in parts:
        i = parts.index("locale")
        if len(parts) > i + 1 and parts[i + 1] not in KEEP_LANG and not parts[i + 1].endswith(".py"):
            return False
    return True


def build_bundle():
    """Zwraca (bajty zip, wersja Django)."""
    buf = io.BytesIO()
    version = "?"
    with zipfile.ZipFile(buf, "w", zipfile.ZIP_DEFLATED, compresslevel=9) as z:
        for pkg in ("django", "asgiref", "sqlparse"):
            spec = importlib.util.find_spec(pkg)
            if spec is None:
                raise SystemExit(f"BŁĄD: brak pakietu {pkg} (pip install -r requirements.txt)")
            root = Path(spec.submodule_search_locations[0])
            for f in sorted(root.rglob("*")):
                if f.is_file():
                    rel = f"{pkg}/{f.relative_to(root).as_posix()}"
                    if _keep(rel):
                        z.write(f, rel)
            if pkg == "django":
                import django
                version = django.get_version()
    return buf.getvalue(), version
