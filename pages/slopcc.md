# slopcc

The Slopinux toolchain lets you compile C programs for x86-64. To build a finished program, the easiest option is the `cc` driver, which invokes the compiler, assembler, and linker from the same installation.

## Preparation

On the **host**, in the project directory, run:

```sh
make slopcc slopas
```

The driver is `build/bin/cc`. The `slopas` target provides the assembler needed to create an object file. Using bare `cc` on the host may select the system compiler. In host examples, pass the full relative path `build/bin/cc`.

In the **guest**, with a properly configured [[repositories|repository]], check `spam info slopcc`, then run `spam install slopcc`. Version 0.1.1 of the `slopcc` package includes the `cc` driver. In the guest, replace `build/bin/cc` with `cc` and place files in your working directory.

## First program

After building the tools on the host, save this file as `build/hello.c`:

```c
#include <stdio.h>
int main(void)
{
    if (printf("Hello, Slopinux!\n") < 0)
        return 1;
    return 0;
}
```

Compile and run the program that prints a message:

```sh
build/bin/cc -O1 build/hello.c -o build/hello
build/hello
```

The expected output is `Hello, Slopinux!`. Running `readelf -d build/hello` should show no dynamic section.

## Separate compilation

```sh
build/bin/cc -c build/hello.c -o build/hello.o
build/bin/cc build/hello.o -o build/hello
```

`-c` stops after creating the object. When linking several files, list objects first, then the required `.a` archives. The driver adds `start.o` and `libsloplibc.a` itself. Without `-o`, the program name is `a.out`.

| Tool | Role |
|---|---|
| `cc` | Selects headers and the library, then runs the other tools |
| `slopcc` | Processes and compiles C code, providing syntax and type diagnostics |
| `slopas` | Creates an object from assembly code |
| `sloparc` | Handles object archives |
| `slopld` | Links objects statically |

The driver supports, among others, `-I`, `-D`, `-U`, `-O0`, `-O1`, and inputs `.c`, `.S`, `.o`, `.a`. Flags `-O2`, `-g`, `-shared`, `-L`, and `-l` cause a usage error.

## Diagnostics

To check syntax only, invoke the compiler directly with an explicit header directory:

```sh
build/bin/slopcc -fsyntax-only -I build/include build/hello.c
```

- `cannot run …/slopas`: run `make slopcc slopas` with the same `BUILD`. Check that both tools are present in the same `bin/`.
- Missing `stdio.h`: pass `-I` when invoking `slopcc` directly. The `cc` driver finds its own installation through `/proc/self/exe`; moving only the `cc` file leaves out the other tools and libraries.
- `undefined symbol`: check whether an object containing the definition was passed to the linker, and whether the function exists in [[sloplibc]]. A `/proc/self/fd/N` name may indicate an intermediate in-memory object. The `cc` note following the error points to the source file.

Sources: [compiler manual, chapters 20–21](https://github.com/Slopinux/slopinux/blob/1a2d7274/docs/slopcc/README.md), `slopcc/ccmain.c`, `slopcc/rules.mk`. Driver test: `make slopcc-cc-test`.
