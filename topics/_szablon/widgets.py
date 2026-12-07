"""Rysunki i przykłady tematu. Klucze FIG = nazwy ze znaczników w content.md."""
from engine.figs import *  # noqa: F401,F403

FIG = {}

# rysunek w miejscu diagramu Mermaid  (%% fig:przyklad)
FIG["przyklad"] = fig(
    route([("przeglądarka", "wysyła żądanie"), ("urls.py", "dopasowuje adres"), ("views.py", "liczy odpowiedź"), ("HttpResponse", "wraca do przeglądarki")], hl=3),
    "Droga żądania przez Django.",
)

# przykład krok po kroku  (<!-- play:kroki -->), wbudowane zachowanie „steps”
FIG["kroki"] = steps_widget(
    "odpowiedzi", ["adres", "status"],
    [('GET /artykuly/1/', "Artykuł istnieje.", [["/artykuly/1/", "200", "new"]]),
     ('GET /artykuly/999/', "Brak artykułu: get_object_or_404 zwraca 404.", [["/artykuly/1/", "200", ""], ["/artykuly/999/", "404", "new"]])],
    "Przejdź dwa kroki i patrz na tabelę.",
    hl=("status",),
)
