# Skrypty slopsh

Przykłady wykonuj w [[uruchamianie|sesji QEMU]]. W gościu używaj ścieżki `/bin/slopsh`. Skrypty napisane dla innych powłok mogą wymagać zmian w rozwijaniu zmiennych i opcjach narzędzi.

## Pierwszy skrypt

W nowej sesji `make run` zapisz poniższy plik. Cytowany ogranicznik `'EOF'` zachowuje znaki `$` w treści. Końcowe `EOF` wpisz bez spacji na początku wiersza.

```sh
cat > /tmp/konfiguracje.sl <<'EOF'
#!/bin/slopsh
set -u
set -o pipefail
katalog=${1:-/etc/slop}
if [ ! -d "$katalog" ]; then
    printf 'Brak katalogu: %s\n' "$katalog" >&2
    exit 2
fi
find "$katalog" -name '*.conf' | sort
EOF
slopsh /tmp/konfiguracje.sl
```

Na liście powinny znaleźć się m.in. `/etc/slop/sloplog.conf` i pliki usług. Wybierz inny katalog przez `slopsh /tmp/konfiguracje.sl /etc/slop/services/available`. Sprawdź ścieżkę błędu:

```sh
slopsh /tmp/konfiguracje.sl /nie-ma
echo $?
```

Oczekiwany status to `2`. `$?` sprawdź od razu, ponieważ kolejne polecenie go zmieni. Wywołanie przez `slopsh PLIK` nie wymaga bitu wykonywania pliku. Aby wywołać skrypt bezpośrednio, zachowaj pierwszy wiersz z `#!` i ustaw `chmod 700 /tmp/konfiguracje.sl`.

## Parametry i cytowanie

- `$0` to nazwa skryptu, `$1` pierwszy argument, `$#` liczba argumentów, `"$@"` wszystkie argumenty z zachowaniem ich granic.
- `${1:-wartość}` wybiera wartość zastępczą dla nieustawionego lub pustego parametru.
- Pojedyncze cudzysłowy zachowują dosłowny tekst. Podwójne pozwalają rozwinąć zmienne i `$(polecenie)`.
- slopsh nie dzieli wyniku `$x` według `IFS` i nie traktuje gwiazdki pochodzącej ze zmiennej jako wzorca nazw plików. Wzorzec wpisany bezpośrednio, np. `/bin/slop*`, podlega rozwinięciu. Używaj `find ... -name '*.conf'`, aby wzorzec otrzymał program `find`.

Przy `-c` pierwszy argument po tekście polecenia ustawia `$0`. Przykład wypisze `test: dwa slowa`:

```sh
slopsh -c 'printf "%s: %s\n" "$0" "$1"' test 'dwa slowa'
```

## Status potoku

```sh
false | cat
echo $?
set -o pipefail
false | cat
echo $?
set +o pipefail
```

Pierwszy wynik to `0`, drugi `1`. Z `pipefail` kodem potoku jest status ostatniego etapu, który się nie powiódł, albo `0` przy pełnym powodzeniu. Przy filtrowaniu pamiętaj, że `grep` sygnalizuje też brak dopasowań. Jeśli taki przypadek jest normalny, obsłuż go jawnie w `if`.

## Przekierowania

```sh
ls /bin /nie-ma > /tmp/lista 2> /tmp/bledy
cat /tmp/bledy
wc -l < /tmp/lista
ls /bin /nie-ma > /tmp/razem 2>&1
```

`>` zastępuje zawartość pliku, `>>` dopisuje. `2>&1` kopiuje bieżące skierowanie standardowego wyjścia, więc kolejność ma znaczenie. Gdy `2>&1` wystąpi przed `> /tmp/razem`, błędy nadal trafią na poprzednie wyjście. Powłoka obsługuje deskryptory od 0 do 9.

## Funkcje i pętle

```sh
pokaz() {
    local plik="$1"
    if [ -f "$plik" ]; then
        printf '%s: ' "$plik"
        wc -l < "$plik"
    fi
}
for plik in /etc/slop/services/available/*.conf; do
    pokaz "$plik"
done
```

`local` ogranicza czas życia wartości do wywołania funkcji. Użyj `return` do zakończenia funkcji i `exit` do zakończenia skryptu. Aby uruchomić zadanie w tle i odebrać jego wynik, użyj `sleep 1 &`, następnie `pid=$!` i `wait "$pid"`.

## Diagnostyka

`slopsh -x PLIK` wypisuje wykonywane polecenia na `stderr`, także rozwinięte argumenty. Nie włączaj śledzenia dla danych poufnych. `set -u` wykrywa nieustawione zmienne. `set -e` kończy skrypt po nieobsłużonym błędzie, z wyjątkami m.in. dla warunków `if` i `while`. Przed włączeniem sprawdź, które statusy są w danym skrypcie oczekiwane.

Zamiast odwrotnych apostrofów stosuj `$(...)`. Rozbudowane polecenie proste może mieć najwyżej 256 słów i przekierowań. Większe zbiory danych przekazuj przez wejście programu.

Źródła: [składnia slopsh](https://github.com/Slopinux/slopinux/blob/1a2d7274/docs/slopsh/README.md) (Syntax and execution, Shell options, Deviations from POSIX), [skrypt testowy](https://github.com/Slopinux/slopinux/blob/1a2d7274/tests/slopsh/posix.sl).
