# slopfetch

`slopfetch` wyświetla informacje o uruchomionym systemie, korzystając z plików, zmiennych środowiska i wywołań jądra. Jest dostępny m.in. w [[live|Live]] i na [[instalacja|obrazie dyskowym]].

## Użycie

```sh
slopfetch
slopfetch --no-logo --no-color
slopfetch --version
```

`--no-logo` pomija grafikę tekstową. `--color` wymusza kolory ANSI także przy przekierowaniu, `--no-color` je wyłącza. Domyślnie kolor jest używany na terminalu, jeśli `NO_COLOR` nie ma niepustej wartości. Nieznana opcja zwraca kod 2.

## Interpretacja pól

| Pole | Źródło i znaczenie |
|---|---|
| `OS` | `PRETTY_NAME` lub `NAME` w `/etc/os-release` albo `/usr/lib/os-release`; w razie braku nazwa zastępcza |
| `Host`, `Kernel` | Nazwa maszyny i wydanie uruchomionego jądra według `uname` |
| `Uptime` | Czas od rozruchu według `/proc/uptime` |
| `Memory` | `MemTotal` i `MemAvailable` z `/proc/meminfo`, ewentualnie `MemFree` |
| `CPU` | Dane procesora z `/proc/cpuinfo`; w QEMU dotyczą modelu widocznego w gościu |
| `Disk` | Użycie systemu plików zawierającego `/`, obliczone przez `statfs` |
| `User`, `Shell` | Nazwa użytkownika z bazy dla UID, powłoka m.in. z `$SHELL` |
| `Terminal` | Wartość `$TERM` lub informacja o dostępności terminala |

`n/a` lub `unknown` może oznaczać brak pliku źródłowego albo niezrozumiały format. Bajty poza drukowalnym ASCII są zastępowane znakiem `?`. Jeśli nazwa wyświetla się z pytajnikami, porównaj wynik z `uname -n`.

## Dlaczego liczba pakietów różni się od spam list

Pole `Packages` liczy obiekty o nazwach odpowiadających sumom SHA-256 w `/var/lib/spam/store`, a w razie braku magazynu systemowego w `$HOME/.local/share/spam/store`. Magazyn może zawierać wiele wersji oraz zależności użyte jedynie do budowania. Usunięcie programu z profilu nie usuwa automatycznie obiektu.

Do ustalenia, co jest zainstalowane w konkretnym [[spam#zakres-i-profil|profilu]], użyj `spam list` i `spam list --system`. Do zgłoszenia błędu wystarczy zwykle `slopfetch --no-logo --no-color`; przed udostępnieniem usuń dane identyfikujące użytkownika i maszynę.

Źródła: [opis pól i ograniczeń slopfetch](https://github.com/Slopinux/slopinux/blob/1a2d7274/docs/slopfetch/README.md), `slopfetch/`.
