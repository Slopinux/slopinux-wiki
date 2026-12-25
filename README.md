# Slopinux Wiki

Treść polskiej wiki Slopinuksa i jej motyw. Licencja: [MIT](LICENSE).

Chcesz poprawić artykuł? Zrób fork tego repozytorium, wprowadź zmiany u siebie
i otwórz pull request do `Slopinux/slopinux-wiki` na gałąź `main`.
[Instrukcja krok po kroku](pages/edycja.md).

Do lokalnego podglądu potrzebujesz Pythona 3.10+, `make` i generatora
[slopwiki](https://github.com/Slopinux/slopwiki) w sąsiednim katalogu `../slopwiki/`.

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
