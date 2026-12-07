# Po ludzku

Opracowania dokumentacji Django wytłumaczone prosto: każda strona dokumentacji w całości, z diagramami, przykładami do klikania, **prawdziwym Django uruchamianym w przeglądarce** (konsola i zadania do zakodowania) oraz quizami po każdej części. Serwis jest statyczny i publikuje się sam na GitHub Pages.

## Szybki start

Potrzebujesz Pythona 3.11 lub nowszego.

```bash
pip install -r requirements.txt
python build.py                        # buduje serwis do folderu _site/
python -m http.server -d _site 8000    # podgląd: http://localhost:8000
```

Inne polecenia:

```bash
python build.py --drafts               # buduje też szkice (foldery zaczynające się od „_”)
python build.py --single django-modele # samodzielna wersja tematu -> _dist/django-modele/ (index.html + django-lab.json)
python build.py --check-tasks          # sprawdza zadania: rozwiązania muszą przejść, kod startowy nie
```

## Publikacja na GitHub Pages

1. Załóż nowe repozytorium na GitHubie (może być publiczne) i wypchnij do niego ten folder na gałąź `main`.
2. W repozytorium wejdź w **Settings → Pages → Build and deployment** i jako **Source** wybierz **GitHub Actions**.
3. Każde wypchnięcie zmian na `main` uruchamia `.github/workflows/pages.yml`: workflow buduje serwis i go publikuje. Postęp widać w zakładce **Actions**.
4. Strona będzie pod adresem `https://<twoja-nazwa>.github.io/<nazwa-repozytorium>/`.

Wszystkie odnośniki są względne, więc serwis działa pod dowolnym adresem, także z własną domeną.

## Struktura

```text
build.py              budowanie serwisu (Markdown -> HTML)
site.toml             nazwa serwisu, hasło, opis strony głównej
engine/figs.py        klocki do rysunków i przykładów (tabele bazy, trasy, kroki, drzewka…)
engine/art.py         ilustracje okładek (SVG)
engine/icons.py       ikony Lucide wbudowane jako sprite
engine/bundle.py      pakuje Django do laboratorium (assets/django-lab.json: zip w base64, ok. 2 MB)
theme/page.html       szablon strony tematu
theme/home.html       szablon strony głównej
theme/style.css       wygląd całego serwisu
theme/app.js          quizy, postęp, menu, animacje i wbudowane przykłady
theme/lab.js          laboratorium: ładowanie Pythona, edytor, konsola, zadania
theme/lab.py          Django w przeglądarce: myapp/models.py, tabele, system checks, konsola z SQL
topics/<temat>/       jeden folder = jeden temat = jeden adres strony
  topic.toml          tytuł, źródło, części, quizy
  content.md          treść (czytelna też na GitHubie i do pobrania jako .md)
  widgets.py          rysunki i przykłady tego tematu (opcjonalnie)
  widgets.js          zachowanie własnych przykładów (opcjonalnie)
  hero.html           własny interaktywny obrazek w nagłówku (opcjonalnie)
topics/_szablon/      gotowy punkt startowy nowego tematu
```

## Jak dodać nowy temat

1. Skopiuj `topics/_szablon` do nowego folderu, np. `topics/django-widoki`. Nazwa folderu to adres strony (`…/django-widoki/`), więc używaj małych liter i myślników.
2. Uzupełnij `topic.toml`: tytuł, opis, źródło, części z quizami (opis każdego pola jest w pliku).
3. Napisz `content.md` według zasad poniżej.
4. Opcjonalnie dodaj rysunki i przykłady w `widgets.py`.
5. Zbuduj i obejrzyj: `python build.py`, potem `python -m http.server -d _site 8000`.
6. Wypchnij zmiany na `main`. Strona główna sama pokaże nowy temat.

Najprościej: poproś Claude, żeby opracował wybraną stronę dokumentacji „w formacie projektu Po ludzku” i dołącz ten plik README.

## Zasady pisania content.md

- `# Tytuł` i wstęp przed pierwszym `##` są tylko w pliku .md. Na stronie zastępuje je nagłówek z `topic.toml`.
- `[[TOC]]` w wersji .md zamienia się w spis treści.
- Rozdziały to `## 1. Tytuł`, `## 2. Tytuł`… Numer decyduje, w której części jest rozdział (pole `start` w `topic.toml`). Rozdziały bez numeru (np. `## Ściąga`) należą do bieżącej części, a te przed rozdziałem 1 do „Startu”.
- Pierwszy rozdział bez numeru (np. `## W 60 sekund`) wyświetla listę jako karty. Każdy punkt zacznij od pogrubionego tytułu: `- **Model = tabela.** Reszta zdania…`. Ikonę i link do rozdziału dla każdej karty ustawiasz w `topic.toml` (`tldr = [...]`, w tej samej kolejności). Pierwsza karta jest duża; `art = "table"` doda jej ilustrację.
- `<!-- glossary -->` w osobnej linii wstawia siatkę słowniczka (na stronie karty, w pliku .md tabela). Pojęcia pochodzą z `[[glossary]]` w `topic.toml`, opis niżej.
- `> **Po ludzku:** …` to ramka z porównaniem z codziennego życia.
- Ramki uwag w stylu GitHuba: `> [!NOTE]`, `> [!TIP]`, `> [!IMPORTANT]`, `> [!WARNING]`, `> [!CAUTION]`.
- Bloki kodu z językiem (`python`, `pycon`, `sql`, `bash`, `html+django`, `text`…) dostają kolory i przycisk „Kopiuj”.
- Tabele Markdown na telefonie same zamieniają się w karty.
- Diagram Mermaid z pierwszą linią `%% fig:nazwa` zostaje w pliku .md, a na stronie zastępuje go `FIG["nazwa"]` z `widgets.py`. Bez tej linii diagram jest tylko w .md.
- `<!-- play:nazwa -->` w osobnej linii wstawia na stronie `FIG["nazwa"]` (w pliku .md znika). Jeśli to przykład krok po kroku (`steps_widget`), tabela Markdown stojąca zaraz pod znacznikiem jest wersją dla .md i na stronie zostaje zastąpiona.

## Słowniczek i dymki z definicjami

Pojęcia wpisane do `[[glossary]]` w `topic.toml` dostają w tekście kropkowane podkreślenie. Po najechaniu (albo stuknięciu na telefonie) pokazuje się dymek: definicja, opcjonalny mini przykład kodu i link „Rozdział N” do miejsca, gdzie pojęcie jest wyjaśnione. Klawiatura też działa: Tab, Esc.

```toml
[[glossary]]
term = "`ForeignKey`"                        # nazwa; `kod` w odwrotnych apostrofach
def = "Relacja wiele-do-jednego: …"           # jedno–dwa proste zdania
see = "wiele-do-jednego-foreignkey"           # id nagłówka, który pojęcie wyjaśnia
match = ["klucz\\w* obc\\w*"]                # wzorce w zwykłym tekście; w TOML \\w* = dowolna końcówka
code = ["ForeignKey", "models.ForeignKey"]    # dokładne napisy w `kodzie` w tekście
ex = "manufacturer = models.ForeignKey(...)"  # opcjonalnie: mini przykład w dymku
home = []                                     # opcjonalnie: dodatkowe nagłówki bez dymka
```

- Podkreślone jest tylko **pierwsze** wystąpienie pojęcia w każdym rozdziale, żeby tekst się nie zaśmiecał.
- Pomijane są: nagłówki, bloki kodu, ryciny, linki, rozdział z `see` (cały, także gdy `see` to podrozdział) i rozdziały z `glossary_skip = [...]`.
- Wzorzec pisany WIELKIMI literami (np. `"ORM"`) rozróżnia wielkość liter; pozostałe nie.
- Id nagłówka to jego tytuł małymi literami, bez polskich znaków i numeru, ze spacjami zamienionymi na myślniki (np. `### 8.1 Wiele-do-jednego: \`ForeignKey\`` → `wiele-do-jednego-foreignkey`). Gdy się pomylisz, build wypisze listę dostępnych id.
- Pojęcie bez `match` i `code` jest tylko w siatce słowniczka.

## Laboratorium: prawdziwe Django w przeglądarce

Każdy temat ma konsolę Django (przycisk „Konsola” na dolnym pasku) i zadania do zakodowania.
Działa to bez serwera: Python 3.14 (Pyodide 314.0.8 z CDN jsDelivr) i Django z pliku `assets/django-lab.json`
uruchamiają się w przeglądarce czytelnika dopiero przy pierwszym użyciu (ok. 13 MB, potem z pamięci podręcznej).

- Kod w edytorze staje się plikiem `myapp/models.py`. „Zastosuj” zakłada tabele w nowej, pustej bazie SQLite w pamięci i uruchamia systemowe sprawdzenia Django.
- W konsoli działa zwykły Python. Pod każdym poleceniem widać SQL wysłany do bazy. Pomocnicy: `sql(Model)`, `tabela(Model)`, `pola(Model)`.
- Bloki `python` z `from django.db import models` i definicją klasy dostają przycisk **Wypróbuj** (kod trafia do konsoli). Bloki `pycon` (`>>>`) dostają **Uruchom**: najpierw ładuje się najbliższy wcześniejszy blok z modelami, potem wykonują się kolejne linie.
- Zadania opisujesz w `topic.toml` jako `[[parts.task]]` (przykład w `topics/_szablon`). Pojawiają się na końcu części, przed quizem. `checks` to pary `[opis, wyrażenie]`; wyrażenie ma dać `True` po wykonaniu kodu użytkownika i opcjonalnego `setup`. Zawsze uruchom `python build.py --check-tasks`.
- Wersję Pythona zmieniasz stałą `PYO` w `theme/lab.js`, wersję Django w `requirements.txt`.

## Klocki w widgets.py

```python
from engine.figs import *

FIG = {}
FIG["nazwa"] = fig(inner_html, "Podpis pod rysunkiem")   # zwykły rysunek
```

| Klocek | Co robi |
|---|---|
| `dbt(nazwa, kolumny, wiersze, hl=…, tag=…)` | tabela bazy danych; `hl` = kolumny do wyróżnienia |
| `lnk("1", "N")` | łącznik między tabelami |
| `route([(kod, opis), …], hl=i)` | trasa ze stacjami |
| `cls(nazwa, opis, ab=True)` | prostokąt klasy (przerywany = abstrakcyjna) |
| `rel_card(…)`, `diamond(…)`, `two(a, b)` | karta relacji, romb dziedziczenia, dwie kolumny |
| `steps_widget(tabela, kolumny, kroki, podpis)` | przykład krok po kroku (wbudowane `steps`) |
| `flow_widget(stacje, linie_terminala, plan, podpis)` | trasa + terminal odtwarzany krok po kroku (`flow`) |
| `tree_widget(pytanie, gałęzie, podpis)` | klikalne drzewko decyzji (`tree`) |
| `dbt(..., attrs=[{id, ref, q, r}])` + `console(q, r)` w `fig(..., play="pick")` | klikalne wiersze powiązanych tabel |
| `seq_strip(…)` w `fig(..., play="seq")` z przyciskiem `data-act="play"` | animowana kolejność wyszukiwania |

Własne zachowanie przykładu dopisujesz w `widgets.js` danego tematu:

```js
(window.PL_WIDGETS = window.PL_WIDGETS || {}).moj = (root, {$, $$, esc, wait}) => {
  // root = element z data-play="moj"
};
```

## Kolory, ilustracje, ikony i fonty

- Ikony rozdziałów: tabela `[icons]` w `topic.toml` (numer albo tytuł rozdziału, wartość to nazwa ikony z `engine/icons.py`). Nową ikonę dodasz, dopisując jej nazwę z [lucide.dev](https://lucide.dev) do listy w `engine/icons.py`.
- Fonty (Google Fonts): Geist 400–900 (tekst, tytuły i duże cyfry), Geist Mono (kod i etykiety).

- Schematy kolorów (`scheme`): `green`, `mint`, `yellow`, `ink`, `coral`.
- Ilustracje (`art`): `table`, `form`, `network`, `gears`, `tree`, `folders`, `terminal`, `layers`, `route`.

Nowy schemat to jedna linijka `.sc-nazwa{…}` w `theme/style.css`. Nowa ilustracja to wpis w `engine/art.py`.

## Co już działa w każdym temacie

- przyklejone okładki części, na które wjeżdża kartka z treścią, i przesuwane hasła reagujące na prędkość przewijania,
- numery rozdziałów w marginesie z paskiem postępu czytania (od 1240 px szerokości), zakreślacz przy pogrubieniach,
- słowniczek: dymki z definicją przy pojęciach i siatka wszystkich pojęć, liczniki z ikonami i poprawną odmianą („1 temat”, „2 tematy”, „5 tematów”),
- pływający pasek z postępem i bieżącym rozdziałem, pełnoekranowy spis treści, quizy z konfetti za komplet,
- postęp i wyniki zapisane w przeglądarce (`localStorage`), widoczne też na stronie głównej,
- konsola Django w przeglądarce, przyciski „Wypróbuj”/„Uruchom” przy kodzie i zadania sprawdzane automatycznie,
- tryb jasny i ciemny według systemu, wersja na telefon, wyłączanie animacji przy ustawieniu „ogranicz ruch”, płynne przejścia między stronami (w przeglądarkach, które je obsługują).

## Licencje zewnętrzne

- Ikony: [Lucide](https://lucide.dev), licencja ISC.
- Pyodide: licencja MPL-2.0 (ładowane z CDN). Django, asgiref, sqlparse: licencja BSD (spakowane w `django-lab.json`).
