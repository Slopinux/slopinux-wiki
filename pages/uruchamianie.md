# Uruchamianie w QEMU

Najkrótsza droga do powłoki to `make run` z katalogu Slopinuksa na hoście. QEMU ładuje jądro bezpośrednio i rozpakowuje system plików w RAM. Możesz powtarzać eksperymenty bez instalowania systemu na dysku.

## Warianty uruchomienia

| Cel na hoście | Gdzie wpisać polecenia | Co uruchamia |
|---|---|---|
| `make run` lub `make run-slopsh` | Terminal hosta, `ttyS0` | Powłoka roota i sieć virtio z NAT |
| `make run-login` | Terminal hosta | Konsola logowania z kontami testowymi |
| `make run-vga` | Okno QEMU, `tty1` | Powłoka na VGA; komunikaty jądra pozostają widoczne na porcie szeregowym |
| `make run-vga-login` | `tty1` i `ttyS0` | Dwa niezależne monity logowania |
| `make run-gfx` | Najpierw terminal hosta | Powłoka sterująca [[slopgfx|grafiką]] w oknie QEMU |

`make run-slophello` uruchamia minimalny program testowy. Po komunikacie `Slopinux slophello: boot ok` maszyna się wyłącza. Pozwala to odróżnić problem z rozruchem jądra od problemu z usługami.

## Pierwsza sesja

Po [[budowanie|przygotowaniu hosta]] wykonaj na nim `make run`. Wśród komunikatów oczekuj `slopinit: boot (pid 1)`, następnie `slopinit: boot complete (4 unit(s))` i `slopsh$`. Od tego miejsca wpisuj polecenia w gościu.

```sh
whoami
uname -r
slopctl list
slopnet check
```

`whoami` powinno wypisać `root`. Znak `$` jest częścią domyślnego monitu [[slopsh]] nawet dla UID 0. `uname -r` wskazuje wersję jądra uruchomionego przez QEMU.

| Jednostka | Zwykły stan po rozruchu | Znaczenie |
|---|---|---|
| `logger` | `running` | Działa [[sloplog|dziennik]] |
| `modules` | `exited` | Zakończyło się ładowanie modułów |
| `network` | `exited` | Zakończyło się ustawianie adresów, tras i DNS |
| `shell` | `running` | Otwarta jest konsola interaktywna |

Obie zakończone usługi to zadania jednorazowe. Sprawdź `slopctl status network`: przy powodzeniu pole `exit` ma wartość `0`. Sama obecność powłoki nie przesądza o wyniku konfiguracji [[slopnet|sieci]].

## Co zawiera obraz

Sprawdź `ls /bin`. W `make run` dostępne są m.in. [[slopbox]], `slopctl`, `sloplog` i `slopnet`. Do pracy z `spam`, `slopuser` lub `slopfetch` wybierz [[live|Live]] albo [[instalacja|obraz dyskowy]]. Zbudowanie dodatkowego programu w `build/bin/` na hoście nie kopiuje go automatycznie do gościa.

Każda sesja `make run` zaczyna się od archiwum `build/run-initramfs.cpio`. Pliki tworzone w gościu znikną po wyłączeniu, także gdy zapiszesz je w `/etc` lub `/home`. Na hoście pozostaje log konsoli w `build/logs/`. Unikaj wpisywania sekretów podczas prób.

## Akceleracja i ekran

Skrypt startowy korzysta z KVM, gdy test dostępności się powiedzie. W przeciwnym razie użyje wolniejszej emulacji TCG. Wybrany tryb widać w wierszu `run: accelerator:`. Aby porównać zachowanie bez KVM, uruchom na hoście `make run QEMU_ACCEL=tcg`.

Do wariantów z oknem można wybrać `QEMU_DISPLAY=gtk` albo `QEMU_DISPLAY=sdl`, o ile QEMU ma dany moduł. `QEMU_DISPLAY=none` ukrywa okno; przy powłoce wyłącznie na VGA nie da się wtedy wygodnie z niej korzystać.

## Wyłączanie

W konsoli roota wpisz `slopctl poweroff`. Poczekaj na `slopinit: powering off` i powrót do powłoki hosta. W `make run` komunikat `shell did not stop, sending SIGKILL` może wystąpić przy zwykłym zamykaniu: powłoka interaktywna ignoruje SIGTERM, a jednostka ma sekundę na zakończenie.

`exit` lub `Ctrl-D` na pustym wierszu zamyka samą powłokę. Jednostka `shell` ma `restart = always`, więc po chwili wróci monit. Awaryjne `Ctrl-A`, następnie `X` kończy QEMU w trybie `-nographic`. Przy podłączonym zapisywalnym dysku przerwanie maszyny grozi utratą danych.

Źródła: `Makefile` (cel `run`), `scripts/run-qemu.sh`, [tworzenie initramfs](https://github.com/Slopinux/slopinux/blob/1a2d7274/scripts/make-slopinit-initramfs.sh), [usługi obrazu deweloperskiego](https://github.com/Slopinux/slopinux/tree/1a2d7274/config/slop/services-run/available).
