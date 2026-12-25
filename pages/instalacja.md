# Instalacja w maszynie wirtualnej

Poniższa procedura tworzy trwały system na jednym pustym dysku virtio w QEMU. Możesz też uruchomić [[#gotowy-obraz-dysku|kopię gotowego obrazu]] bez przechodzenia przez instalator.

[[#wymagania]] · [[#przygotowanie-obrazów]] · [[#uruchomienie-instalatora]] · [[#pierwszy-rozruch]] · [[#błędy-instalacji]]

> Instalator zapisuje cały dysk `/dev/vda`. Podłącz wyłącznie nowy plik obrazu. Nigdy nie przekazuj QEMU fizycznego urządzenia hosta. Osoba przy konsoli pierwszego startu ustawia oba hasła.

## Wymagania

- Host x86-64 z QEMU, OVMF i [[budowanie#wymagania|narzędziami do budowy obrazów]]. Użyj prywatnej konsoli. Secure Boot musi być wyłączony.
- Jądro z wbudowaną obsługą EFI stub, partycji DOS/MBR, virtio PCI i block, ext4, konsoli szeregowej, automatycznego montowania devtmpfs i initramfs gzip. Sterowniki potrzebne do montowania `/` muszą być dostępne przed odczytem tego systemu plików.
- Pusty dysk o pojemności **dokładnie 321 MiB** z sektorami logicznymi po 512 bajtów. Na partycję EFI przypada 64 MiB od przesunięcia 1 MiB, na ext4 pozostałe 256 MiB.

## Przygotowanie obrazów

Na **hoście**, w katalogu źródeł Slopinuksa, przygotuj [[budowanie#slopboot|submoduł SlopBoot]]. Wykonuj kolejne kroki w tej samej powłoce hosta. Po błędzie zatrzymaj się i usuń jego przyczynę.

```sh
make iso
vm=$(mktemp -d build/vm.XXXXXXXX) || exit 1
printf 'Katalog maszyny: %s\n' "$vm"
truncate -s 321M "$vm/disk.img"
```

Zapisz wypisaną ścieżkę. `make iso` tworzy `build/slopinux.img` i `build/slopinux.iso`. Utworzony osobno `$vm/disk.img` będzie dyskiem maszyny. **Nie zmieniaj rozmiaru używanego obrazu.** Na potrzeby kolejnej instalacji utwórz nowy katalog.

## Uruchomienie instalatora

Zdefiniuj funkcję w powłoce hosta. Jeśli na Twoim hoście plik firmware ma inną ścieżkę, dostosuj `-bios`. Przykład celowo nie udostępnia sieci.

```sh
boot() {
    qemu-system-x86_64 -m 1536 -bios /usr/share/edk2/x64/OVMF.4m.fd \
        -display none -serial stdio -monitor none -nic none \
        -drive "file=$vm/disk.img,format=raw,if=virtio" "$@"
}
boot -cdrom build/slopinux.iso -boot order=d,strict=on
```

1. Po starcie z ISO poczekaj na `Type INSTALL vda to confirm:`. Instalator wcześniej odczytuje cały dysk i sprawdza, czy zawiera same zera.
2. Sprawdź jeszcze raz ścieżkę dysku podaną QEMU. W konsoli instalatora wpisz dokładnie `INSTALL vda` i naciśnij Enter. Każda inna odpowiedź anuluje operację.
3. Poczekaj na `Installation verified. Remove ISO and boot the disk.` Instalator synchronizuje zapis, odczytuje dysk ponownie i porównuje go z obrazem. Maszyna wyłączy się.
4. W terminalu hosta wpisz samo `boot`. Bez argumentu `-cdrom` QEMU uruchomi dysk.

## Pierwszy rozruch

Po `Slopinux setup - new username:` wpisz nazwę użytkownika, np. `ola`. Dozwolone jest od 1 do 32 znaków. Pierwszy znak to `a`–`z`, kolejne mogą też być cyframi lub `_`.

Ustaw i potwierdź najpierw hasło użytkownika, potem hasło `root`. Użyj osobnych haseł przeznaczonych wyłącznie do tej maszyny. Konfigurator zastępuje `/init` programem `slopinit` i przekazuje mu sterowanie. Przy `Setup failed. Powering off; retry on next boot.` włącz tę samą maszynę ponownie. Jeżeli konto z UID 1000 już istnieje, etap wyboru nazwy zostanie pominięty.

### Sprawdzenie trwałości

Zaloguj się jako nowy użytkownik i wykonaj w gościu:

```sh
id
pwd
printf 'pierwszy start\n' > "$HOME/proba.txt"
exit
```

Zaloguj się jako root i wyłącz system przez `slopctl poweroff`. Na hoście ponownie wykonaj `boot`. Zaloguj się jako zwykły użytkownik i sprawdź `cat "$HOME/proba.txt"`. Wynik `pierwszy start` potwierdza, że ponownie otwarto ten sam dysk.

Po zamknięciu terminala hosta ustaw `vm` na wcześniej zapisany katalog i ponownie zdefiniuj funkcję `boot`. Przed `make clean` skopiuj plik wyłączonej maszyny w bezpieczne miejsce poza `build/`.

## Gotowy obraz dysku

Jeśli chcesz od razu przejść do konfiguracji kont, na hoście wykonaj poniższe polecenia **zamiast** przygotowania pustego dysku i rozruchu z ISO:

```sh
make image
vm=$(mktemp -d build/vm.XXXXXXXX) || exit 1
cp build/slopinux.img "$vm/disk.img"
```

Zdefiniuj funkcję z sekcji [[#uruchomienie-instalatora]] i uruchom samo `boot`. Nie pracuj bezpośrednio na `build/slopinux.img`: kolejne budowanie obrazu może go zastąpić.

## Błędy instalacji

| Objaw | Co sprawdzić |
|---|---|
| `Need a 321 MiB virtio disk with 512-byte sectors.` | Parametr `if=virtio`, rozmiar `336592896` bajtów, sektor 512 B |
| `Disk not blank or unreadable; refusing install.` | Utwórz osobny pusty obraz. Poprzedni może zawierać dane lub częściowy zapis |
| `Installation aborted.` | Zobacz wcześniejsze komunikaty. Sprawdź, czy `/dev/vda` jest dostępne i czy potwierdzenie było dokładne |
| Po instalacji wraca instalator | Uruchom `boot` bez parametrów ISO |
| Jądro czeka na `/dev/vda2` | Sprawdź układ dysków, sterowniki virtio, obsługę MBR i ext4 w jądrze |

Źródła: [instalator i konfigurator](https://github.com/Slopinux/slopinux/tree/1a2d7274/stage10), [tworzenie obrazu](https://github.com/Slopinux/slopinux/blob/1a2d7274/scripts/stage10.py), `scripts/tests/stage10-test.py`. Zobacz też [[slopuser|konta]] i [[testowanie|testy instalatora]].
