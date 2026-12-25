# Budowanie Slopinuksa

Wszystkie polecenia w tym artykule wykonuj jako zwykły użytkownik **hosta**. Do uruchomienia konsoli potrzebujesz źródeł systemu, narzędzi kompilacji, jądra x86-64 i jego modułów.

[[#wymagania]] · [[#źródła]] · [[#jądro-i-moduły]] · [[#kompilacja]] · [[#pliki-wynikowe]]

## Wymagania

Poniższy zestaw odpowiada kontroli `make check-env` oraz narzędziom używanym przy tworzeniu obrazów. Poszczególne cele `make` korzystają z różnych części zestawu.

| Zastosowanie | Narzędzia na hoście |
|---|---|
| Kompilacja | Linux x86-64, GCC z C17, GNU make, GNU binutils (`ld`, `ar`, `nm`, `objdump`, `readelf`), Git, Python 3 |
| Komponenty w Rust | Stabilny `rustc` od 1.96.0, odpowiadający mu `clippy-driver` oraz `core`, `alloc`, `compiler_builtins` dla `x86_64-unknown-linux-gnu` |
| Testy i dyski | QEMU (`qemu-system-x86_64`), cpio, fakeroot, e2fsprogs (`mke2fs`, `debugfs`), OpenSSL do testów TLS, typowe narzędzia powłoki |
| Test audytu ELF | Pliki hosta `crt1.o`, `libgcc.a`, `libc.a` do zbudowania kontrolnego programu z niedozwolonymi zależnościami |
| Obrazy UEFI | Dodatkowo Clang, `lld-link`, `mkfs.fat`, `mcopy`, dla ISO `xorriso`, do uruchomienia w QEMU firmware OVMF |

Wersja 1.96.0 jest dolną granicą sprawdzaną przez `scripts/check-env.sh`. Sprawdź `rustc --version` i `clippy-driver --version` z tej samej sesji. Na przykład Rust 1.100.1 z Clippy 0.1.100 przechodzi tę kontrolę. Projekt wywołuje `rustc` bezpośrednio.

## Źródła

```console
git clone https://github.com/Slopinux/slopinux.git
cd slopinux
make check-env
```

Wybierz katalog bez spacji i znaków specjalnych powłoki lub Make. Dla całej ścieżki najprościej trzymać się liter, cyfr, `/`, `.`, `_` i `-`. Błąd dotyczący `the path of the checkout` występuje przed kompilacją.

Szukaj końcowego `check-env: OK`. Sekcja `Required` wymienia braki jako `MISSING` lub `WRONG VERSION`. Brak `gdb`, `strace` lub `cppcheck` w `Optional` nie przerywa sprawdzania. Test uprawnień `passwd` wymaga, by zwykły użytkownik należał też do grupy o GID innym niż podstawowy; sprawdź to przez `id`. Nie uruchamiaj testów jako root, żeby ominąć ten warunek.

### SlopBoot

Do obrazów `image`, `iso` i `live-iso` potrzebujesz dodatkowo submodułu SlopBoot. Po zmianie rewizji głównego repozytorium ponownie zsynchronizuj submoduł. Zachowaj wcześniej własne zmiany w jego katalogu.

```console
git submodule update --init -- slopboot
git submodule status slopboot
make slopboot
```

Wynikiem jest `build/slopboot/BOOTX64.EFI`. Budowanie porównuje `HEAD` submodułu z rewizją zapisaną w nadrzędnym commicie. Zwykłe archiwum bez metadanych Git nie pozwala na tę kontrolę. `make run` pomija SlopBoot.

## Jądro i moduły

Domyślna ścieżka to `/boot/vmlinuz-linux-zen`. Parametr `KERNEL` wskazuje **plik obrazu**. Przykład dla hosta z jądrem pod `/boot/vmlinuz-linux`:

```console
make run KERNEL=/boot/vmlinuz-linux
```

Do kolejnych wywołań `make` przekazuj tę samą wartość. `uname -r` na hoście opisuje obecnie działające jądro, które po aktualizacji może mieć inną wersję niż plik w `/boot`.

Skrypt `scripts/kernel-module.py` odczytuje wydanie z wybranego obrazu. Szuka jego drzewa pod `/usr/lib/modules/` lub `/lib/modules/`, odczytuje `modules.dep` i `modules.builtin`, rozwiązuje zależności i rozpakowuje pliki `.ko`. Sterowniki wbudowane w jądro pomija. Dla modułów `.ko.zst` potrzebny jest Python z `compression.zstd` (od 3.14).

Przy błędzie `no modules.dep or modules.builtin` porównaj wersję podaną w komunikacie z katalogami w `/usr/lib/modules/`. Dobierz pasującą parę obrazu i modułów. Zmiana nazwy katalogu nie zmieni ABI sterowników.

## Kompilacja

```console
make
make run
```

`make` buduje domyślny zestaw komponentów i sprawdza ich pliki ELF. `make run` sam zbuduje zależności obrazu deweloperskiego, więc przy pracy nad powłoką można od razu użyć drugiego polecenia. Po pomyślnym starcie przejdź do [[uruchamianie#pierwsza-sesja|pierwszej sesji]].

Do pracy nad pojedynczym programem wystarczy na przykład `make slopsh`. Oddzielny zestaw wyników utworzysz poleceniem `make slopsh BUILD=build/proba`. Używaj tego samego `BUILD` przy kolejnych krokach. Dozwolony jest tylko `build/` i jego podkatalogi.

## Pliki wynikowe

| Ścieżka domyślna | Zawartość |
|---|---|
| `build/bin/` | Programy i mapy linkowania |
| `build/lib/`, `build/obj/` | Biblioteki i pliki obiektowe |
| `build/run-initramfs.cpio` | System plików do `make run` |
| `build/logs/`, `build/reports/` | Logi, raporty i wyniki [[testowanie|testów]] |
| `build/slopinux-live.iso` | [[live|Obraz Live]] |
| `build/slopinux.img`, `build/slopinux.iso` | [[instalacja|Dysk początkowy i instalator]] |

> `make clean` usuwa katalog wynikowy. Przed czyszczeniem zabezpiecz osobno dyski maszyn, które mają zachować dane. Samo odtworzenie obrazu z kodu nie przywróci kont ani plików użytkowników.

Źródła: [lista zależności](https://github.com/Slopinux/slopinux/blob/1a2d7274/docs/DEPENDENCIES.md), [kontrola środowiska](https://github.com/Slopinux/slopinux/blob/1a2d7274/scripts/check-env.sh), `scripts/toolchain.mk`, `scripts/kernel-module.py`, `stage10/rules.mk`.
