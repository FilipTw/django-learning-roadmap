# 🐍 Plan Nauki Django — od średniozaawansowanego do zaawansowanego

> **Tempo:** 6 godzin dziennie  
> **Łączny czas:** ~9–13 tygodni  
> **Cel:** samodzielne budowanie produkcyjnych aplikacji webowych w Django

---

## 📋 Zasady nauki

- Po każdym bloku tematycznym **budujesz małą apkę** — bez praktyki dokumentacja to strata czasu
- Django docs traktujesz jako **referencję**, nie kurs — uczysz się przez robienie
- Każdy dzień: ~2h teoria + ~4h kodowanie
- Używasz **wirtualnego środowiska** (`venv`) i **git** od pierwszego dnia

---

## 🟢 Faza 1 — Fundament (2–3 tygodnie)

> Bez tej fazy nic dalej nie działa. Nie skracaj jej.

### Models
- [ ] Typy pól (`CharField`, `IntegerField`, `DateTimeField`, `TextField`, itd.)
- [ ] Relacje: `ForeignKey`, `ManyToManyField`, `OneToOneField`
- [ ] Opcje `Meta` (ordering, verbose_name, unique_together)
- [ ] Metody modelu (`__str__`, `get_absolute_url`, własne metody)

### QuerySets
- [ ] `filter()`, `exclude()`, `get()`, `all()`
- [ ] `annotate()`, `aggregate()`
- [ ] `select_related()` i `prefetch_related()` — optymalizacja zapytań
- [ ] Łańcuchowanie QuerySetów

### Views & URL
- [ ] URLconfs — routing, parametry w URL (`<int:pk>`, `<slug:slug>`)
- [ ] View functions — request, response, redirect
- [ ] Skróty: `render()`, `get_object_or_404()`, `redirect()`

### Templates
- [ ] Składnia: zmienne, tagi (`{% if %}`, `{% for %}`), filtry
- [ ] Dziedziczenie: `{% extends %}`, `{% block %}`, `{% include %}`
- [ ] Kontekst szablonu

### Forms
- [ ] `Form` vs `ModelForm`
- [ ] Walidacja wbudowana i własna (`clean_<field>`, `clean()`)
- [ ] Obsługa błędów w szablonie

### Migracje
- [ ] `makemigrations`, `migrate`, `showmigrations`
- [ ] Squashing migracji
- [ ] Ręczne pisanie migracji (kiedy auto-detekcja nie wystarczy)

### 🏗️ Projekt po Fazie 1
**Blog z autoryzacją** — tworzenie/edycja/usuwanie postów, komentarze, strony statyczne

---

## 🟡 Faza 2 — Średniozaawansowany (3–4 tygodnie)

> Tutaj budujesz prawdziwe aplikacje. Większość komercyjnych projektów żyje w tej fazie.

### Class-Based Views (CBV)
- [ ] `ListView`, `DetailView`, `CreateView`, `UpdateView`, `DeleteView`
- [ ] Mixiny: `LoginRequiredMixin`, `PermissionRequiredMixin`, `UserPassesTestMixin`
- [ ] `get_queryset()`, `get_context_data()`, `form_valid()`

### Authentication
- [ ] Wbudowany system: logowanie, wylogowanie, rejestracja
- [ ] Dekoratory: `@login_required`, `@permission_required`
- [ ] Grupy i uprawnienia (`Permission`, `has_perm()`)
- [ ] Resetowanie hasła przez email

### Admin
- [ ] `list_display`, `list_filter`, `search_fields`
- [ ] `InlineModelAdmin` (TabularInline, StackedInline)
- [ ] Custom actions
- [ ] Nadpisywanie szablonów admina

### Middleware
- [ ] Jak działa pipeline żądania/odpowiedzi
- [ ] Wbudowane middleware (CSRF, Session, Security)
- [ ] Pisanie własnego middleware

### Static files & Media
- [ ] `STATIC_URL`, `STATICFILES_DIRS`, `collectstatic`
- [ ] Upload plików przez użytkownika (`MEDIA_ROOT`, `MEDIA_URL`)
- [ ] `ImageField`, `FileField`

### Caching
- [ ] Per-view cache (`@cache_page`)
- [ ] Per-template (`{% cache %}`)
- [ ] Low-level cache API
- [ ] Backend Redis

### Inne narzędzia
- [ ] **Sessions** — przechowywanie danych między żądaniami
- [ ] **Messages framework** — powiadomienia flash
- [ ] **Transactions** — `atomic()`, obsługa błędów bazy danych
- [ ] **Sending emails** — `send_mail()`, szablony emaili, backend SMTP

### 🏗️ Projekt po Fazie 2
**Sklep internetowy** — produkty, koszyk (sesje), zamówienia, panel admina, emaile potwierdzające

---

## 🔴 Faza 3 — Zaawansowany (4–6 tygodni)

> Produkcja, skalowalność, architektura.

### Zaawansowane QuerySets & SQL
- [ ] Raw SQL (`raw()`, `connection.cursor()`)
- [ ] Query Expressions (`F()`, `Q()`, `Value()`, `Case/When`)
- [ ] Conditional Expressions
- [ ] Database Functions (`Coalesce`, `Greatest`, `Now`, itd.)
- [ ] Agregacje zagnieżdżone

### Custom Managers & QuerySets
- [ ] Własny Manager — enkapsulacja logiki biznesowej
- [ ] Metody QuerySetu jako API modelu (`published()`, `active()`, itd.)

### Signals
- [ ] `post_save`, `pre_delete`, `m2m_changed`
- [ ] Kiedy używać sygnałów, a kiedy unikać
- [ ] `@receiver` dekorator

### Asynchroniczne zadania — Celery
- [ ] Instalacja i konfiguracja z Django + Redis/RabbitMQ
- [ ] Definiowanie tasków (`@shared_task`)
- [ ] Harmonogramowanie: `celery beat`
- [ ] Monitorowanie: Flower

### ASGI & Async Views
- [ ] Async view functions (`async def`)
- [ ] Django Channels — WebSockety
- [ ] Channel Layers (Redis)

### Custom Authentication
- [ ] Własny model użytkownika (`AbstractBaseUser`, `AbstractUser`)
- [ ] Custom authentication backend
- [ ] JWT (biblioteka `djangorestframework-simplejwt`)

### Django REST Framework (DRF)
- [ ] Serializers (`ModelSerializer`)
- [ ] APIView, `@api_view`
- [ ] ViewSets i Routers
- [ ] Permissions (`IsAuthenticated`, własne)
- [ ] Pagination, Filtering, Search

### Security
- [ ] CSRF — jak działa, jak testować
- [ ] Clickjacking — `X-Frame-Options`
- [ ] Content Security Policy (CSP)
- [ ] SQL Injection — jak ORM chroni i gdzie nie chroni
- [ ] Deployment checklist Django

### Testing
- [ ] `TestCase`, `Client` — testy widoków
- [ ] Factory Boy — generowanie danych testowych
- [ ] Mockowanie zewnętrznych serwisów (`unittest.mock`)
- [ ] Coverage (`coverage.py`)
- [ ] Testy integracyjne vs jednostkowe

### Deployment
- [ ] Gunicorn / Uvicorn jako serwer WSGI/ASGI
- [ ] Nginx jako reverse proxy
- [ ] Docker + docker-compose
- [ ] Zmienne środowiskowe — `python-decouple` / `.env`
- [ ] PostgreSQL w produkcji
- [ ] `collectstatic` w pipeline CI/CD

### 🏗️ Projekt po Fazie 3
**Platforma SaaS** — REST API (DRF), autentykacja JWT, zadania async (Celery), WebSockety (Channels), testy, deployment na VPS z Dockerem

---

## ⏱️ Harmonogram czasowy

| Faza | Zawartość | Czas (6h/dzień) |
|---|---|---|
| 🟢 Faza 1 | Fundament | 2–3 tygodnie |
| 🟡 Faza 2 | Średniozaawansowany | 3–4 tygodnie |
| 🔴 Faza 3 | Zaawansowany | 4–6 tygodni |
| **SUMA** | | **~9–13 tygodni** |

---

## ❌ Czego nie musisz się uczyć (na razie)

| Temat | Kiedy warto |
|---|---|
| GeoDjango | Tylko jeśli budujesz apki mapowe/GIS |
| Internationalization (i18n) | Przy wielojęzycznych projektach |
| Flatpages, Sitemaps, Syndication | Przy bardzo specyficznych potrzebach |
| Legacy databases | Przy integracji ze starymi systemami |

---

## 📚 Zasoby poza oficjalną dokumentacją

- [Django docs](https://docs.djangoproject.com/) — główna referencja
- [Django for Beginners / Professionals / APIs](https://wsvincent.com/) — książki Williama Vincenta
- [TestDriven.io](https://testdriven.io/) — praktyczne tutoriale (DRF, Celery, Docker)
- [Two Scoops of Django](https://www.feldroy.com/books/two-scoops-of-django-3-x) — best practices
- [Classy Class-Based Views](https://ccbv.co.uk/) — interaktywna referencja CBV

---

> 💡 **Złota zasada:** Dokumentacja Django jest świetna — ale jako *mapa*, nie jako *samouczek*.  
> Ucz się przez budowanie. Każdy nowy temat → nowa feature w projekcie.
