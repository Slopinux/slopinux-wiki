# Architecture

Slopinux targets x86-64 Linux. Its original runtime binaries are static ELF executables that call the Linux kernel through their own syscall layer. Rust components are `#![no_std]` and call the same C libraries through hand-written FFI.

## Runtime boundary

[[sloplibc]] supplies startup code, syscall wrappers, allocation, strings, stdio, mathematics, time, identity, terminal and socket interfaces, a re-entrant resolver and timed TCP connect, `mmap`/`ioctl` for framebuffer and DRM access, and native pthread lifecycle with static TLS. Freestanding C programs link with original project objects. Rust components use only the selected toolchain’s `core`, `alloc` and `compiler_builtins` libraries and call the C libraries through `sloplibc/rust/ffi.rs`. There is no glibc, musl or dynamic loader.

Every runtime binary must pass the automated ELF audit: static x86-64 ELF, no interpreter or dynamic dependencies, and every linker-map input inside the project build tree. The optional R5/R6 Rust toolchain package has a separate package audit and never enters default images or base binaries. See [[sloplibc#elf-audit|the ELF audit]].

Startup code receives the process arguments, environment and auxiliary vector from Linux before handing control to C. The interfaces implemented so far are documented per function in [upstream status](https://github.com/Slopinux/sloplibc/blob/c35656f4124d2d432d6d7cbce50dc0d67e0a1be3/docs/sloplibc/STATUS.md).

## Boot paths

| Environment | Path to the first process |
|---|---|
| [[running|make run]] | QEMU passes `run-initramfs.cpio` to the kernel. The kernel unpacks the archive and runs `/init` |
| [[live|Live]] | OVMF runs `EFI/BOOT/BOOTX64.EFI`. SlopBoot loads the kernel and compressed initramfs. `/init` starts Live services |
| [[installation|Installer]] | SlopBoot loads the kernel and an initramfs with the installer, the packages and a template of the disk. `/init` is `slopinit`. Its two services ask on the screen and on the serial console, and `slopinstall` runs on the one where Enter is pressed first |
| First disk boot | The kernel mounts the second partition as ext4. `/init` is a script that asks on both consoles and starts `slopsetup`. This creates the accounts, puts `slopinit` in the place of `/init`, and executes it |
| Subsequent disk boots | `/init` is `slopinit`. Two `getty` services offer the login on the screen and on the serial console |

The EFI partition contains, among other things, `/vmlinuz` and `/slopboot.conf`. The kernel parameters of a disk name the second partition by its ID, so it does not matter on which controller the disk is: `root=PARTUUID=XXXXXXXX-02 rw rootfstype=ext4 rootwait init=/init`. Before `/lib` can be accessed, the kernel must be able to read the disk and mount ext4.

The Stage 6 test image is separate from the UEFI installer layout: `make stage6-root-image` creates an ext4 filesystem mounted as the whole virtual device `/dev/vda`. An installed disk has a partition table and the main system on its second partition. Do not change these paths in the kernel parameters.

## Boot flow

- QEMU loads the selected Linux kernel and the project’s initramfs.
- The kernel starts `/init`, which is [[slopinit]] in all images but a newly installed disk.
- PID 1 sets up its console and environment, mounts `/proc`, `/sys`, `/dev`, `/run` and `/tmp`, and starts enabled services in `after`/`requires` order.
- For the shell image, a `console = interactive` unit gives [[slopsh]] the console’s terminal as its stdin, stdout, stderr and controlling terminal. A unit may name an explicit `tty = ttyN|ttySN` console.
- PID 1 reaps children and orphans, handles signals, forwards service output to the journal daemon and coordinates shutdown or reboot. The kernel command-line word `slop.rescue` starts a root slopsh for account-database repair before normal units load.

`make run` and its alias `make run-slopsh` boot the journal, network drivers and static network configuration before an interactive root shell. `make run-test-slopinit` runs the service self-test. `make run-vga` shows the kernel’s VGA text console on `tty1`; `make run-vga-login` places `getty`/`login` on serial and VGA. The Stage 6 root boots from a writable ext4 disk on virtio and provides `getty`/`login`, account tools and a per-user service. `slophello` remains a first-boot regression fixture.

The Stage 10 media boot through UEFI instead: firmware starts SlopBoot from a FAT32 partition, and SlopBoot loads the kernel and, for both ISOs, the initramfs. Both run slopinit as PID 1: Live starts a session in RAM, and the installer starts `/etc/slop/install` on both consoles. The console where Enter is pressed first goes on as `slopinstall`, a [[slopsh]] script that writes the layout of the disk with `slopdisk` and installs the packages with [[spam]]. The first boot of that disk creates the accounts with `slopsetup`, which then puts slopinit in the place of `/init`. See [[building#media|the media targets]].

## Directory layout

| Path in the guest | Purpose |
|---|---|
| `/bin` | Base image programs and links to tools |
| `/etc/slop/services/available` | Definitions of all available services |
| `/etc/slop/services/enabled` | Links selecting autostart |
| `/etc/slop/slopnet` | [[slopnet|Interface configuration]] files |
| `/etc/passwd`, `/etc/group`, `/etc/shadow` | Account, group, and authentication databases |
| `/home`, `/root` | Home directories of regular users and root in images with accounts |
| `/run/slop` | Control and journal sockets, state of the current boot |
| `/var/log/slop` | Service and application journal |
| `/var/lib/spam` | State of the system [[spam]] scope once created |
| `/proc`, `/sys` | Process, hardware, and kernel data |
| `/dev`, `/tmp` | Devices and temporary storage |

Programs installed by SPAM go into the profile tree. Their presence in `PATH` does not require changing `/bin`. Only changes to an actually mounted persistent filesystem survive on disk.

## Shell and utilities

[[slopbox]] is one audited multi-call binary. `slopbox CMD ARGS...` and 44 command-name symlinks share one dispatcher; each command is a separate source file with success, usage and I/O-error tests. Filesystem, text, process, disk and kernel-log commands include `ls`, `cat`, `grep`, `find`, `sort`, `ps`, `kill`, `mount`, `umount`, `insmod`, `sleep` and `dmesg`, and since late December `xxd`, `hexdump`, `base64`, `cut` and `tee`. Several commands implement documented subsets rather than full POSIX behaviour.

[[slopsh]] is a freestanding C shell. The same parser and evaluator serve `-c`, script files and the prompt. It supports variables, concurrent text pipes, ordered redirections, globbing, `$(...)`, `&&`/`||`, `if`/`while`/`for`/`case`, functions, `local`, `cd`, here-documents, arithmetic, parameter operators, script options, traps and job control. Its editor provides history/search, completion, highlighting, suggestions, multiline editing and configurable prompts; Tab completion for `spam` asks `spam completion`. The shell documents its POSIX subset and deviations. See the [[slopsh|shell guide]] and the upstream [language reference](https://github.com/Slopinux/slopsh/blob/7247f422938b9b2bc5cf94018fb1dcaac7bf6fbd/docs/slopsh/README.md).

## Packages and versions

SPAM keeps several versions per package in each profile: the default user profile plus named user profiles and a system profile. Each generation contains a database, the default versions merged into `current/tree/`, and `current/aliases/`. Each exact-version alias has a tree containing that version and its dependency closure, so relative links into dependencies work through the alias. Name and SemVer series aliases point to exact entries. All are published through one pointer rename.

`versions NAME`, `current NAME`, `use NAME@SPEC`, `pin NAME[@SPEC]` and `unpin NAME` expose version policy. Installing a dependency leaves an existing default in place. A pinned version cannot be removed; ambiguous series removal is refused. Named/system profiles and automatic `~/.local/bin` integration are merged, and the system profile is on the login `PATH`. New generations use database format 4; format 3 is read and rewritten as format 4, and development formats 1/2 are refused with an explicit error.

SPAM also supports signed local, HTTP and HTTPS repositories with mirrors, publishing and key rotation, removal records, history/rollback/clean, outdated/upgrade, lockfiles, export/import, configuration files, `doctor`, `env shell`, completion, metapackages and `cache clean`. `spam build NAME` and `spam install --build NAME` build a signed recipe from a repository in an isolated sandbox, whose seccomp filter is mandatory. Recipes may fetch HTTPS sources with an explicit `--ca` file. Named groups are postponed and cross-compilation is not built. See [[spam]] and [[repositories]].

The live repositories are separate channels under `https://spam.piwo.ovh`. `core` has the programs of the base system, the C library, `slopcc` and `slopgfx` as binaries. `dev` has every release first, most of them also as recipes. `extra` has `slopfetch`, and `community` is empty. Packages are signed by an owner on their own computer. This is test infrastructure, not a production trust root. The [ISOs](https://slopinux.github.io/download/) are built from the packages in `core`: a lock file names the version and SHA-256 of each one, of the kernel and of the loader.

## Crypto and TLS

`slopcrypto` provides SHA-256/384/512, HMAC, PBKDF2-HMAC-SHA256, Ed25519, kernel randomness through `getrandom`, constant-time comparison, HKDF-SHA256, ChaCha20-Poly1305, AES-128-GCM, X25519, P-256 ECDH, ECDSA P-256/P-384 verification and RSA PKCS#1 v1.5/PSS verification. `sloptls` is an original `#![no_std]` Rust library with strict DER and X.509 parsing, RFC 5280 path validation, host-name checks, PEM trust-anchor files and a sans-I/O TLS 1.3 client supporting X25519/P-256, ChaCha20-Poly1305/AES-128-GCM, SNI and ALPN `http/1.1`. SPAM’s download library and HTTPS repositories use it.

Official vectors, independent cross-checks, RFC 8448 trace replays, OpenSSL loopback tests, generated-input fuzzing and UBSan trap builds exercise the code. The crypto and TLS stack has not had an independent security review and is not production-ready. TLS lacks revocation, session resumption/0-RTT, name constraints and policy processing; trust anchors come from a caller-supplied PEM file, and authenticity of packages and repositories comes from Ed25519 signatures rather than the transport. See [sloptls reference](https://github.com/Slopinux/sloptls/blob/0b6145bd19bc20c3aa56e690ad5f69169702a072/docs/sloptls/README.md) and [slopcrypto validation](https://github.com/Slopinux/slopcrypto/blob/45667fd1816335d63c99fb66c786d5599ee74d14/docs/slopcrypto/STATUS.md).

## Compiler

[[slopcc]] compiles a C17 subset for the x86-64 System V ABI. With `-c` it invokes `slopas` to produce an ELF object. `sloparc` builds deterministic archives and `slopld` links static executables. The command `cc` runs them to turn C files into a program. These tools build sloplibc, the C components and themselves.

GCC still builds the programs of the images and the first copy of the tools on the host. In the QEMU package test, SPAM starts with the self-built tools in `slopcc-bootstrap`, rebuilds `slopcc` from source and uses that package to build `slophello`. The compiler has its own repository, and the main one tests the components with a pinned `slopcc` release. It stays outside the base image. See the [[slopcc|compiler guide]] and [upstream compiler reference](https://github.com/Slopinux/slopcc/blob/480450ba1c9c3a34ff892018b6f168aa511accd6/docs/slopcc/README.md).

## Graphics

The kernel owns display drivers and the text console. Dedicated VGA images use the kernel’s `vgacon`; userspace never writes the legacy `0xB8000` text buffer. [[slopgfx]] opens fbdev (`/dev/fb0`), packs 32 bpp XRGB from the driver’s bitfields, maps the framebuffer with `mmap`, switches the active VT to `KD_GRAPHICS` while drawing and restores text on exit. It implements fills, rectangles, lines, bounded PNG, BMP and P6 PPM images and an original 5×7 ASCII bitmap font.

The experimental `slopgfx desktop` is a supervised compositor with up to six private clients: Counter, Palette, Bars, Text Fields, the SlopFiles browser, the SlopPad notes editor and a native slopsh PTY terminal. An Apps menu and a taskbar launch and restore windows. Clients receive sealed shared drawing buffers and private sockets, not framebuffer or input device descriptors. The compositor provides focus, damage tracking, resize, maximise, bounded close, scoped `slopui` automation and optional event-driven DRM/KMS page flips with explicit fbdev fallback. A 10-second drag benchmark reports composition and input latency. Host-only labs prototype a Wayland `wl_shm`/`xdg-shell` subset, an XCB subset and a local companion; there is no guest Wayland/X11 service or remote transport. An optional graphical login asks `login-verify`, a separate root-only program, to check the password. Only `gfx-initramfs` and the Live ISO include graphics drivers and `slopgfx`; default images remain text and serial. See [[slopgfx]] and the [upstream graphics reference](https://github.com/Slopinux/slopgfx/blob/71814503708a3e5350490b6cab425390d4de2bba/docs/slopgfx/README.md).

## Networking

[[slopnet]] uses rtnetlink for IPv4/IPv6 links, addresses and routes, applies per-interface boot configuration, and provides DHCPv4, DNS lookup, `ping`, timed TCP `connect` and `check`. DHCP removes its route, address and lease nameservers on expiry, NAK or normal stop (SIGTERM/SIGINT) and restores configured nameservers. Name lookup and timed TCP connections live in sloplibc for reuse by SPAM’s HTTP/HTTPS client. The default development boot and dedicated test images use a virtio card on QEMU user networking, with drivers selected for the booting kernel. No inbound ports are forwarded. See [[slopnet]] and the [upstream reference](https://github.com/Slopinux/slopnet/blob/abfb77f513dc3cd42e6456c09c1ab309935c8311/docs/slopnet/README.md).

## Services and logs

Service definitions live beneath `/etc/slop/services`. The service manager uses enabled-unit symlinks, orders startup using unit dependencies, resolves per-unit users and groups, and supports readiness notification, reload, required-unit failure handling and restart policies. The `slopctl` client connects to PID 1 over a root-only Unix socket to manage services or request shutdown. See [[slopinit]].

[[sloplog|sloplogd]] keeps a checksummed, rotated disk journal under `/var/log/slop/` with truncated-tail recovery and per-uid rate limiting. `sloplog` supports unit and ident filters, tail and follow. `/dev/log` ingestion uses kernel-provided credentials, and managed non-root unit records carry their resolved uid/gid. Trusted and untrusted records rotate in separate sets of files, so a flood from an ordinary user cannot push out login or system records. Kernel-log capture and structured priorities remain unimplemented. The Stage 6 two-boot suite proves journal persistence on ext4; an initramfs loses changes on reboot. The owner’s rule forbids heap allocation in PID 1, but slopinit still allocates in journal forwarding, default environment setup and unit loading; removing that is open work.

Sources: [upstream architecture](https://github.com/Slopinux/slopinux/blob/f672113e8cc1badd79f61d78aa80b19c1a06cee9/docs/ARCHITECTURE.md), [technical decisions](https://github.com/Slopinux/slopinux/blob/f672113e8cc1badd79f61d78aa80b19c1a06cee9/docs/DECISIONS.md), `scripts/stage10.py`, `scripts/make-disk-image.sh`, `scripts/make-slopinit-initramfs.sh`, and the component references linked above.
