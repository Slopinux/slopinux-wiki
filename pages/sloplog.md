# Dziennik systemowy

`sloplogd` odbiera komunikaty od PID 1, programu logowania i aplikacji. `sloplog` odczytuje je przez gniazdo `/run/slop/logq.sock`. Wykonuj zapytania jako root wewnątrz Slopinuksa.

## Czytanie dziennika

```sh
slopctl status logger
sloplog -n 20
sloplog -u slopinit -n 5
sloplog -u login -f
```

Ostatnie polecenie śledzi zdarzenia logowania. Zakończ je przez `Ctrl-C`. W `make run` brak wpisów `login` jest normalny: obraz startuje bez uwierzytelniania. Aby zobaczyć działanie filtra, użyj [[slopinit#własna-usługa|jednostki próbnej]].

| Opcja | Działanie |
|---|---|
| `-n N` | Pokaż końcowe N rekordów |
| `-u NAZWA` | Filtruj po nazwie usługi, np. `network` |
| `-i IDENT` | Wybierz identyfikator nadawcy aplikacji z `/dev/log` |
| `-f` | Obserwuj nowe wpisy; bez podania liczby zacznij od ostatnich 10 |

Kod wyjścia `2` oznacza błąd składni, `1` błąd zapytania. Wpisy `devlog:…` zawierają dane o nadawcy. Nadanie komunikatowi identyfikatora `login` nie robi z niego zaufanego komunikatu programu logowania.

## Gdzie szukać komunikatu

- **Uruchamianie usług:** `sloplog -u slopinit` oraz `slopctl status NAZWA`. Samo wyjście programu filtruj przez `sloplog -u NAZWA`.
- **Konsola interaktywna:** wyjście usługi `console = interactive` trafia bezpośrednio do terminala. Przy `make run` osobny zapis portu szeregowego znajduje się na hoście w `build/logs/`.
- **Jądro:** w gościu użyj `dmesg` z odpowiednimi uprawnieniami. Demon nie zbiera bufora jądra.
- **Awaria demona:** sprawdź stan `logger`. PID 1 ma kolejkę do 64 KiB łącznie i do 16 KiB na nazwę usługi. Po zapełnieniu kolejki może odrzucać rekordy; po odzyskaniu połączenia raportuje straty.

## Pliki i rotacja

Katalog `/var/log/slop/` ma tryb `0700`. Plik `journal.log` zawiera rekordy z sumami kontrolnymi. Rekordy z `/dev/log` i usług zwykłych użytkowników trafiają do `untrusted/journal.log` z oddzielną rotacją. Do odczytu korzystaj z `sloplog`. Demon synchronizuje wpisy i potrafi odzyskać dziennik po urwaniu końcowego rekordu.

W obrazie dyskowym dziennik przetrwa ponowny rozruch. W `make run` przetrwa restart samej usługi `logger`, ale zniknie po zamknięciu maszyny.

## Konfiguracja

Plik `/etc/slop/sloplog.conf` w dostarczonym obrazie zawiera:

```ini
max_file_size = 1048576
keep_files = 4
rate = 100
burst = 200
```

| Klucz | Zakres i jednostka |
|---|---|
| `max_file_size` | 8192–67108864 bajtów na plik |
| `keep_files` | 1–64 plików łącznie, wliczając bieżące |
| `rate` | 1–1000000 odnowionych jednostek limitu na sekundę na UID |
| `burst` | 1–1000000 komunikatów w jednorazowej serii przy pełnym limicie |

Przy czterech plikach po dwa przypadają na każdą część dziennika. Dla niezaufanych wpisów przydział to połowa `keep_files` zaokrąglona w dół. Ustawienie `1` nie zostawia miejsca na tę część. Limit rozmiaru pojedynczego datagramu `/dev/log` wynosi 4 KiB.

Zachowaj kopię sprawnej konfiguracji. Po zmianie jako root wykonaj `slopctl restart logger`, sprawdź `slopctl status logger` i odczytaj nowe wpisy. `slopctl reload logger` dotyczy definicji usługi, a nie zawartości `sloplog.conf`.

Źródła: [ustawienia domyślne](https://github.com/Slopinux/slopinux/blob/1a2d7274/config/slop/sloplog.conf), [kod dziennika](https://github.com/Slopinux/slopinux/tree/1a2d7274/sloplog), `docs/ARCHITECTURE.md` §6.
