# slopsh

`/bin/slopsh` jest powłoką Slopinuksa. Uruchomiona w terminalu oferuje edycję poleceń, historię i sterowanie zadaniami. Z pliku lub przez `-c` wykonuje [[skrypty]].

[[#edycja-wiersza]] · [[#historia]] · [[#konfiguracja]] · [[#zadania]] · [[#potoki]]

## Edycja wiersza

Domyślny monit to `slopsh$ `. Po niezamkniętym cudzysłowie lub rozpoczęciu polecenia wielowierszowego pojawia się `> `. Dokończ polecenie albo użyj `Ctrl-C`, żeby wrócić do pustego wiersza.

| Klawisz | Działanie |
|---|---|
| `Ctrl-A`, `Ctrl-E` | Początek lub koniec bieżącego wiersza |
| `Ctrl-B`, `Ctrl-F` | Znak w lewo lub w prawo |
| `Ctrl-U`, `Ctrl-K` | Usuń tekst do początku lub końca wiersza |
| `Ctrl-P`, `Ctrl-N` | Poprzedni lub następny wpis historii |
| `Ctrl-R` | Wyszukaj w historii; ponów, aby przejść do starszego wyniku |
| `Tab` | Uzupełnij polecenie lub ścieżkę |
| `Ctrl-D` | Usuń znak pod kursorem; na pustym wierszu zakończ powłokę |

Po `Ctrl-R` wpisz fragment, np. `slopctl`. Enter kopiuje pasujące polecenie do edytora. Sprawdź treść przed wykonaniem. `Esc` lub `Ctrl-G` anuluje szukanie.

Na końcu wiersza szara podpowiedź wskazuje ostatnie polecenie o takim początku. Strzałka w prawo lub `Ctrl-F` przyjmuje widoczny fragment. Sam Enter wykonuje wyłącznie wpisany tekst.

`Tab` w pozycji polecenia przeszukuje `PATH`, a przy argumentach uzupełnia pliki i katalogi. Przy wielu dopasowaniach wstawia wspólny prefiks. Nazwy ukryte wymagają rozpoczęcia od kropki. W cudzysłowach, rozwinięciach i treści dokumentu osadzonego uzupełnianie nie działa. Dla prostego wywołania `spam` powłoka może poprosić program o propozycje przez `spam completion`.

## Historia

W pamięci mieści się 100 ostatnich poleceń. Wielowierszowe polecenie to jeden wpis. Puste polecenia i identyczne wpisy występujące bezpośrednio po sobie są pomijane.

```sh
set -o nolog
printf 'bez historii\n'
set +o nolog
```

Opcja `nolog` wstrzymuje dodawanie wpisów do historii powłoki. Nie wpływa na zapis portu szeregowego przez hosta ani na dziennik usług.

Plik `$HOME/.slopsh_history` przechowuje do 100 wpisów i 256 KiB. Wpisy oddziela bajt NUL. Powłoka sprawdza właściciela, tryb `0600`, typ pliku i liczbę dowiązań. `HOME` musi być ścieżką bezwzględną do własnego katalogu bez prawa zapisu dla grupy i innych. Przy niedostępnym zapisie historia w pamięci nadal działa.

## Konfiguracja

Na własnym koncie w [[instalacja|systemie z dyskiem]] utwórz `$HOME/.slopsh.conf`. Jeśli plik istnieje, zachowaj poprzednie ustawienia. Przykładowa zawartość:

```ini
highlight = on
suggestions = on
prompt = "{user}@{cwd} {mark} "
prompt_right = "{status} {duration}"
prompt_status = nonzero
prompt_duration = on
prompt_duration_min_ms = 1000
prompt_colors = auto
```

Uruchom `slopsh` w istniejącej sesji, aby sprawdzić konfigurację. `exit` wróci do poprzedniej powłoki. Token `{mark}` wyświetla `#` dla roota i `$` dla innych użytkowników. `{cwd}` skraca katalog domowy do `~`. Wywołaj `false`, by pokazać niezerowy status, oraz `sleep 2`, by sprawdzić czas. Przy zbyt małej szerokości terminala prawy monit znika.

Plik jest odczytywany raz przy starcie. Ma limit 4 KiB, musi być zwykłym plikiem bieżącego użytkownika z jednym dowiązaniem, bez zapisu dla grupy i innych. Błąd składni lub nieznany token powoduje powrót do wartości domyślnych. Poza cudzysłowem `#` rozpoczyna komentarz. Powłoka nie wykonuje zawartości `.slopsh.conf` ani automatycznie nie czyta `.profile`. Zmienna `PS1` nie ustawia monitu.

## Zadania

Wpisz `sleep 60`, naciśnij `Ctrl-Z`, a następnie `jobs -l`. Przy wstrzymanym zadaniu zobaczysz `Stopped (SIGTSTP)` i jego numer. Jeśli ma numer 1:

```sh
bg %1
jobs
fg %1
```

`bg` wznawia w tle, `fg` przywraca na pierwszy plan. `Ctrl-C` przerywa program na pierwszym planie. Numer po `%` pochodzi z `jobs`; to inna wartość niż PID podawany do `kill`. Sterowanie zadaniami wymaga terminala kontrolującego.

## Potoki

`ls /bin | grep -F slop | sort` przekazuje standardowe wyjście każdego programu na wejście następnego. `stderr` pozostaje na terminalu. Domyślnie status potoku jest statusem ostatniego polecenia. Zobacz [[skrypty#status-potoku|przykład z pipefail]] i [[slopbox|opcje narzędzi]].

Źródła: [podręcznik slopsh](https://github.com/Slopinux/slopinux/blob/1a2d7274/docs/slopsh/README.md) (Interactive editing and history, Background jobs), `config/slop/slopsh-root.conf`, `tests/slopsh/`.
