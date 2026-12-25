# Edycja wiki

Każda strona to jeden plik tekstowy UTF-8 w `slopinux-wiki/pages/`. Nazwa pliku bez `.md` jest identyfikatorem strony. Pierwszy wiersz zawiera tytuł.

## Zakres artykułu

Zacznij od zadania czytelnika. Określ, czy chodzi o hosta, konsolę szeregową gościa, terminal graficzny, Live czy system z dyskiem. Wskaż wymagane uprawnienia. Dla poleceń zmieniających stan dodaj kontrolę wyniku i sposób powrotu do poprzedniego stanu. Ostrzeżenie o utracie danych umieść przed poleceniem.

Przykłady sprawdzaj w obrazie, do którego się odnoszą. Dla zmiennych wyników, np. PID i czasów, podaj pola do porównania. Na końcu wskaż plik źródłowy, konfigurację lub test w repozytorium Slopinuksa. Opis funkcji planowanej oznacz jako plan. Przy zmianie wersji systemu sprawdź też powiązane artykuły.

## Nazwy plików

Używaj małych liter `a`–`z`, cyfr, `_` i `-`. Zacznij od litery lub cyfry. `index.md` jest stroną główną, `indeks.html` powstaje automatycznie. Wszystkie pliki `.md` trzymaj bezpośrednio w `pages/`. Tytuły i treść mogą zawierać polskie znaki.

## Przykładowa strona

```md
# Mój poradnik

Zacznij od [[budowanie|zbudowania systemu]].

## Pierwsze kroki

- Uruchom `make run`.
- Zobacz [[slopsh#historia]].
```

## Odsyłacze

`[[slopsh]]` wstawia tytuł strony: [[slopsh]]. Po pionowej kresce możesz podać inny tekst, np. `[[slopsh|powłoka]]`. Kliknij nagłówek sekcji, aby odczytać jej identyfikator z adresu.

Link do sekcji w tym samym pliku ma postać `[[#odsyłacze]]`. Na dole każdej strony pojawiają się automatycznie linki zwrotne.

Identyfikator sekcji powstaje z nagłówka zapisanego małymi literami. Odstępy i znaki interpunkcyjne zmieniają się w łączniki; powtórzenia dostają przyrostek `-2`, `-3` itd. Po zmianie nagłówka popraw również odsyłacze prowadzące do tej sekcji. Do adresów zewnętrznych używaj składni `[opis](https://example.org)`.

## Formatowanie

- Oddziel akapity pustym wierszem. Stosuj `## Sekcja` i `### Podsekcja` z tytułami w zwykłym tekście.
- Wyróżniaj terminy przez `**pogrubienie**`, a polecenia i ścieżki pojedynczymi grawisami. Nie zagnieżdżaj formatowania.
- Wiersze list zaczynaj od `- ` lub `1. `. Cytaty i ostrzeżenia od `> `.
- Tabele zaczynaj i kończ pionową kreską w każdym wierszu. Pierwszy wiersz jest nagłówkiem. Zachowaj tę samą liczbę kolumn.
- Bloki kodu otwieraj i zamykaj trzema grawisami. `console` dodaje znak zachęty przed każdym wierszem, więc do wyników i wielowierszowych poleceń użyj `text` lub `sh`.

## Generowanie

W katalogu `slopinux-wiki/` wykonaj:

```sh
make check
make
```

Polecenia zakładają, że generator znajduje się w `../slopwiki/`. W razie innej lokalizacji użyj `make SLOPWIKI=/ścieżka/do/slopwiki.py`. Otwórz `build/site/index.html`. Nowe strony trafiają do indeksu i menu. Kolejność oraz grupy zmienisz w `pages/menu.txt`.

`make check` sprawdza m.in. lokalne linki i identyfikatory sekcji oraz porównuje dwa niezależne wyniki. Nie wykonuje przykładów z artykułów i nie odpytuje zewnętrznych serwerów. Przed publikacją przejrzyj tabelę, bloki kodu i linki w przeglądarce. Poprawiaj pliki w `pages/`; przy następnym budowaniu zmiany w `build/site/` zostaną zastąpione.
