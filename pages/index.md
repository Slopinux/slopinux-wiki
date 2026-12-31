# Slopinux

Slopinux is an experimental Linux distribution for x86-64. AI agents build its original userspace from scratch on top of the Linux kernel: the C library, PID 1, core utilities, shell, package manager, C compiler, networking and an experimental desktop.

## Current snapshot

This wiki describes the project at the December 31, 2026 snapshot: the main repository at [f672113e](https://github.com/Slopinux/slopinux/commit/f672113e8cc1badd79f61d78aa80b19c1a06cee9) and the `main` branch of each component repository on that day.

Stages 1–6 are complete. Stage 7 is deferred; the December 8 security audit findings ([#131–#143](https://github.com/Slopinux/slopinux/issues/131)) and policy issues #115–#119 are closed. Stage 8 is current: SPAM items #1–#13 and compiler items 14a–14n are merged, named groups and cross-compilation are postponed, and owner acceptance of 14k–14n remains open. Stage 9 networking is implemented and system-tested, with the owner’s completion declaration pending. Stage 10 has working disk, installer and Live media tested in QEMU. The first ISOs are published on the [download page](https://slopinux.github.io/download/) together with this version of the wiki, and you can also [[building#media|build the media]]. There is no stable release yet.

Every program and library has a [repository of its own](contributing#repositories) since December 29. On December 31 the programs were released again, all made with the same SDK 5, and the main repository builds the images from these releases. The [last completed CI run](https://github.com/Slopinux/slopinux/actions/runs/52959405780) on `main`, at dc63d5b2, passed; the snapshot adds only a document to it. The [[testing|testing guide]] covers the suites there and in the component repositories. This wiki update did not rerun OS tests.

## What runs today

Current x86-64 images boot in QEMU from an initramfs, the Stage 6 ext4 root or UEFI media. [[slopinit]] runs as PID 1; `slopctl` manages services, [[sloplog|sloplog]] queries the persistent journal, and [[slopbox]] provides 44 core utilities. `make run` (alias `make run-slopsh`) boots to [[slopsh]] with job control, editing, networking and DNS through QEMU NAT. The ext4 test root adds console login, [[slopuser|users]], `passwd` and persistence. A disk image, an installer ISO and a Live ISO start through the project’s SlopBoot loader. The Live ISO and a dedicated test image include the [[slopgfx|slopgfx desktop]].

Programs are also published as signed SPAM packages. The live `core` channel has the base programs, the C library, the [[slopcc|slopcc compiler]] and the [[slopgfx|desktop]] as binaries; `dev` has every release first, and most recipes. [[repositories|SPAM repositories]] and [[spam|package management]] cover installation, versions and verification.

## First boot

On a Linux **host**, prepare [[building#requirements|the tools and kernel]]. In the main [Slopinux repository](https://github.com/Slopinux/slopinux) directory, run:

```console
make check-env
make run
```

When you see `slopsh$`, you are already in the **guest**. Check `whoami`, `slopctl list`, and `slopnet check`. End the session with `slopctl poweroff`. This image runs in RAM and gives access to a root account without a password.

## Choose your path

| I want to… | Where to start |
|---|---|
| Try a ready ISO | the [download page](https://slopinux.github.io/download/), then [[live]] or [[installation]] |
| Build and boot the system | [[building]] and [[running]] |
| Run a desktop in QEMU or Live | [[slopgfx]] and [[live]] |
| Keep accounts and files across restarts | [[installation]] |
| Find the cause of an error | [[diagnostics]] |
| Use the shell and tools | [[slopsh]], [[scripts]], [[slopbox]], [[slopfetch]] |
| Manage services, users, networking or packages | [[slopinit]], [[sloplog]], [[slopuser]], [[slopnet]], [[spam]], [[repositories]] |
| Understand or change the system code | [[architecture]], [[contributing]], [[sloplibc]], [[slopcc]], [[testing]] |
| Improve this wiki | [[editing]] |

Use [[all|All pages and search]] to browse every article or search titles and full text.

## Project scope

The human owner defines scope and reviews results. AI agents implement from specifications and write the build scripts, tests and documentation. GCC, GNU binutils, Python and QEMU are development tools. Bootloaders are outside the userspace boundary, but the media use the project’s own SlopBoot.

Slopinux’s own code is MIT-licensed. Stage 5 completed the Unix shell and interactive editing; typed scripting, structured pipelines and structured `slopbox` output are Stage 11. SPAM and `sloptls` are written in Rust using the C [[sloplibc]] and `slopcrypto`; runtime rules permit the selected Rust toolchain’s `core`, `alloc` and `compiler_builtins` libraries, while an optional Rust toolchain package stays out of default images. The base image excludes the optional C compiler package. Full independent reviews of `passwd` and the cryptography are outstanding, and PID 1 still allocates despite the owner’s allocation-free rule.

## Sources and conventions

Paths such as `docs/`, `scripts/` and `config/` in articles refer to the main [Slopinux repository](https://github.com/Slopinux/slopinux). Links to source files are pinned to snapshot commits where practical. The installation guide targets an isolated virtual machine; privileged Slopinux tools should stay inside QEMU.

- [Upstream status and test evidence](https://github.com/Slopinux/slopinux/blob/f672113e8cc1badd79f61d78aa80b19c1a06cee9/docs/STATUS.md)
- [Project vision](https://github.com/Slopinux/slopinux/blob/f672113e8cc1badd79f61d78aa80b19c1a06cee9/docs/VISION.md)
- [Roadmap and acceptance criteria](https://github.com/Slopinux/slopinux/blob/f672113e8cc1badd79f61d78aa80b19c1a06cee9/docs/ROADMAP.md)
- [Decentralization plan](https://github.com/Slopinux/slopinux/blob/f672113e8cc1badd79f61d78aa80b19c1a06cee9/docs/DECENTRALIZATION.md)
