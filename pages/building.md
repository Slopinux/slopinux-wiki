# Building Slopinux

Run all commands in this article as a regular **host** user. To start a console you need the system sources, build tools, and an x86-64 kernel with its modules.

[[#requirements]] · [[#sources]] · [[#kernel-and-modules]] · [[#building]] · [[#output-files]]

## Requirements

The following set corresponds to the `make check-env` validation and the tools used to build images. Individual `make` targets use different parts of the set.

| Purpose | Host tools |
|---|---|
| Building | Linux x86-64, GCC with C17, GNU make, GNU binutils (`ld`, `ar`, `nm`, `objdump`, `readelf`), Git, Python 3 |
| Rust components | Stable `rustc` 1.96.0 or newer, matching `clippy-driver`, and `core`, `alloc`, `compiler_builtins` for `x86_64-unknown-linux-gnu` |
| Tests and disks | QEMU (`qemu-system-x86_64`), cpio, fakeroot, e2fsprogs (`mke2fs`, `debugfs`), OpenSSL for TLS tests, standard shell tools |
| ELF audit test | Host files `crt1.o`, `libgcc.a`, `libc.a` to build a control program with disallowed dependencies |
| UEFI images | Additionally Clang, `lld-link`, `mkfs.fat`, `mcopy`, and for ISO `xorriso`; OVMF firmware to run in QEMU |

Version 1.96.0 is the lower bound checked by `scripts/check-env.sh`. Check `rustc --version` and `clippy-driver --version` from the same session. For example, Rust 1.100.1 with Clippy 0.1.100 passes this check. The project invokes `rustc` directly.

## Sources

```console
git clone https://github.com/Slopinux/slopinux.git
cd slopinux
make check-env
```

Choose a directory without spaces or shell/Make special characters. The simplest choice for the whole path is letters, digits, `/`, `.`, `_`, and `-`. The `the path of the checkout` error appears before compilation starts.

Look for `check-env: OK` at the end. The `Required` section lists missing items as `MISSING` or `WRONG VERSION`. Missing `gdb`, `strace`, or `cppcheck` under `Optional` does not stop the check. The `passwd` permission test requires the regular user to belong to a group with a GID other than the primary one; check this with `id`. Do not run tests as root to bypass that condition.

### SlopBoot

Images `image`, `iso`, and `live-iso` additionally need the SlopBoot submodule. After changing the main repository revision, synchronize the submodule again. Preserve any local changes in its directory first.

```console
git submodule update --init -- slopboot
git submodule status slopboot
make slopboot
```

The result is `build/slopboot/BOOTX64.EFI`. The build compares the submodule `HEAD` with the revision recorded in the parent commit. A plain archive without Git metadata cannot pass this check. `make run` does not use SlopBoot.

## Kernel and modules

The default path is `/boot/vmlinuz-linux-zen`. The `KERNEL` parameter names the **kernel image file**. Example for a host kernel at `/boot/vmlinuz-linux`:

```console
make run KERNEL=/boot/vmlinuz-linux
```

Pass the same value to later `make` invocations. `uname -r` on the host describes the currently running kernel, which after an update may differ from the file in `/boot`.

The `scripts/kernel-module.py` script reads the release from the selected image. It looks for its module tree under `/usr/lib/modules/` or `/lib/modules/`, reads `modules.dep` and `modules.builtin`, resolves dependencies, and extracts `.ko` files. Drivers built into the kernel are skipped. For `.ko.zst` modules you need Python with `compression.zstd` (3.14 or newer).

On the error `no modules.dep or modules.builtin`, compare the version in the message with directories in `/usr/lib/modules/`. Match the image and module pair. Renaming a directory will not change the drivers' ABI.

## Building

```console
make
make run
```

`make` builds the default component set and checks their ELF files. `make run` builds the development image dependencies itself, so when working on the shell you can use the second command immediately. After a successful boot, continue with [[running#first-session|the first session]].

To work on one program, `make slopsh` is enough, for example. Create a separate output set with `make slopsh BUILD=build/test`. Use the same `BUILD` for later steps. Only `build/` and its subdirectories are allowed.

## Output files

| Default path | Contents |
|---|---|
| `build/bin/` | Programs and linker maps |
| `build/lib/`, `build/obj/` | Libraries and object files |
| `build/run-initramfs.cpio` | Filesystem for `make run` |
| `build/logs/`, `build/reports/` | Logs, reports, and [[testing|test]] results |
| `build/slopinux-live.iso` | [[live|Live image]] |
| `build/slopinux.img`, `build/slopinux.iso` | [[installation|Initial disk and installer]] |

> `make clean` removes the output directory. Before cleaning, back up disks of machines whose data you want to keep. Rebuilding an image from code alone does not restore accounts or user files.

Sources: [dependency list](https://github.com/Slopinux/slopinux/blob/1a2d7274/docs/DEPENDENCIES.md), [environment check](https://github.com/Slopinux/slopinux/blob/1a2d7274/scripts/check-env.sh), `scripts/toolchain.mk`, `scripts/kernel-module.py`, `stage10/rules.mk`.
