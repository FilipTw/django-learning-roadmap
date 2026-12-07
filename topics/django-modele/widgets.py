"""Rysunki i przykłady tematu „Modele w Django”.

Klucze FIG odpowiadają znacznikom w content.md:
  ```mermaid + %% fig:nazwa   (w Markdownie zostaje diagram Mermaid, na stronie ten HTML)
  <!-- play:nazwa -->         (tylko na stronie)
None = nic nie wstawiaj na stronie.
"""
from engine.figs import *  # noqa: F401,F403

FIG = {"orm": None}

# ------------------------------------------------------------------ 3. migracje
FIG["flow"] = flow_widget(
    [("models.py", "Piszesz model"), ("INSTALLED_APPS", "Włączasz aplikację"), ("makemigrations", "Django pisze plan zmian"),
     ("migrate", "Plan trafia do bazy"), ("tabela", "Gotowa do pracy")],
    [("cmd", "$ python manage.py makemigrations"), ("out", "Migrations for 'myapp':"), ("out", "  myapp/migrations/0001_initial.py"),
     ("add", "    + Create model Person"), ("cmd", "$ python manage.py migrate myapp"), ("out", "Operations to perform:"),
     ("out", "  Apply all migrations: myapp"), ("out", "Running migrations:"), ("add", "  Applying myapp.0001_initial... OK")],
    [(0, 0), (1, 0), (2, 4), (3, 5), (4, 0)],
    "Droga od modelu do bazy i prawdziwy wydruk z Django 6.1.4. Przycisk pokazuje ją krok po kroku.",
)

# ------------------------------------------------------------------ 4. typy pól (widżet ft, widgets.js)
FT_TABS = ["CharField", "IntegerField", "BooleanField", "DateField", "EmailField", "TextField"]
FIG["fieldtype"] = fig(
    '<div class="seg" role="group" aria-label="Typ pola">'
    + "".join(f'<button type="button" class="sg{" on" if i == 0 else ""}" data-t="{t}" aria-pressed="{"true" if i == 0 else "false"}">{t}</button>' for i, t in enumerate(FT_TABS))
    + '</div><div class="ft"><div class="ft-src"><code data-o="code">name = models.CharField(max_length=30)</code><span>jedna linijka w modelu</span></div><div class="ft-out">'
    '<div class="ft-c"><p class="k">1. Baza danych: typ kolumny</p><div class="mini"><span data-o="colname">name</span><b data-o="col">varchar(30)</b></div><div class="mini sub"><span>wartość w bazie</span><b data-o="stored">\'Jan\'</b></div></div>'
    '<div class="ft-c"><p class="k">2. Formularz: widżet (wypróbuj)</p><div data-o="widget"><input class="mock" id="ft-input" type="text" value="Jan" aria-label="Wartość pola"></div><span class="mut" data-o="tag">&lt;input type="text"&gt;</span></div>'
    '<div class="ft-c"><p class="k">3. Walidacja</p><span class="rule" data-o="rule">najwyżej 30 znaków</span><span class="msg ok" data-o="msg" aria-live="polite">Poprawne</span></div>'
    "</div></div>",
    "Wybierz typ pola i wpisz coś do formularza. Komunikaty to prawdziwe, polskie teksty Django.",
    play="ft",
)

# ------------------------------------------------------------------ 5. null / blank (widżet nb)
FIG["nullblank"] = fig(
    '<div class="nbx"><div class="nb-ctl">'
    '<div class="seg" role="group" aria-label="Rodzaj pola"><button type="button" class="sg on" data-kind="text" aria-pressed="true">Pole tekstowe</button><button type="button" class="sg" data-kind="int" aria-pressed="false">Pole liczbowe</button></div>'
    '<label class="sw"><input type="checkbox" id="nb-null"><span class="tr" aria-hidden="true"></span><code>null=True</code><small>baza może trzymać NULL</small></label>'
    '<label class="sw"><input type="checkbox" id="nb-blank"><span class="tr" aria-hidden="true"></span><code>blank=True</code><small>formularz przepuści puste</small></label>'
    '</div><div class="nb-out"><code class="nb-code" data-o="code">nick = models.CharField(max_length=30)</code>'
    '<p class="k">Użytkownik wysyła formularz z pustym polem:</p>'
    '<div class="two"><div class="res-card"><p class="k">Formularz</p><p class="big bad" data-o="form">✗ To pole jest wymagane.</p></div>'
    '<div class="res-card"><p class="k">Baza danych</p><p class="big bad" data-o="db">nic nie zapisano</p></div></div>'
    '<p class="nb-note" data-o="note">Ustawienie domyślne: pole jest obowiązkowe.</p></div></div>',
    "Przełączaj null i blank. Wyniki sprawdzone na formularzach Django 6.1.4.",
    play="nb",
)

# ------------------------------------------------------------------ 5. choices (widżet ch)
CH = [("FR", "Pierwszy rok"), ("SO", "Drugi rok"), ("JR", "Trzeci rok"), ("SR", "Czwarty rok"), ("GR", "Absolwent")]
FIG["choices"] = fig(
    '<div class="chz"><div class="two"><div><p class="k">Na ekranie: drugi element (wybierz)</p>'
    '<select class="mock" id="ch-sel" aria-label="Rok studiów">' + "".join(f'<option value="{v}">{l}</option>' for v, l in CH) + "</select>"
    '<button type="button" class="btn ghost" data-act="reorder">Zamień kolejność opcji</button>'
    '<p class="mig" data-o="mig" aria-live="polite"></p></div>'
    '<div><p class="k">W bazie: pierwszy element</p>'
    + dbt("myapp_student", ["id", "year_in_school"], [["1", '<b data-o="val">FR</b>']], hl=("year_in_school",))
    + '<div class="cons"><code class="cq">s.year_in_school</code><code class="cr" data-o="raw">\'FR\'</code>'
    '<code class="cq">s.get_year_in_school_display()</code><code class="cr" data-o="disp">\'Pierwszy rok\'</code></div>'
    "</div></div></div>",
    "Krótki kod trafia do bazy, a etykieta – na ekran. Zmiana kolejności opcji oznacza nową migrację (wydruk z Django 6.1.4).",
    play="ch",
)

# ------------------------------------------------------------------ 5. default vs db_default (widżet df)
LANES = [("orm", "Obiekt tworzony w Pythonie", "Task.objects.create()", "default", "wygrywa, gdy ustawione są oba"),
         ("sql", "Wiersz wstawiony ręcznym SQL", "INSERT INTO myapp_task …", "db_default", "wartość wstawia baza"),
         ("mig", "Migracja dodaje nowe pole", "manage.py migrate", "db_default", "wartość dostają istniejące wiersze")]
FIG["defaults"] = fig(
    '<code class="nb-code">status = models.CharField(max_length=10, default="python", db_default="baza")</code>'
    '<div class="dfl"><div class="lanes">'
    + "".join(
        f'<button type="button" class="lane" data-src="{k}"><span class="src">{a}<code>{c}</code></span><i aria-hidden="true"></i>'
        f'<span><b class="res{" db" if d == "db_default" else ""}">{d}</b><small>{n}</small></span></button>'
        for k, a, c, d, n in LANES)
    + "</div><div>"
    + dbt("myapp_task", ["id", "status", "skąd"], [["1", "'baza'", "migracja"], ["2", "'python'", "ORM"], ["3", "'baza'", "ręczny SQL"]], hl=("status",), mod="dtab")
    + "</div></div>",
    "Kliknij źródło, żeby wstawić wiersz. Wyniki jak w Django 6.1.4: wiersz, który istniał przed migracją, także dostał wartość 'baza'.",
    play="df",
)

# ------------------------------------------------------------------ 5. zmiana klucza głównego (wbudowany widżet steps)
FIG["fruit"] = steps_widget(
    "myapp_fruit", ["name", "color"],
    [('fruit = Fruit.objects.create(name="Apple", color="Green")', "Powstaje wiersz Apple.", [["Apple", "Green", ""]]),
     ('fruit.name = "Pear"\nfruit.save()', "Apple zostaje bez zmian, powstaje nowy wiersz Pear.", [["Apple", "Green", ""], ["Pear", "Green", "new"]]),
     ('pear = Fruit.objects.get(name="Pear")\npear.name = "Apple"\npear.color = "Red"\npear.save()',
      "Klucz Apple już istnieje, więc ten wiersz zostanie nadpisany. Pear zostaje bez zmian.", [["Apple", "Red", "upd"], ["Pear", "Green", ""]])],
    "Zmiana klucza głównego nie przenosi obiektu. Przejdź przez trzy kroki i obserwuj tabelę.",
    hl=("name",), tag="name to klucz główny",
)

FIG["pk"] = fig(
    two('<p class="k">Bez <code>primary_key=True</code></p>'
        + dbt("myapp_person", ["id", "first_name"], [["1", "Jan"], ["2", "Anna"]], hl=("id",), tag="id dodane przez Django"),
        '<p class="k">Z <code>primary_key=True</code> na polu name</p>'
        + dbt("myapp_fruit", ["name", "color"], [["Apple", "Red"], ["Pear", "Green"]], hl=("name",), tag="bez kolumny id")),
    "Każdy model ma dokładnie jeden klucz główny: automatyczne pole id albo twoje własne.",
)

# ------------------------------------------------------------------ 8. relacje
FIG["rel3"] = fig(
    '<div class="rel3">'
    + rel_card("Wiele-do-jednego", "ForeignKey", "fk", "producent", "samochody", "Jeden producent, wiele aut. Każde auto ma jednego producenta.")
    + rel_card("Wiele-do-wielu", "ManyToManyField", "m2m", "pizze", "dodatki", "Pizza ma wiele dodatków, a dodatek trafia na wiele pizz.")
    + rel_card("Jeden-do-jednego", "OneToOneField", "o2o", "miejsca", "restauracje", "Każde miejsce ma najwyżej jedną restaurację i odwrotnie.")
    + "</div>",
    "Trzy rodzaje relacji, które obsługuje Django.",
)

FIG["fk"] = fig(
    '<div class="row">'
    + dbt("myapp_manufacturer", ["id", "name"], [["1", "Fiat"], ["2", "Toyota"]], hl=("id",),
          attrs=[{"id": "m1", "ref": "", "q": "fiat.car_set.all()", "r": "<QuerySet [<Car: Panda>, <Car: 500>]>"},
                 {"id": "m2", "ref": "", "q": "toyota.car_set.all()", "r": "<QuerySet [<Car: Corolla>]>"}])
    + lnk("1", "N")
    + dbt("myapp_car", ["id", "model", "manufacturer_id"], [["1", "Panda", "1"], ["2", "500", "1"], ["3", "Corolla", "2"]], hl=("manufacturer_id",),
          attrs=[{"id": "c1", "ref": "m1", "q": "panda.manufacturer", "r": "<Manufacturer: Fiat>"},
                 {"id": "c2", "ref": "m1", "q": "car_500.manufacturer", "r": "<Manufacturer: Fiat>"},
                 {"id": "c3", "ref": "m2", "q": "corolla.manufacturer", "r": "<Manufacturer: Toyota>"}])
    + "</div>" + console("fiat.car_set.all()", "<QuerySet [<Car: Panda>, <Car: 500>]>"),
    "Kliknij wiersz producenta albo auta. ForeignKey to kolumna manufacturer_id; wyniki zakładają, że __str__ zwraca nazwę.",
    play="pick",
)

FIG["m2m"] = fig(
    '<div class="row">'
    + dbt("myapp_pizza", ["id", "name"], [["1", "Margherita"], ["2", "Hawajska"]],
          attrs=[{"id": "p1", "ref": "", "q": "margherita.toppings.all()", "r": "<QuerySet [<Topping: ser>]>"},
                 {"id": "p2", "ref": "", "q": "hawajska.toppings.all()", "r": "<QuerySet [<Topping: ser>, <Topping: szynka>, <Topping: ananas>]>"}])
    + lnk("1", "N")
    + dbt("myapp_pizza_toppings", ["pizza_id", "topping_id"], [["1", "1"], ["2", "1"], ["2", "2"], ["2", "3"]], hl=("pizza_id", "topping_id"), tag="tworzy Django",
          attrs=[{"id": f"j{i}", "ref": f"p{p} t{t}", "q": f"wiersz tabeli łączącej: pizza {p} + dodatek {t}", "r": "(ten wiersz to jedno połączenie)"}
                 for i, (p, t) in enumerate([(1, 1), (2, 1), (2, 2), (2, 3)])])
    + lnk("N", "1")
    + dbt("myapp_topping", ["id", "name"], [["1", "ser"], ["2", "szynka"], ["3", "ananas"]],
          attrs=[{"id": "t1", "ref": "", "q": "ser.pizza_set.all()", "r": "<QuerySet [<Pizza: Margherita>, <Pizza: Hawajska>]>"},
                 {"id": "t2", "ref": "", "q": "szynka.pizza_set.all()", "r": "<QuerySet [<Pizza: Hawajska>]>"},
                 {"id": "t3", "ref": "", "q": "ananas.pizza_set.all()", "r": "<QuerySet [<Pizza: Hawajska>]>"}])
    + "</div>" + console("hawajska.toppings.all()", "<QuerySet [<Topping: ser>, <Topping: szynka>, <Topping: ananas>]>"),
    "Kliknij pizzę albo dodatek: zobaczysz, które wiersze tabeli łączącej je spinają.",
    play="pick",
)

FIG["through"] = fig(
    '<div class="row col9">'
    + dbt("myapp_person", ["id", "name"], [["1", "Ringo Starr"], ["2", "Paul McCartney"]])
    + lnk("1", "N")
    + dbt("myapp_membership", ["person_id", "group_id", "date_joined", "invite_reason"],
          [["1", "1", "1962-08-16", "Potrzebny nowy perkusista."], ["2", "1", "1960-08-01", "Chciał założyć zespół."]],
          hl=("date_joined", "invite_reason"), tag="Twój model pośredni")
    + lnk("N", "1")
    + dbt("myapp_group", ["id", "name"], [["1", "The Beatles"]])
    + "</div>",
    "Model pośredni Membership to tabela łącząca z dodatkowymi kolumnami (wyróżnione kolorem).",
)

# ------------------------------------------------------------------ 12. metody
PEOPLE = [["1", "Jan", "Kowalski"], ["2", "Anna", "Nowak"], ["3", "Piotr", "Zieliński"]]
FIG["scope"] = fig(
    two('<p class="k"><code>Person.objects.filter(…)</code>: menedżer, cała tabela</p>'
        + dbt("myapp_person", ["id", "first_name", "last_name"], PEOPLE, mod="all"),
        '<p class="k"><code>p.full_name</code>: metoda, jeden wiersz</p>'
        + dbt("myapp_person", ["id", "first_name", "last_name"], PEOPLE, rowhl=(0,), tag="→ Jan Kowalski")),
    "Menedżer działa na całej tabeli, a metoda modelu – na jednym obiekcie.",
)

FIG["save"] = fig(
    '<div class="sv"><div><pre class="svc"><code>def save(self, **kwargs):\n    do_something()\n<span data-o="sup">    super().save(**kwargs)</span>\n    do_something_else()</code></pre>'
    '<label class="sw"><input type="checkbox" id="sv-sup" checked><span class="tr" aria-hidden="true"></span><code>super().save()</code><small>wywołanie metody rodzica</small></label>'
    '<button type="button" class="btn" data-act="save">blog.save()</button></div><div>'
    + route([("do_something()", "Twój kod przed"), ("super().save()", "Zapis w bazie"), ("do_something_else()", "Twój kod po")], hl=1)
    + '<div class="dbt"><div class="dbh"><b>myapp_blog</b><span data-o="cnt">1 wiersz</span></div><div class="dbs"><table class="raw"><thead><tr><th>id</th><th>name</th></tr></thead>'
    '<tbody data-o="rows"><tr><td>1</td><td>Mój blog</td></tr></tbody></table></div></div>'
    '<p class="msg" data-o="msg" aria-live="polite">Kliknij blog.save(), a potem wyłącz super() i spróbuj jeszcze raz.</p></div></div>',
    "Nadpisane save(): twój kod otacza wywołanie metody klasy bazowej. Bez tego wywołania nic nie trafi do bazy.",
    play="sv",
)

# ------------------------------------------------------------------ 13–18. dziedziczenie
FIG["inherit"] = fig(
    '<div class="inh">'
    '<div class="icard tilt"><h5>1. Abstrakcyjne</h5>'
    + cls("CommonInfo", "abstract = True, bez tabeli", ab=True) + ARR + cls("Student")
    + '<p class="lbl">W bazie</p>'
    + dbt("app_student", ["id", "name", "age", "home_group"], [["1", "Ola", "20", "3B"]], hl=("name", "age"))
    + '</div><div class="icard tilt"><h5>2. Wielotabelowe</h5>'
    + cls("Place") + ARR + cls("Restaurant")
    + '<p class="lbl">W bazie</p>'
    + dbt("app_place", ["id", "name", "address"], [["12", "Bob's Cafe", "Polna 1"]])
    + dbt("app_restaurant", ["place_ptr_id", "serves_pizza"], [["12", "True"]], hl=("place_ptr_id",))
    + '</div><div class="icard tilt"><h5>3. Proxy</h5>'
    + cls("Person") + ARR + cls("MyPerson", "proxy = True", ab=True)
    + '<p class="lbl">W bazie</p>'
    + dbt("app_person", ["id", "first_name", "last_name"], [["1", "Jan", "Kowalski"]], tag="jedna, wspólna")
    + "</div></div>",
    "Trzy sposoby dziedziczenia i to, co każdy zostawia w bazie. Kolorem wyróżniono kolumny przejęte od rodzica albo łączące z nim.",
)

FIG["decide"] = tree_widget(
    "Czy rodzic ma mieć własną tabelę?",
    [("a", "Nie, to tylko wspólne pola", "Klasa abstrakcyjna<code>abstract = True</code>"),
     ("y", "Tak", ("Czy dziecko dodaje nowe pola?",
                   [("m", "Tak", "Wielotabelowe<code>class Restaurant(Place)</code>"),
                    ("p", "Nie, tylko zachowanie", "Proxy<code>proxy = True</code>")]))],
    "Odpowiedz na dwa pytania – tyle wystarczy, żeby wybrać sposób dziedziczenia.",
)

FIG["mti"] = fig(
    '<div class="row">'
    + dbt("myapp_place", ["id", "name", "address"], [["12", "Bob's Cafe", "Polna 1"], ["13", "Park Miejski", "Leśna 5"]], hl=("id",),
          attrs=[{"id": "pl12", "ref": "", "q": "Place.objects.get(id=12).restaurant", "r": "<Restaurant: Bob's Cafe>"},
                 {"id": "pl13", "ref": "", "q": "Place.objects.get(id=13).restaurant", "r": "Restaurant.DoesNotExist"}])
    + lnk("1", "0..1")
    + dbt("myapp_restaurant", ["place_ptr_id", "serves_hot_dogs", "serves_pizza"], [["12", "True", "False"]], hl=("place_ptr_id",),
          attrs=[{"id": "r12", "ref": "pl12", "q": "Restaurant.objects.get(pk=12).name", "r": "\"Bob's Cafe\"  # pole z tabeli Place"}])
    + "</div>" + console("Place.objects.get(id=12).restaurant", "<Restaurant: Bob's Cafe>"),
    "Kliknij miejsca 12 i 13. Dane restauracji leżą w dwóch tabelach spiętych kolumną place_ptr_id.",
    play="pick",
)

FIG["diamond"] = fig(
    diamond(cls("Piece", "id: AutoField"), cls("Article", "article_piece → Piece"), cls("Book", "book_piece → Piece"), cls("BookReview(Book, Article)")),
    "Wspólny przodek Piece; każdy rodzic łączy się z nim własnym polem parent_link.",
)

FIG["order"] = fig(
    diamond(cls("A", "x = CharField", ab=True), cls("B", "abstract", ab=True), cls("C", "x = IntegerField", ab=True), cls("D(B, C)"))
    + seq_strip("Django, najpierw w głąb", ["D", "B", "A", "C"], "A", "x = CharField")
    + seq_strip("Python MRO", ["D", "B", "C", "A"], "C", "x = IntegerField")
    + '<div class="row-btns c"><button type="button" class="btn" data-act="play">Pokaż wyszukiwanie</button></div>',
    "Ten sam romb, dwie kolejności. Django bierze pierwsze znalezione pole, więc D.x pochodzi z A (sprawdzone na Django 6.1.4).",
    play="seq",
)
