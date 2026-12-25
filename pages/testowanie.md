# Testowanie

Polecenia poniżej uruchamiaj na hoście w katalogu źródeł Slopinuksa jako zwykły użytkownik. Do sprawdzenia samej wiki służy osobne [[edycja#generowanie|make check w katalogu dokumentacji]].

## Wybór zestawu

| Zmiana | Test na hoście | Próba w QEMU |
|---|---|---|
| Biblioteka C | `make libc-test-run` | `make run-test-libc` |
| Uruchamianie usług | `make slopinit-test-run` | `make run-test-slopinit` |
| Dziennik | `make sloplog-test` | `make run-test-stage6-system` |
| Narzędzia | `make slopbox-test` | `make run-test-slopinit` |
| Powłoka | `make slopsh-test` | `make run-test-slopsh` |
| Użytkownicy | `make slopuser-test-run` | `make run-test-login` |
| Grafika | `make slopgfx-test-run` | `make run-test-gfx` |
| Sieć | `make slopnet-test` | `make run-test-slopnet`, `make run-test-slopnet-dhcp` |
| Kompilator | `make slopcc-cc-test` | `make run-test-slopcc-package` |
| Nośniki UEFI | `make stage10-test` | `make run-test-live`, `make run-test-stage10` |

`make run-test` to krótki test rozruchu `slophello`. `make run-tests` uruchamia zbiorczy zestaw QEMU. Do osobnych celów Live i instalatora przygotuj [[budowanie#slopboot|SlopBoot]] oraz firmware OVMF. `make run-test-spam-core` sprawdza klienta SPAM i uruchomienie zainstalowanego programu jako zwykły użytkownik.

## Jak odtworzyć wynik

Na hoście zanotuj wersję źródeł, sprawdź środowisko i zacznij od najmniejszego zestawu obejmującego problem:

```sh
git rev-parse HEAD
make check-env
make slopsh-test
make run-test-slopsh
```

Jeśli używasz innego jądra, do ostatniego wywołania dodaj `KERNEL=/ścieżka/do/vmlinuz`. Możesz odseparować wyniki od normalnego budowania, dodając do poleceń `BUILD=build/proba`. Porównuj te same źródła i parametry. Przy badaniu wpływu akceleratora zmień tylko `QEMU_ACCEL=tcg` lub `QEMU_ACCEL=kvm`.

## Trwałość danych

`make run-test-stage6-system` uruchamia system z dyskiem dwa razy. Podczas pierwszej sesji tworzy konto i zapisuje znaczniki. W kolejnej kontroluje logowanie, zmianę hasła i dostępność wpisu dziennika z wcześniejszego rozruchu.

`make run-test-stage6-crash` sprawdza zapis dziennika przy wymuszonym przerwaniu maszyny. `make run-test-userdb-recovery` bada uszkodzenia baz kont oraz tryb ratunkowy. Używaj dedykowanych obrazów testowych. Do sprawdzenia rzeczywistej ścieżki przez instalator UEFI służy `make run-test-stage10`.

## Pełniejsza kontrola

`make check` obejmuje m.in. testy programów, audyt ELF, analizę statyczną, kontrolę obrazów i powtarzalność. `make analyze` uruchamia analizę statyczną, a `make repro-check` porównuje wyniki przebudowania. `make slopcc-components-test` obejmuje osobny zestaw kompilacji komponentów własnymi narzędziami. Pełne zestawy mogą trwać znacznie dłużej niż test pojedynczego programu.

## Raporty

Szukaj ścieżki wypisanej po `report:` lub `log:`. Przy domyślnym `BUILD` sprawdź `build/reports/` i `build/logs/`. Wiersz `qemu-timing:` zawiera tryb akceleracji, czas i limit. Przekroczenie limitu wymaga sprawdzenia ostatniego wykonanego kroku. Porównaj konsolę z działającym rozruchem w tym samym trybie.

### Pułapka UBSan

Warianty UBSan używają instrukcji pułapki bez dołączania zewnętrznej biblioteki diagnostycznej. `SIGILL` może być skutkiem wykrycia niezdefiniowanego zachowania. Zachowaj dokładną wersję badanego pliku i adres instrukcji. W wyniku `objdump -d PLIK` odszukaj ten adres oraz poprzedzające instrukcje. Nie każdy `SIGILL` pochodzi z UBSan.

Źródła: [wykaz zestawów testowych](https://github.com/Slopinux/slopinux/blob/1a2d7274/docs/TESTING.md), pliki `docs/*/TESTING.md`, `Makefile`, reguły `*/rules.mk` i `.github/workflows/ci.yml`.
