# Architektura

Slopinux używa jądra Linux dla x86-64. Podstawowe programy działające w przestrzeni użytkownika, od kodu startowego do menedżera pakietów, powstają w projekcie. Kompilatory hosta, QEMU i narzędzia tworzące obrazy pracują po stronie hosta.

## Drogi rozruchu

| Środowisko | Droga do pierwszego procesu |
|---|---|
| [[uruchamianie|make run]] | QEMU przekazuje jądru `run-initramfs.cpio`. Jądro rozpakowuje archiwum i uruchamia `/init` |
| [[live|Live]] | OVMF uruchamia `EFI/BOOT/BOOTX64.EFI`. SlopBoot ładuje jądro i skompresowany initramfs. `/init` uruchamia usługi Live |
| [[instalacja|Instalator]] | SlopBoot ładuje jądro i initramfs zawierający program instalacyjny oraz `disk.img`. Instalator działa jako PID 1 |
| Pierwszy start dysku | Jądro montuje `/dev/vda2` jako ext4. Program `/init` przygotowuje konta, zastępuje się `slopinit` i wykonuje go |
| Kolejne starty dysku | `/init` to już `slopinit`. Usługa `getty` zajmuje konsolę szeregową |

Na partycji EFI znajdują się m.in. `/vmlinuz` i `/slopboot.conf`. Dla obrazu dyskowego parametry jądra zawierają `root=/dev/vda2 rw rootfstype=ext4 rootwait init=/init`. Przed dostępem do katalogu `/lib` jądro musi umieć odczytać dysk i zamontować ext4.

### Obraz testowy Stage 6

`make stage6-root-image` tworzy osobny system plików ext4 do testów trwałości. Zawiera publiczne konta testowe i uruchamia się jako główny system plików całego wirtualnego urządzenia `/dev/vda`. Obraz instalacyjny UEFI ma tablicę partycji i główny system na `/dev/vda2`. Nie zamieniaj tych ścieżek w parametrach jądra.

## Od PID 1 do polecenia

1. [[slopinit]] przygotowuje m.in. `/proc`, `/sys`, `/dev`, `/run` i `/tmp`, odczytuje jednostki i wyznacza kolejność ich uruchomienia.
2. `logger` uruchamia [[sloplog|sloplogd]]. W obrazie deweloperskim `modules` ładuje sterowniki, `network` wykonuje `slopnet up`, a `shell` otwiera konsolę.
3. W obrazie logowania `getty` przygotowuje terminal, a `login` sprawdza [[slopuser|konto]], ustawia środowisko i uprawnienia, po czym wykonuje powłokę użytkownika.
4. Po wpisaniu `ls /` powłoka [[slopsh]] odnajduje `/bin/ls` na `PATH`. Dowiązanie prowadzi do [[slopbox]], który wybiera implementację według nazwy wywołania. Kod [[sloplibc]] pośredniczy między programem a jądrem.

## Układ katalogów

| Ścieżka w gościu | Przeznaczenie |
|---|---|
| `/bin` | Podstawowe programy obrazu i dowiązania do narzędzi |
| `/etc/slop/services/available` | Definicje wszystkich dostępnych usług |
| `/etc/slop/services/enabled` | Dowiązania wybierające autostart |
| `/etc/slop/slopnet` | Pliki [[slopnet|konfiguracji interfejsów]] |
| `/etc/passwd`, `/etc/group`, `/etc/shadow` | Bazy kont, grup i danych uwierzytelniania |
| `/home`, `/root` | Katalogi domowe zwykłych użytkowników i roota w obrazach z kontami |
| `/run/slop` | Gniazda sterowania i dziennika, stan bieżącego uruchomienia |
| `/var/log/slop` | Dziennik usług i aplikacji |
| `/var/lib/spam` | Stan systemowego zakresu [[spam]] po jego utworzeniu |
| `/proc`, `/sys` | Dane procesów, sprzętu i jądra |
| `/dev`, `/tmp` | Urządzenia i miejsce na dane tymczasowe |

Własne programy instalowane przez SPAM trafiają do drzewa profilu. Ich obecność w `PATH` nie wymaga zmiany `/bin`. Na dysku utrwalane są tylko zmiany w rzeczywiście zamontowanym trwałym systemie plików.

## Zależności i format programów

Podstawowe programy to statyczne pliki ELF x86-64. Kod C korzysta z własnej biblioteki i punktu wejścia. Komponenty w Rust, m.in. SPAM, korzystają z trybu `no_std` i interfejsu do sloplibc. Natywny zestaw narzędzi Rust jest osobnym, opcjonalnym pakietem. Nie wchodzi do domyślnych obrazów.

Sposób kontroli zależności opisuje [[sloplibc#audyt-elf|audyt ELF]]. Własny kompilator i jego narzędzia opisuje [[slopcc]]. SlopBoot to osobny program UEFI budowany w formacie PE.

Źródła: [architektura systemu, rozdziały 1–7](https://github.com/Slopinux/slopinux/blob/1a2d7274/docs/ARCHITECTURE.md), `scripts/stage10.py`, `scripts/make-stage6-root-image.sh`, `scripts/make-slopinit-initramfs.sh`.
