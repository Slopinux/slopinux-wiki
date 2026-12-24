# slopbox

slopbox łączy podstawowe narzędzia w jednym programie. Nazwa, pod którą go wywołujesz, określa wykonywaną operację.

## Przykłady

W [[slopsh|powłoce gościa]] możesz sprawdzić zawartość katalogu głównego, wersję jądra i listę procesów:

```sh
ls /
cat /proc/version
ps
```

## Praca z tekstem

`head` i `tail` wybierają początek lub koniec pliku, `grep` filtruje wiersze, a `sort` porządkuje wynik. Narzędzia można łączyć w [[slopsh#potoki|potoki]].

```sh
ls /bin | sort | head -n 5
```
