# Slopinux Live

Live to system uruchamiany z obrazu ISO do pamięci RAM. Zawiera tekstową konsolę roota, pulpit z terminalem, [[slopfetch]], [[slopuser]] i [[spam]]. Po wyłączeniu tracisz zmiany zapisane w pamięci.

> Każdy z dostępem do konsoli może uzyskać roota bez hasła. Do prób użyj prywatnej maszyny wirtualnej bez dysku. Live nie montuje automatycznie dysków, ale root może zapisywać na widocznych urządzeniach.

## Budowanie i start

Na hoście przygotuj [[budowanie#slopboot|SlopBoot]], narzędzia do obrazów UEFI oraz [[budowanie#jądro-i-moduły|moduły wybranego jądra]]. Poniższe polecenie zakłada, że OVMF znajduje się pod ścieżką używaną w projekcie. Jeśli host przechowuje firmware gdzie indziej, popraw argument `-bios`.

```sh
make live-iso
qemu-system-x86_64 -m 1024 -bios /usr/share/edk2/x64/OVMF.4m.fd \
    -nic none -cdrom build/slopinux-live.iso
```

Okno QEMU pokazuje menu SlopBoot. Klawisze działają po przekazaniu oknu fokusu.

| Klawisz | Działanie |
|---|---|
| `T`, `Enter` lub 8 sekund oczekiwania | Powłoka na `tty1` |
| `V` | Tryb tekstowy z pełniejszymi komunikatami jądra |
| `G` | [[slopgfx|Pulpit]] z terminalem działającym z UID 65534 |

## Pierwsze polecenia

W konsoli tekstowej uruchom `slopfetch`, `id`, `ls /bin` i `slopctl list`. W terminalu graficznym porównaj wynik `id` z wynikiem z `tty1`. Aby wrócić z pulpitu do konsoli roota, użyj `F2` lub `Esc`. System wyłącz przez `slopctl poweroff` w konsoli roota.

Przykład uruchamia QEMU bez karty sieciowej. Live nie konfiguruje sieci automatycznie. Obecność `slopnet` w `/bin` nie świadczy o załadowaniu sterownika karty. Jeśli potrzebujesz gotowego NAT i DNS, wybierz [[uruchamianie#pierwsza-sesja|make run]].

## Powrót do konsoli po wybraniu grafiki

Pulpit wymaga klawiatury, myszy zgłaszającej przesunięcia względne i bufora obrazu XRGB o głębi 32 bitów. Live czeka na urządzenia wejściowe do czterech sekund. Przy niepowodzeniu pozostaje w trybie tekstowym. Po podłączeniu urządzeń spróbuj na `tty1`:

```sh
slopgfx info
slopgfx desktop --live terminal
```

## UEFI i nośniki

Obsługiwane jest UEFI x86-64 z wyłączonym Secure Boot. Obraz zawiera partycję EFI; samo wypakowanie plików ISO na pendrive jej nie przeniesie. Projekt sprawdza rozruch w QEMU z OVMF. Start na fizycznym sprzęcie pozostaje eksperymentalny i wymaga m.in. odpowiednich sterowników klawiatury w jądrze.

Live nie zawiera instalatora. Do instalacji w QEMU służy osobny obraz `slopinux.iso` opisany w [[instalacja|przewodniku instalacji]].

Źródła: [skrypty sesji Live](https://github.com/Slopinux/slopinux/tree/1a2d7274/config/slop/live), `scripts/stage10.py`, `scripts/tests/live-iso-test.py`, `README.md` (Slopinux Live).
