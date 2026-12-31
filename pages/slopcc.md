# slopcc
[[Alias:Compiler]]
[[Alias:C compiler]]

`slopcc` is Slopinux’s original C compiler, written from the C17 standard, the x86-64 System V ABI and the ELF specification. SPAM uses it to build packages from source inside QEMU. The toolchain includes the driver `cc`, the compiler `slopcc`, the assembler `slopas`, the archiver `sloparc` and the static linker `slopld`.

## Current state

As of December 31, 2026, all 14 compiler changes are merged and the compiler is developed in [its own repository](https://github.com/Slopinux/slopcc). Version 0.2.0 is in the channels `core` and `dev`. Upstream rates the compiler unit-tested. Owner acceptance remains open for UBSan instrumentation, optimisation, self-hosting and package delivery (14k–14n).

The compiler can rebuild itself. The GCC-built compiler builds a second copy, which then builds a third. The [roadmap](https://github.com/Slopinux/slopinux/blob/f672113e8cc1badd79f61d78aa80b19c1a06cee9/docs/ROADMAP.md) records byte-identical stage 2 and 3 outputs at both `-O0` and `-O1`. The self-hosting suites run in the compiler’s repository, where the [CI run for 480450ba](https://github.com/Slopinux/slopcc/actions/runs/52893692998), the released version 0.2.0, passed on December 31.

In QEMU, SPAM uses `slopcc-bootstrap` to compile `slopcc` from source, then builds, installs and runs `slophello` with the new toolchain. The packages are in the channels `core` and `dev` of the [[repositories|repositories]]. On the day of the 0.1.2 release, an ordinary user in QEMU upgraded to it, went back, and built it from its recipe with the same bytes for the tools, the library and `start.o`. Recipes of the other components build with it.

## Why an original compiler

SPAM work item #14 says packages should build from source on Slopinux without relying on a host compiler. The compiler is therefore part of the userspace boundary: it is original C code, not a port of GCC, Clang, TCC or another compiler, and it must build every Slopinux C component and then itself.

The owner fixed the scope on 2026-12-06 and 2026-12-07: a C17 subset large enough for Slopinux’s own sources, all C components in scope, the GCC constructs those sources already use (`__attribute__`, `__builtin_*`, `__int128`, a limited `__asm__`), original `slopas`/`slopld`/`sloparc` tools, basic optimisation with a measured gain, and self-hosting. The package is separate from the base image.

## Plan and sub-items

Each link leads to the merged change. The roadmap tracks acceptance separately.

| Item | Work | State |
|---|---|---|
| 14a | Lexer and preprocessor (`-E`), C17 phases 1–4 | [Merged · PR #108](https://github.com/Slopinux/slopinux/pull/108) |
| 14b | Parser, declarations/statements/expressions, syntax tree (`--dump-tree`) | [Merged · PR #112](https://github.com/Slopinux/slopinux/pull/112) |
| 14c | Semantic analysis, types, conversions, constant expressions, SysV layout | [Merged · PR #122](https://github.com/Slopinux/slopinux/pull/122) |
| 14d | Integer and pointer code generation, SysV scalar calling convention | [Merged · PR #185](https://github.com/Slopinux/slopinux/pull/185) |
| 14e | `float`, `double`, `long double` and conversions | [Merged · PR #188](https://github.com/Slopinux/slopinux/pull/188) |
| 14f | Variadic functions, aggregates by value, rest of the ABI, `__int128`, builtins and `__asm__` | [Merged · PR #211](https://github.com/Slopinux/slopinux/pull/211) |
| 14g | Assembler `slopas` for emitted code and sloplibc’s `.S` files | [Merged · PR #187](https://github.com/Slopinux/slopinux/pull/187) |
| 14h | Static linker `slopld` and archiver `sloparc` | [Merged · PR #186](https://github.com/Slopinux/slopinux/pull/186) |
| 14i | Build `libsloplibc.a` and `start.o` with the slop tools | [Merged · PR #212](https://github.com/Slopinux/slopinux/pull/212) |
| 14j | Build the other C components and selected tests with slopcc’s tools | [Merged · PR #217](https://github.com/Slopinux/slopinux/pull/217) |
| 14k | Trap-on-undefined-behaviour instrumentation | [Merged · PR #218](https://github.com/Slopinux/slopinux/pull/218) |
| 14l | Basic optimisation (`-O1`) with the owner’s measured-gain threshold | [Merged · PR #221](https://github.com/Slopinux/slopinux/pull/221) |
| 14m | Self-hosting: stage 2 and stage 3 byte-identical at both optimisation levels | [Merged · PR #227](https://github.com/Slopinux/slopinux/pull/227) |
| 14n | SPAM package and a recipe that builds a C program in QEMU | [Merged · PR #387](https://github.com/Slopinux/slopinux/pull/387) |

The optimiser works on a small three-address IR. Basic folding, dead-code elimination and register allocation are implemented; unsupported `-O` levels are rejected. The assembler writes ELF64 relocatable objects, and the linker produces static `ET_EXEC` outputs checked by the ELF audit.

## Using slopcc

On an [[installation|installed system]] with a network, install the package as `root`. It comes from `core`, which the system adds by itself. Then every user has `cc`:

```sh
spam update
spam install slopcc
```

```sh
cc hello.c -o hello
./hello
```

`cc` compiles C and `.S` files and links them with [[sloplibc]]. It accepts `-c`, `-o`, `-I`, `-D`, `-U`, `-O0`, `-O1`, `-Wall`, `-Wextra`, `-Werror` and `-w`, and refuses every other option.

A warning names a probable mistake, with the file and the line: `if (x = 5)`, a `printf` format that does not fit, or a variable that never got a value. The program is still built. `-Wall` finds more, such as a function without `return`. `-Werror` stops at a warning, and `-w` shows none. In the guest, place files in your working directory; on the host, `build/bin/cc` follows the same rules.

On the **host**, in the [`slopcc` repository](https://github.com/Slopinux/slopcc), build the tools with:

```sh
make slopcc slopas
```

The driver is `build/bin/cc`. Using bare `cc` on the host may select the system compiler; in host examples, pass the full relative path `build/bin/cc`. The package `slopcc` includes the driver `cc`.

### First program

Save this file as `build/hello.c`:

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

### Separate compilation

```sh
build/bin/cc -c build/hello.c -o build/hello.o
build/bin/cc build/hello.o -o build/hello
```

`-c` stops after creating the object and invokes `slopas`. When linking several files, list objects first, then the required `.a` archives. The driver adds `start.o` and `libsloplibc.a` itself. Without `-o`, the program name is `a.out`.

## Working on the compiler

Clone the [`slopcc` repository](https://github.com/Slopinux/slopcc) and run `make slopcc`. These examples assume its `build/bin` directory is on your `PATH` and `file.c` is a local input:

```sh
slopcc -E file.c
slopcc --dump-tree file.c
slopcc -fsyntax-only file.c
slopcc --dump-types file.c
slopcc -S file.c
slopcc --dump-ir file.c
slopcc -c -o file.o file.c
```

`-c` invokes the adjacent `slopas`. Link separately with `slopld`. Optimisation defaults to `-O0`; use `-O1` or `-O` for constant folding, dead-code elimination and register allocation.

- `make slopcc-selfhost` compares stages 2 and 3 at both optimisation levels.
- `make check`, `make run-tests` and `make release` run its suites and prepare the unsigned packages. Some suites need extra tools; see [its README](https://github.com/Slopinux/slopcc/blob/480450ba1c9c3a34ff892018b6f168aa511accd6/README.md).
- In the main repository, `make slopcc-components-test` and the last 12 suites of `make run-tests` check the other components as built by the pinned `slopcc` release. `make run-test-slopcc-package` runs the sandboxed package builds.

## Diagnostics

To check syntax only with the host compiler, invoke `slopcc` directly with an explicit header directory:

```sh
build/bin/slopcc -fsyntax-only -I build/include build/hello.c
```

- `cannot run …/slopas`: run `make slopcc slopas` with the same `BUILD`. Check that both tools are present in the same `bin/`.
- Missing `stdio.h`: pass `-I` when invoking `slopcc` directly. The `cc` driver finds its own installation through `/proc/self/exe`; moving only the `cc` file leaves out the other tools and libraries.
- `undefined symbol`: check whether an object containing the definition was passed to the linker, and whether the function exists in [[sloplibc]]. A `/proc/self/fd/N` name may indicate an intermediate in-memory object. The `cc` note following the error points to the source file.

## Limits and next step

- One open report concerns a [missing null check for `[static N]` parameters](https://github.com/Slopinux/slopinux/issues/482) in UBSan builds.
- The compiler supports thread-local storage and a subset of integer atomics. Variable-length arrays, complex types and unrestricted inline assembly remain outside its scope.
- `slopcc` has no default include directories; `cc` adds those of sloplibc, and build recipes pass include paths explicitly. `__DATE__` and `__TIME__` stay fixed for reproducible builds.
- GCC still builds the images’ programs, the initial toolchain, `malloc-debug`, `malloc-test`, `sandbox-probe` and the C portions of Rust tests.
- Since version 0.2.0 the C library is not in the package. It comes from the package [[sloplibc]], which SPAM installs with the compiler. A recipe written for an older `slopcc` that names `/deps/slopcc/lib` has to ask for `slopcc@<0.2.0`, or name `sloplibc` as a build package and use `/deps/sloplibc/lib`.

Sources: [compiler manual and handoff](https://github.com/Slopinux/slopcc/blob/480450ba1c9c3a34ff892018b6f168aa511accd6/docs/slopcc/README.md), [compiler sources](https://github.com/Slopinux/slopcc/tree/480450ba1c9c3a34ff892018b6f168aa511accd6/slopcc), [Stage 8 criteria](https://github.com/Slopinux/slopinux/blob/f672113e8cc1badd79f61d78aa80b19c1a06cee9/docs/ROADMAP.md), [driver test](https://github.com/Slopinux/slopinux/blob/f672113e8cc1badd79f61d78aa80b19c1a06cee9/Makefile).
