# Slopinux

Slopinux is an experimental Linux distribution for x86-64. AI builds its base userspace from scratch, including the C library, shell, and package manager.

## First boot

On a Linux **host**, prepare [[building#requirements|the tools and kernel]]. In the main [Slopinux repository](https://github.com/Slopinux/slopinux) directory, run:

```console
make check-env
make run
```

When you see `slopsh$`, you are already in the **guest**. Check `whoami`, `slopctl list`, and `slopnet check`. End the session with `slopctl poweroff`. This image runs in RAM and gives access to a root account without a password.

## Choosing an image

| I want to… | Where to start |
|---|---|
| Try the shell and networking | [[running|QEMU console]] — `make run` |
| Open a desktop with a terminal | [[slopgfx|Graphics]] — `make run-gfx` |
| Run the system from an ISO without installing | [[live]] — `make live-iso` |
| Keep accounts and files across restarts | [[installation|Installing to a virtual disk]] — `make iso` |
| Find the cause of an error | [[diagnostics]] — from building to login |

## Administration

- [[slopuser|Accounts and passwords]]: creating a user, locking an account, and checking databases.
- [[slopinit|Services]]: definitions, autostart, dependencies, and reloading. [[sloplog|Journal]]: filtering and rotation.
- [[slopnet|Network]]: interface configuration, routing, DHCP, and DNS.
- [[spam|Packages]]: profiles, versions, and rolling back changes. [[repositories|Repositories]]: trust, metadata, and searching.

## Using the system

[[slopsh]] covers command editing, history, and background jobs. In [[scripts]] you will find examples of redirection and error handling. [[slopbox]] includes a set of commands for working with files, text, and processes. [[slopfetch]] shows information about the current system.

## For developers

[[architecture]] walks from the boot loader to the first process and describes the directory layout. See also the [[sloplibc|C library]], [[slopcc|C compiler]], [[testing|test suites]], and [[editing|editing the wiki]].

As of December 25, 2026, the wiki describes [the system code at revision 1a2d7274](https://github.com/Slopinux/slopinux/tree/1a2d727409d21820f6753cc6bee67eb63fe8d572) with documentation updates through `bdd52d74`. The project is under development. The installation guide targets an isolated virtual machine. Paths `docs/`, `scripts/`, and `config/` in articles refer to the system repository.
