# Edycja wiki

Poprawki zgłaszamy przez GitHub. Zrób własną kopię repozytorium (fork), edytuj pliki na swoim komputerze i wyślij propozycję zmian (pull request, w skrócie PR) do [Slopinux/slopinux-wiki](https://github.com/Slopinux/slopinux-wiki). Do zmiany artykułu wystarczy repozytorium wiki i generator. Nie potrzebujesz kodu systemu ani prawa zapisu w organizacji Slopinux.

## Fork i lokalna kopia

1. Zaloguj się na GitHubie i otwórz [formularz tworzenia forka](https://github.com/Slopinux/slopinux-wiki/fork).
2. W polu **Owner** wybierz swoje konto. Zachowaj nazwę `slopinux-wiki` i kliknij **Create fork**.
3. Na swoim komputerze przygotuj Git, `make` i Pythona 3.10 lub nowszego. W terminalu przejdź do katalogu, w którym chcesz trzymać oba projekty. Zastąp `TWOJ_LOGIN` swoim loginem z GitHuba.

```sh
git clone https://github.com/Slopinux/slopwiki.git
git clone https://github.com/TWOJ_LOGIN/slopinux-wiki.git
cd slopinux-wiki
git remote add upstream https://github.com/Slopinux/slopinux-wiki.git
git switch -c poprawka-slopsh
```

`origin` wskazuje na Twój fork, a `upstream` na wspólne repozytorium wiki. Generator pobierasz tylko do podglądu. Jeśli masz go już w `../slopwiki/`, pomiń pierwsze polecenie.

## Edycja i podgląd

Otwórz w edytorze plik artykułu, np. `pages/slopsh.md`. Każda strona to jeden plik tekstowy UTF-8. Nazwa pliku bez `.md` jest identyfikatorem strony. Pierwszy wiersz zawiera tytuł. Jeśli dodajesz artykuł, umieść odsyłacz do niego w powiązanym tekście i wybierz dla niego grupę w `pages/menu.txt`.

Po zapisaniu zmian wykonaj w `slopinux-wiki/`:

```sh
make check
make
git status --short
```

Otwórz w przeglądarce `build/site/index.html`. Sprawdź zmieniony artykuł i przejdź po jego odsyłaczach. Jeśli kontrola zgłosi błąd, popraw źródło i powtórz oba polecenia `make`. Więcej szczegółów znajdziesz w sekcji [[#generowanie]].

## Commit i wysłanie zmian

Dodaj tylko pliki należące do poprawki. Poniżej przykład dla `pages/slopsh.md`. Zmień ścieżkę i opis stosownie do swojej poprawki. Przy nowej stronie dodaj też zmieniony plik menu oraz artykuł, z którego prowadzi odsyłacz.

```sh
git add -- pages/slopsh.md
git diff --cached
```

> Przejrzyj cały wynik przed zatwierdzeniem. Fork i PR są publiczne. Nie dołączaj haseł, tokenów, kluczy, prywatnych danych ani plików z `build/`. Jeśli przez pomyłkę dodasz plik, wycofaj go z listy zmian poleceniem `git restore --staged -- ścieżka`.

```sh
git commit -m "wiki: popraw przykład w artykule o slopsh"
git push -u origin poprawka-slopsh
```

## Pull request

1. Otwórz swój fork na GitHubie i kliknij **Compare & pull request**. Jeśli przycisk się nie pojawi, otwórz [porównanie zmian](https://github.com/Slopinux/slopinux-wiki/compare) i wybierz **compare across forks**.
2. Jako **base repository** ustaw `Slopinux/slopinux-wiki`, jako **base** wybierz `main`. Po stronie **head repository** wybierz `TWOJ_LOGIN/slopinux-wiki`, a w polu **compare** gałąź `poprawka-slopsh`.
3. Sprawdź listę plików i różnice. Podaj krótki tytuł, opisz powód zmiany, wynik `make check` i to, co udało Ci się sprawdzić w przeglądarce lub w systemie. Kliknij **Create pull request**.

Jeżeli recenzent poprosi o poprawki, nanieś je na tej samej gałęzi, ponownie sprawdź wynik, dodaj zmienione pliki i wykonaj kolejny `git commit` oraz `git push`. GitHub automatycznie uzupełni otwarty PR.

Po przyjęciu zmian kolejną poprawkę zacznij w katalogu `slopinux-wiki/` od aktualnego `main`. Wybierz dla niej nową nazwę gałęzi:

```sh
git switch main
git pull --ff-only upstream main
git switch -c kolejna-poprawka
```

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

Polecenia zakładają, że [generator slopwiki](https://github.com/Slopinux/slopwiki) znajduje się w `../slopwiki/`. W razie innej lokalizacji użyj `make check SLOPWIKI=/ścieżka/do/slopwiki.py` i `make SLOPWIKI=/ścieżka/do/slopwiki.py`. Nowe artykuły trafiają do indeksu. Kolejność i grupy menu ustawisz w `pages/menu.txt`.

`make check` sprawdza m.in. lokalne linki i identyfikatory sekcji oraz porównuje dwa niezależne wyniki. Nie wykonuje przykładów z artykułów i nie odpytuje zewnętrznych serwerów. Przed publikacją przejrzyj tabelę, bloki kodu i linki w przeglądarce. Poprawiaj pliki w `pages/`; przy następnym budowaniu zmiany w `build/site/` zostaną zastąpione.
