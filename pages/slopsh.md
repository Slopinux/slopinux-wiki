# slopsh

Powłoka Slopinuksa obsługuje skrypty, potoki tekstowe, przekierowania i sterowanie zadaniami. Znak zachęty w domyślnej sesji to `slopsh$`.

## Potoki

W konsoli gościa połącz dwa narzędzia z [[slopbox]]:

```sh
ls /bin | grep slop
```

Pierwsze polecenie wypisuje nazwy plików, a drugie wybiera wiersze zawierające `slop`.

## Historia

- Strzałki w górę i w dół przywołują wcześniejsze polecenia.
- `Ctrl-R` wyszukuje wpis po fragmencie tekstu.
- `Tab` uzupełnia bieżące słowo.
- `Ctrl-C` odrzuca wpisywane polecenie lub przerywa program na pierwszym planie.

## Koniec sesji

Aby wyłączyć maszynę wirtualną, użyj [[uruchamianie#wyłączanie|polecenia zamknięcia systemu]].
