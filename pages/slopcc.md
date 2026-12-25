# slopcc

Zestaw narzędzi Slopinuksa umożliwia kompilowanie programów w C dla x86-64. Do zbudowania gotowego programu najłatwiej użyć sterownika `cc`, który uruchamia kompilator, asembler i linker z tej samej instalacji.

## Przygotowanie

Na **hoście** w katalogu projektu wykonaj:

```sh
make slopcc slopas
```

Sterownik znajduje się w `build/bin/cc`. Cel `slopas` dostarcza asembler potrzebny na etapie tworzenia pliku obiektowego. Użycie samego `cc` na hoście może wybrać systemowy kompilator. W przykładach dla hosta podawaj pełną ścieżkę względną `build/bin/cc`.

W **gościu** z odpowiednio skonfigurowanym [[repozytoria|repozytorium]] sprawdź `spam info slopcc`, a następnie `spam install slopcc`. Pakiet `slopcc` od wersji 0.1.1 zawiera sterownik `cc`. W gościu zastąp ścieżkę `build/bin/cc` poleceniem `cc`, a pliki zapisz w swoim katalogu roboczym.

## Pierwszy program

Po zbudowaniu narzędzi na hoście zapisz plik `build/hello.c`:

```c
#include <stdio.h>
int main(void)
{
    if (printf("Witaj, Slopinux!\n") < 0)
        return 1;
    return 0;
}
```

Skompiluj i uruchom program wypisujący komunikat:

```sh
build/bin/cc -O1 build/hello.c -o build/hello
build/hello
```

Oczekiwany wynik to `Witaj, Slopinux!`. Weryfikacja `readelf -d build/hello` powinna wykazać brak sekcji dynamicznej.

## Kompilacja osobna

```sh
build/bin/cc -c build/hello.c -o build/hello.o
build/bin/cc build/hello.o -o build/hello
```

`-c` kończy pracę po utworzeniu obiektu. Gdy linkujesz kilka plików, podaj najpierw obiekty, potem potrzebne archiwa `.a`. Sterownik sam dopisuje `start.o` i `libsloplibc.a`. Bez `-o` nazwą programu jest `a.out`.

| Narzędzie | Rola |
|---|---|
| `cc` | Dobiera nagłówki i bibliotekę oraz uruchamia pozostałe narzędzia |
| `slopcc` | Przetwarza i kompiluje kod C, udostępnia diagnostykę składni i typów |
| `slopas` | Tworzy obiekt z kodu asemblera |
| `sloparc` | Obsługuje archiwa obiektów |
| `slopld` | Łączy obiekty statycznie |

Sterownik obsługuje m.in. `-I`, `-D`, `-U`, `-O0`, `-O1` oraz wejścia `.c`, `.S`, `.o`, `.a`. Flagi `-O2`, `-g`, `-shared`, `-L` i `-l` spowodują błąd użycia.

## Diagnostyka

Do samego sprawdzenia składni wywołaj bezpośrednio kompilator z jawnym katalogiem nagłówków:

```sh
build/bin/slopcc -fsyntax-only -I build/include build/hello.c
```

- `cannot run …/slopas`: wykonaj `make slopcc slopas` z tym samym `BUILD`. Sprawdź obecność obu narzędzi w tym samym `bin/`.
- Brak `stdio.h`: przy bezpośrednim wywołaniu `slopcc` podaj `-I`. Sterownik `cc` znajduje własną instalację przez `/proc/self/exe`; przeniesienie samego pliku `cc` pomija resztę narzędzi i bibliotek.
- `undefined symbol`: sprawdź, czy do linkowania przekazano obiekt z definicją oraz czy funkcja występuje w [[sloplibc]]. Nazwa `/proc/self/fd/N` może oznaczać pośredni obiekt w pamięci. Następująca po błędzie uwaga `cc` wskazuje plik źródłowy.

Źródła: [podręcznik kompilatora, rozdziały 20–21](https://github.com/Slopinux/slopinux/blob/1a2d7274/docs/slopcc/README.md), `slopcc/ccmain.c`, `slopcc/rules.mk`. Test sterownika: `make slopcc-cc-test`.
