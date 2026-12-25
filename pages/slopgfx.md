# Pulpit slopgfx

slopgfx obsługuje wyświetlanie obrazu i proste okna w Slopinuksie. Do pierwszej próby wybierz obraz graficzny QEMU lub naciśnij `G` w menu [[live|Live]].

## Uruchamianie

Na hoście uruchom `make run-gfx QEMU_DISPLAY=gtk`. Otworzy się okno QEMU. Początkowe polecenia wpisuj w **terminalu, w którym działa make**, przy znaku zachęty gościa:

```sh
slopgfx info
slopgfx desktop terminal
```

`info` podaje rozdzielczość, liczbę bitów na piksel i rozmiar wiersza bufora. Po otwarciu okna terminala kliknij ekran QEMU i wpisz `id`. W sesji demonstracyjnej powłoka graficzna działa jako UID 65534 z `HOME=/`, `PATH=/bin` i `TERM=slopterm`. Powłoka szeregowa pozostaje sesją roota.

Pulpit wymaga aktywnej, wolnej konsoli `tty1`, dostępu roota do urządzeń, klawiatury i myszy evdev oraz `/dev/fb0` w formacie XRGB8888 o rozdzielczości od 640×480 do 4096×2160.

## Okna i skróty

Do skrótów pulpitu służy **lewy Alt**. Po zamknięciu ostatniego okna możesz otworzyć następne z menu Apps.

| Skrót | Działanie |
|---|---|
| `F1` | Otwórz Apps; wybierz pozycję strzałkami i Enter |
| `Alt-T` | Nowy terminal |
| `Alt-Tab` | Przejdź do następnego widocznego okna |
| `Alt-1` do `Alt-6` | Wybierz lub przywróć okno, ponownie naciśnij, aby je zminimalizować |
| `Alt-F9`, `Alt-F10` | Minimalizuj lub przełącz maksymalizację |
| `Alt-F4` | Zamknij aktywne okno |
| `Esc` | Zamknij otwarte menu, a poza nim zakończ pulpit |
| `F2` | Zakończ sesję graficzną i przełącz konsolę; w Live wróć do powłoki roota |

Przeciągaj pasek tytułu, aby przesunąć okno, lub biały dolny prawy narożnik, aby zmienić rozmiar. Limit sześciu okien obejmuje też zminimalizowane procesy. Jeśli nowy program się nie otwiera, zamknij nieużywane okno.

## Terminal i polskie znaki

`slopgfx desktop terminal terminal` otwiera dwie osobne sesje PTY. `exit` lub `Ctrl-D` na pustym wierszu zamyka bieżący terminal. `Shift-Page Up` i `Shift-Page Down` przeglądają do 256 wierszy historii ekranu. Pisanie wraca do bieżącego wyjścia.

Użyj prawego Alt z `a c e l n o s x z`, aby wpisać `ą ć ę ł ń ó ś ź ż`. Shift daje wielkie litery. Spróbuj `echo Łódź`. Znaki spoza obsługiwanego zestawu mogą wyglądać jak `?`. Terminal nie układa znaków dwukomórkowych.

## Aplikacje

- **SlopFiles** (`slopgfx desktop files`) zaczyna w `/`. Strzałki zmieniają zaznaczenie, Enter otwiera katalog, Backspace przechodzi wyżej, F5 odświeża. Program wyświetla metadane, nie podąża za dowiązaniami symbolicznymi. `partial` może oznaczać m.in. przekroczenie 512 wpisów.
- **SlopPad** (`slopgfx desktop pad`) otwiera pustą notatkę. `Ctrl-S` zapisuje nową kopię `/tmp/pad-PID-N.txt`; nazwę odczytasz w stopce. Limit to 128 wierszy po 64 komórki. Program nie otwiera ponownie zapisanej notatki i nie pyta o zapis przy zamykaniu. Kopie w `/tmp` znikną po restarcie.
- **Counter i Palette** (`slopgfx desktop counter palette`) pokazują dwa niezależne procesy. `slopgfx desktop bars` otwiera demonstrację kolorów.

## Obrazy

W obrazie `run-gfx` zakończ pulpit i wykonaj w konsoli szeregowej:

```sh
slopgfx image /etc/slop/test.ppm --fit --hold 5
slopgfx view /etc/slop/alpha.png --background 0000ff
```

`image` wyświetla obraz na określony czas. `view` otwiera jeden plik PNG, BMP lub PPM P6. W oknie QEMU użyj `F` do dopasowania, `1` do skali 1:1, `+` i `-` do zmiany skali, strzałek do przesuwania, `H` do ukrycia opisu oraz `Q` do wyjścia.

## Rozwiązywanie problemów

Brak `/dev/fb0` sprawdź poleceniami `slopctl status modules-gpu` i `dmesg` w obrazie graficznym. Przy problemach z urządzeniami porównaj `ls /dev/input` z wynikiem po ponownym uruchomieniu `make run-gfx`. `make run-vga` uruchamia inny obraz. Tryb `slopgfx desktop --kms` dodatkowo potrzebuje odpowiedniego urządzenia DRM; zacznij od zwykłego `desktop`.

Źródła: [podręcznik slopgfx](https://github.com/Slopinux/slopinux/blob/1a2d7274/docs/slopgfx/README.md) (Desktop, Terminal, SlopPad, SlopFiles), `config/slop/services-gfx/`, `config/slop/live/`.
