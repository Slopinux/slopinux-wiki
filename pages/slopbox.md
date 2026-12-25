# slopbox

slopbox zawiera podstawowe narzędzia w jednym programie. W obrazie Slopinuksa nazwy takie jak `/bin/ls` są zwykle dowiązaniami do `slopbox`. Zestaw obsługiwanych opcji jest mniejszy niż w narzędziach GNU.

## Pomoc i wybór polecenia

```sh
readlink /bin/ls
slopbox --help
slopbox ls --help
ls -l /etc
```

Pierwsze polecenie powinno wypisać `slopbox`. `slopbox NAZWA` pozwala wywołać narzędzie również wtedy, gdy w danym obrazie nie zainstalowano odpowiedniego dowiązania. Używaj `--help` jako jedynego argumentu narzędzia. `df -h` wybiera czytelne jednostki, a `echo --help` wypisuje tekst `--help`.

## Pliki i katalogi

| Zadanie | Przykład |
|---|---|
| Bieżący katalog i ukryte pliki | `pwd`, `ls -a -l` |
| Metadane pliku lub cel dowiązania | `stat /bin/slopbox`, `readlink /bin/ls` |
| Nowy katalog i plik | `mkdir -p /tmp/proba`, `touch /tmp/proba/dane` |
| Kopia i zmiana nazwy | `cp /tmp/proba/dane /tmp/proba/kopia`, `mv /tmp/proba/kopia /tmp/proba/archiwum` |
| Zmiana trybu | `chmod 600 /tmp/proba/dane` |
| Wyszukanie plików | `find /etc/slop -name '*.conf' -type f` |

`cp` przyjmuje źródło i cel, opcjonalnie `-p`. Nie ma kopiowania rekursywnego. `chmod` przyjmuje tryb liczbowy, np. `755`. `find` obsługuje `-type f`, `-type d`, `-type l` i `-name`. Jeśli chcesz też zobaczyć dowiązania w `services/enabled`, pomiń `-type f`.

## Filtrowanie tekstu

```sh
grep -F -n 'exec = ' /etc/slop/services/available/*.conf
cut -d : -f 1 /etc/passwd
ls /bin | sort | head -n 5
```

`grep` wyszukuje stały tekst. Dla wzorca zawierającego znaki wyrażeń regularnych, np. kropkę, użyj `-F`. `grep -F '^root:'` szuka także dosłownego `^`. Do pobrania nazw użytkowników lepiej nadaje się `cut` jak wyżej.

| Polecenie | Wybrane opcje |
|---|---|
| `grep` | `-i` ignoruj wielkość liter, `-v` odwróć wybór, `-n` numery wierszy, `-c` liczba, `-l` nazwy plików, `-q` bez wypisywania |
| `cut` | `-d` separator, `-f` pola, `-b` bajty, `-c` pozycje, `-s` pomijaj wiersze bez separatora |
| `head`, `tail` | `-n N` wybiera początkowe lub końcowe N wierszy |
| `wc` | `-l` wiersze, `-w` słowa, `-c` bajty |
| `sort` | `-n` liczbowo, `-r` odwrotnie, `-u` bez powtórzeń |
| `uniq` | `-c` z liczbą wystąpień, `-d` tylko powtórzone, `-u` tylko unikatowe |
| `tee` | Wypisuje i zapisuje równocześnie; `-a` dopisuje do pliku |

`uniq` łączy tylko sąsiednie powtórzenia. Najpierw posortuj wiersze, żeby policzyć wszystkie wystąpienia:

```sh
printf 'kot\npies\nkot\n' | sort | uniq -c
```

```text
      2 kot
      1 pies
```

`sort -n` porównuje początkową liczbę dziesiętną, bez wykładnika. Dla ciągów zawierających znaki sterujące korzystaj z `printf` ze stałym formatem, np. `printf '%s\n' "$tekst"`.

## Procesy i miejsce na dysku

`ps -e` korzysta z `/proc` i pokazuje nazwę procesu z pola `comm`. Do kontroli zadań bieżącej powłoki przyda się [[slopsh#zadania|jobs]]. `kill -0 PID` sprawdza istnienie i uprawnienia bez wysyłania sygnału kończącego. Usługami zarządzaj przez [[slopinit|slopctl]], aby uwzględnić zasady restartu.

`df -h / /tmp` pokazuje zajętość systemów plików dla wskazanych ścieżek. W kolumnie nazwy widzisz ścieżkę podaną poleceniu. Do ustalenia rzeczywistych punktów montowania użyj `cat /proc/mounts`. `mount` oczekuje źródła i celu, nie wyświetla listy montowań i nie czyta `fstab`.

## Dane binarne

```sh
hexdump -C -n 16 /bin/slopbox
xxd -l 16 /bin/slopbox
printf 'abc' | base64
printf 'YWJj\n' | base64 -d
```

Pierwsze bajty ELF to `7f 45 4c 46`. `base64` koduje trzy bajty `abc` jako `YWJj`. Dekodowanie nie dodaje końcowego znaku nowego wiersza. Do wyszukiwania czytelnych fragmentów w pliku użyj `strings -n 8 PLIK`.

Źródła: [tabela obsługiwanych poleceń i opcji](https://github.com/Slopinux/slopinux/blob/1a2d7274/slopbox/main.c), `slopbox/grep.c`, `docs/slopbox/STATUS.md`, `docs/slopbox/TESTING.md`.
