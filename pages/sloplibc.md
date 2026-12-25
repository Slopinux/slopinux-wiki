# sloplibc

sloplibc dostarcza kod startowy, funkcje biblioteki C i interfejs do jądra Linux x86-64. Publiczne nagłówki są w `sloplibc/include/`. Zanim przeniesiesz program, sprawdź w nich potrzebne deklaracje oraz opis zachowania użytych funkcji.

## Od startu do main

Po załadowaniu programu jądro przekazuje sterowanie do `_start`. Kod startowy odczytuje argumenty, środowisko i wektor pomocniczy, przygotowuje bibliotekę i wywołuje `main`. Powrót z `main` prowadzi przez zakończenie biblioteki, w tym opróżnianie strumieni. `_exit` kończy proces bez standardowej obsługi `exit`.

Do własnego programu dołączaj nagłówki publiczne, np. `<stdio.h>` i `<unistd.h>`. Sterownik [[slopcc|cc]] dobiera `start.o` i `libsloplibc.a`. Przy pracy w źródłach Slopinuksa korzystaj z istniejących reguł komponentu, aby pozostała dostępna mapa linkowania.

## Interfejsy

| Nagłówek | Przykładowe zastosowanie |
|---|---|
| `stdio.h` | Formatowanie `printf`, `snprintf`, operacje na strumieniach |
| `stdlib.h`, `string.h` | Pamięć dynamiczna, środowisko, porównywanie i kopiowanie danych |
| `unistd.h`, `fcntl.h` | Deskryptory, procesy, potoki, `execve` |
| `sys/wait.h`, `signal.h`, `poll.h` | Oczekiwanie na procesy i zdarzenia |
| `dirent.h`, `sys/stat.h` | Odczyt katalogów i metadanych |
| `pwd.h`, `grp.h`, `shadow.h` | Odczyt i walidacja baz kont |
| `slopconfig.h` | Wspólny parser konfiguracji `klucz = wartość` |
| `slopresolv.h` | Rozwiązywanie nazw i otwieranie połączeń TCP |

## Błędy wejścia i wyjścia

Surowe wywołanie systemowe przekazuje błąd jako ujemny numer. Publiczne funkcje `read` i `write` zwracają przy błędzie `-1` i ustawiają `errno`. Nie ponawiają automatycznie operacji po `EINTR`. Przy zapisie sprawdź również krótszy wynik dodatni. Poniższy fragment zwraca `0` po wysłaniu całego bufora albo `-1` przy błędzie:

```c
#include <errno.h>
#include <unistd.h>

int write_all(int fd, const char *buf, size_t left)
{
    while (left != 0) {
        ssize_t n = write(fd, buf, left);
        if (n < 0 && errno == EINTR)
            continue;
        if (n <= 0) {
            if (n == 0)
                errno = EIO;
            return -1;
        }
        buf += n;
        left -= (size_t)n;
    }
    return 0;
}
```

W przypadku deskryptora nieblokującego wywołujący musi zdecydować, jak obsłużyć `EAGAIN` i częściowy postęp. Do buforowania na poziomie strumienia stosuj funkcje `stdio` i sprawdzaj wynik opróżnienia oraz zamknięcia strumienia.

## Audyt ELF

Podczas budowy projektu GCC pracuje m.in. z `-ffreestanding`, `-fno-builtin` i `-nostdinc`. Linkowanie używa `-static -no-pie -nostdlib -nostartfiles -nodefaultlibs`. Kompilator wciąż może wygenerować np. wywołanie `memcpy` przy kopiowaniu dużej struktury.

Na hoście po `make slopsh` możesz obejrzeć program bez uruchamiania go:

```sh
readelf -h build/bin/slopsh
readelf -l build/bin/slopsh
readelf -d build/bin/slopsh
nm -u build/bin/slopsh
```

Oczekuj ELF64 dla x86-64, braku segmentów `INTERP` i `DYNAMIC`, braku sekcji dynamicznej oraz braku niezdefiniowanych symboli. To tylko część kontroli. `scripts/elf-audit.py` sprawdza także mapę linkowania i pochodzenie obiektów oraz funkcji pomocniczych. Statycznie dołączona obca biblioteka może nie pozostawić żadnego `DT_NEEDED`.

## Testy

Na hoście `make libc-test-run` uruchamia zestawy biblioteki, `make malloc-debug-run` bada przydział i zwalnianie pamięci, a `make run-test-libc` wykonuje testy w QEMU. Przy awarii wariantu UBSan sprawdź [[testowanie#pułapka-ubsan|sposób analizy pułapki]].

Źródła: [nagłówki publiczne](https://github.com/Slopinux/slopinux/tree/1a2d7274/sloplibc/include), `docs/sloplibc/STATUS.md`, `docs/ARCHITECTURE.md` §§4–6, `scripts/toolchain.mk`, [audyt ELF](https://github.com/Slopinux/slopinux/blob/1a2d7274/scripts/elf-audit.py).
