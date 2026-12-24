# Uruchamianie

Po [[budowanie|zbudowaniu systemu]] możesz otworzyć konsolę szeregową w bieżącym terminalu lub osobne okno QEMU.

## Konsola szeregowa

```sh
make run
```

Domyślna ścieżka do jądra to `/boot/vmlinuz-linux-zen`. Inny obraz wskaż parametrem `KERNEL`, np. `make run KERNEL=/ścieżka/do/vmlinuz`. Potrzebne są też moduły dla tego jądra.

Po starcie [[slopinit]] uruchamia [[slopsh]] z uprawnieniami roota. W maszynie wirtualnej możesz sprawdzić nazwę jądra i listę usług:

```sh
uname -a
slopctl list
```

## Tryby graficzne

- `make run-vga` — powłoka na konsoli VGA.
- `make run-vga-login` — logowanie na konsoli VGA i szeregowej.
- `make run-gfx` — obraz z obsługą bufora ramki. W konsoli szeregowej wpisz `slopgfx desktop terminal`.

## Wyłączanie

W powłoce gościa wpisz `slopctl poweroff`. Samo `exit` kończy powłokę, którą menedżer usług może uruchomić ponownie.
