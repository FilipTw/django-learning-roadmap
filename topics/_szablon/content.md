# Widoki w Django: opracowanie po ludzku

Wstęp do pliku Markdown (widoczny na GitHubie i w pobranym pliku .md). Na stronie zastępuje go nagłówek z topic.toml.

[[TOC]]

## W 60 sekund

- **Krótki tytuł karty.** Pierwsza najważniejsza rzecz w jednym zdaniu.
- **Drugi tytuł.** Druga najważniejsza rzecz w jednym zdaniu.

## 1. Pierwszy rozdział

Zwykły akapit. **Pogrubienia** dostają na stronie zakreślacz.

> **Po ludzku:** porównanie z codziennego życia, które tłumaczy pojęcie.

> [!NOTE]
> Ramka „Warto wiedzieć”. Inne rodzaje: [!TIP], [!IMPORTANT], [!WARNING], [!CAUTION].

```python
def my_view(request):
    return HttpResponse("Cześć!")
```

| Kolumna | Opis |
|---|---|
| `a` | tabela Markdown; na telefonie zamienia się w karty |

Diagram Mermaid widoczny w pliku .md; na stronie zastępuje go rysunek FIG["przyklad"] z widgets.py:

```mermaid
%% fig:przyklad
flowchart LR
    A["Przeglądarka"] --> B["URL"] --> C["Widok"] --> D["Odpowiedź"]
```

## 2. Drugi rozdział

Przykład krok po kroku pojawia się tylko na stronie (znacznik poniżej). Tabela tuż pod znacznikiem jest wersją dla pliku .md i na stronie zostaje zastąpiona przez przykład:

<!-- play:kroki -->

| Krok | Co robisz | Wynik |
|---|---|---|
| 1 | wysyłasz żądanie | 200 OK |
| 2 | prosisz o brakujący obiekt | 404 |

## Ściąga

Rozdziały bez numeru (jak ten) należą do ostatniej części i nie mają numeru w marginesie.

## Słowniczek

<!-- glossary -->
