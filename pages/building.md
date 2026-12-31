# Building Slopinux
[[Alias:Build and boot]]

Run all commands in this article as a regular **host** user. To start a console you need the sources of the main repository and the build tools. `make` downloads the released programs, the kernel and the rest.

[[#requirements]] · [[#sources]] · [[#kernel-and-modules]] · [[#building]] · [[#output-files]] · [[#media]] · [[#test-images]]

## Requirements

The following set corresponds to the `make check-env` validation and the tools used to build images. Individual `make` targets use different parts of the set.

| Purpose | Host tools |
|---|---|
| Building | Linux x86-64, Git, GCC with C17, GNU binutils, GNU make, Python 3, curl, cpio, e2fsprogs (`mke2fs`, `debugfs`), fakeroot, OpenSSL command-line tool, standard shell tools |
| Rust components | Stable `rustc` 1.96.0 or newer, matching `clippy-driver`, and `core`, `alloc`, `compiler_builtins` for `x86_64-unknown-linux-gnu` |
| Booting and tests | QEMU (`qemu-system-x86_64`), optionally GTK or SDL display support. The build downloads the kernel |
| Another kernel | Its matching module tree under `/usr/lib/modules/RELEASE` for the default boot, network and graphics images; Python 3.14’s `compression.zstd` for `.ko.zst` modules |
| ELF audit test | Host files `crt1.o`, `libgcc.a`, `libc.a` to build a control program with disallowed dependencies |
| UEFI images | Additionally Clang, `lld-link`, `dosfstools` (`mkfs.fat`), `mtools` (`mcopy`), `xorriso`; OVMF firmware to run in QEMU |
| Optional labs | Host Wayland/XCB libraries for the host-only graphics compatibility labs |

Version 1.96.0 is the lower bound checked by `scripts/check-env.sh`. Check `rustc --version` and `clippy-driver --version` from the same session. For example, Rust 1.100.1 with Clippy 0.1.100 passes this check. The project invokes `rustc` directly without Cargo.

`make check` runs as an ordinary account with at least one supplementary group; a root run is only for the project’s throwaway CI container. Never run it as root on a developer host. The first build needs network access: it downloads the released programs, the kernel, the sources of the same releases and the pinned `slopcc`, each checked by its SHA-256. They stay in `build/downloads/`.

## Sources

```console
git clone https://github.com/Slopinux/slopinux.git
cd slopinux
make check-env
```

Choose a directory without spaces or shell/Make special characters. The simplest choice for the whole path is letters, digits, `/`, `.`, `_`, and `-`. The `the path of the checkout` error appears before compilation starts.

Look for `check-env: OK` at the end. The `Required` section lists missing items as `MISSING` or `WRONG VERSION`. Missing `gdb`, `strace`, or `cppcheck` under `Optional` does not stop the check. The `passwd` permission test requires the regular user to belong to a group with a GID other than the primary one; check this with `id`.

### SlopBoot

Images `image`, `iso`, and `live-iso` additionally need the SlopBoot submodule. After changing the main repository revision, synchronize the submodule again. Preserve any local changes in its directory first.

```console
git submodule update --init -- slopboot
git submodule status slopboot
make slopboot
```

The result is `build/slopboot/BOOTX64.EFI`. The build compares the submodule `HEAD` with the revision recorded in the parent commit. A plain archive without Git metadata cannot pass this check. `make run` does not use SlopBoot.

## Kernel and modules

The images use Linux 7.4 from [Slopinux/kernel](https://github.com/Slopinux/kernel), and `make` downloads the release that `scripts/kernel.lock` names. It has the drivers built in. The `KERNEL` parameter names another **kernel image file**. Example for a host kernel at `/boot/vmlinuz-linux`:

```console
make run KERNEL=/boot/vmlinuz-linux
```

Pass the same value to later `make` invocations. `uname -r` on the host describes the currently running kernel, which after an update may differ from the file in `/boot`.

The `scripts/kernel-module.py` script reads the release from the selected image. It looks for its module tree under `/usr/lib/modules/` or `/lib/modules/`, reads `modules.dep` and `modules.builtin`, resolves dependencies, and extracts `.ko` files. Drivers built into the kernel are skipped. For `.ko.zst` modules you need Python with `compression.zstd` (3.14 or newer); xz and gzip modules use `lzma` and `gzip`. Network and graphics images fail to build if matching drivers are missing.

On the error `no modules.dep or modules.builtin`, compare the version in the message with directories in `/usr/lib/modules/`. Match the image and module pair. Renaming a directory will not change the drivers’ ABI.

## Building

```console
make
make run
```

`make` downloads every program of the images, checks its ELF file, and builds the test programs. `make run` prepares the development image by itself, so you can use the second command immediately. `make run-slopsh` is the default shell boot; `make run-test-slopinit` runs the service self-test. After a successful boot, continue with [[running#first-session|the first session]].

To work on one program, clone [its repository](contributing#repositories) and run `make` there: `make slopsh` in `slopsh`, for example. Create a separate output set with `BUILD=build/test`, and use the same `BUILD` for later steps. Only `build/` and its subdirectories are allowed.

Host and guest checks are described in [[testing]]:

```sh
make check
make run-tests
make slopsh-test
make slopsh-bench
```

`make check` runs the tests of the images and the tools, static analysis, Clippy, audits and reproducibility checks. `make run-tests` boots 34 QEMU suites, including slopinit variants, shell, VGA, graphics, login, ext4 persistence/crash/recovery, the SDK, UBSan builds and programs built by slopcc. The suites of one component are in its repository. `make slopsh-bench` is an optional host benchmark. Keep privileged Slopinux tools inside QEMU; the current images are for development and testing.

## Output files

| Default path | Contents |
|---|---|
| `build/bin/` | Programs and linker maps |
| `build/lib/`, `build/obj/` | Libraries and object files |
| `build/run-initramfs.cpio` | Filesystem for `make run` |
| `build/logs/`, `build/reports/` | Logs, reports, and [[testing|test]] results |
| `build/slopboot/BOOTX64.EFI` | SlopBoot UEFI loader |
| `build/slopinux-live.iso` | [[live|Live image]] |
| `build/slopinux.img`, `build/slopinux.iso` | [[installation|Initial disk and installer]] |

> `make clean` removes the output directory. Before cleaning, back up disks of machines whose data you want to keep. Rebuilding an image from code alone does not restore accounts or user files.

## Media

Stage 10 builds three kinds of UEFI media. SlopBoot, the project’s original bootloader, starts all of them. They have been tested only in QEMU with OVMF firmware. Turn Secure Boot off: the loader, its configuration and the initramfs are unsigned. The Live ISO and the installer are also on the [download page](https://slopinux.github.io/download/), built from the published packages.

| Command | Result |
|---|---|
| `make live-iso` | `build/slopinux-live.iso`, a session in RAM. Press `G` in the boot menu for the desktop or `T` for the text console. It gives local root access without a password. |
| `make iso` | `build/slopinux.iso`, a text installer with SPAM packages. It accepts only an empty virtio disk of at least 512 MiB with 512-byte sectors. |
| `make image` | `build/slopinux.img`, an installed disk that has the programs without packages. Its first boot creates a user and sets both passwords. |

Besides the normal build tools, this needs Clang, `lld-link`, dosfstools, mtools, `xorriso` and the OVMF firmware. Another kernel (`KERNEL=`) must have its boot and disk drivers built in, and the Live ISO then also needs the matching modules. `make run-tests-media` boots all three media and checks installation and persistence.

```console
git submodule update --init -- slopboot &&
    make live-iso &&
    qemu-system-x86_64 -m 1024 -bios /usr/share/edk2/x64/OVMF.4m.fd \
        -nic none -cdrom build/slopinux-live.iso
```

Pass `KERNEL=` and the path of your firmware where they differ. Never give the installer a host disk; run it in a virtual machine with a new, empty disk image. See [[live]] and [[installation]] for the walkthroughs.

## Test images

### Persistent test root

`make stage6-root-image` builds a reproducible 256 MiB ext4 root on virtio. `make run-test-stage6-system KERNEL=/path/to/vmlinuz` boots it twice to check console login, users, per-user services and journal persistence. `make run-test-stage6-crash` and `make run-test-userdb-recovery` check unclean shutdown and damaged or unsafe account files. Recovery relies on ext4 journal replay; Slopinux has no fsck. Its fixture passwords and salts are public test data; it is a test system, not a deployment recipe. See [[testing#data-persistence]].

### Graphics image

`make run-gfx QEMU_DISPLAY=gtk` boots the dedicated `gfx-initramfs`, which stages the kernel’s `bochs`, `i8042`, `atkbd`, `evdev` and `psmouse` drivers, mounts devpts and leaves a serial root shell. At that prompt run `slopgfx desktop`, `slopgfx desktop files pad` or `slopgfx desktop terminal`. Esc exits a session and F2 restores tty1. Default images do not load graphics modules or include `slopgfx`. `make run-test-gfx` is the headless QEMU integration suite; see [[slopgfx]].

## Troubleshooting

| Symptom | What to check |
|---|---|
| A required tool is missing | Run `make check-env` from the OS repository root to see missing tools, static runtime files, Rust libraries or test-user group setup. |
| QEMU cannot find the kernel | Check the path that you gave with `KERNEL=`, or the download without it. |
| A network or graphics image does not build with another kernel | Check `KERNEL=`, the module path under `/usr/lib/modules/RELEASE`, and Python’s `compression.zstd` for `.ko.zst` modules. See [[slopnet]] and [[slopgfx]]. |
| You need a shell prompt | Run `make run-slopsh`. It boots slopinit with an interactive slopsh unit on the serial console. Ctrl-C ends the foreground command while preserving the shell; Ctrl-Z stops it. Use `jobs`, `fg` and `bg` to manage jobs. |

More symptoms and diagnostics are in [[diagnostics]].

Sources: [dependency list](https://github.com/Slopinux/slopinux/blob/f672113e8cc1badd79f61d78aa80b19c1a06cee9/docs/DEPENDENCIES.md), [environment check](https://github.com/Slopinux/slopinux/blob/f672113e8cc1badd79f61d78aa80b19c1a06cee9/scripts/check-env.sh), [upstream build instructions](https://github.com/Slopinux/slopinux/blob/f672113e8cc1badd79f61d78aa80b19c1a06cee9/README.md), [build targets](https://github.com/Slopinux/slopinux/blob/f672113e8cc1badd79f61d78aa80b19c1a06cee9/Makefile), `scripts/toolchain.mk`, `scripts/kernel-module.py`, `scripts/make-disk-image.sh`, `scripts/stage10.py`.
