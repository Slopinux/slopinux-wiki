# Slopinux Wiki

Treść polskiej wiki Slopinuksa i jej motyw. Generator `slopwiki` znajduje się
w sąsiednim katalogu `../slopwiki/`. Wymagany jest Python 3.10+.

W katalogu `slopinux-wiki/` uruchom:

```sh
make
```

Otwórz `build/site/index.html` w przeglądarce. `make check` weryfikuje
odsyłacze i sprawdza, czy dwie kompilacje dają identyczne pliki.
Możesz też wywołać generator bezpośrednio: `../slopwiki/slopwiki.py`.
Jeśli znajduje się gdzie indziej, podaj `make SLOPWIKI=/ścieżka/do/slopwiki.py`.

- `pages/*.md` — artykuły, w tym strona główna `index.md` i [instrukcja edycji](pages/edycja.md).
- `pages/menu.txt` — układ menu.
- `theme/` — szablon, style, ikony, logo i ilustracja.
- `build/site/` — wygenerowana wiki, gotowa do skopiowania na serwer lub czytania offline.
