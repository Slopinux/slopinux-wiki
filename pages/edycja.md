# Edycja wiki

Każda strona to jeden plik tekstowy UTF-8 w `slopinux-wiki/pages/`. Nazwa pliku bez `.md` jest identyfikatorem strony. Pierwszy wiersz zawiera tytuł.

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

## Generowanie

W katalogu `slopinux-wiki/` wykonaj:

```sh
make check
make
```

Otwórz `build/site/index.html`. Nowe strony trafiają do indeksu i menu. Kolejność oraz grupy zmienisz w `pages/menu.txt`.
