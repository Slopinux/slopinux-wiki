# Contributing and repositories

Humans set direction, file issues and review changes. AI agents implement the code, tests and documentation. The upstream agent instructions define how work is coordinated and what evidence counts.

## Start here

Before editing the OS, read `AGENTS.md` in the main repository; its rules apply in every component’s repository too. Then check the component’s `STATUS.md` for active work and known issues, and find the roadmap criteria or decision governing the change.

At the December 31, 2026 snapshot, Stages 1–6 are complete, Stage 8 is current, Stage 9 awaits the owner’s completion declaration and Stage 10 media are under way. The main open work is SPAM and compiler follow-ups, the desktop, an allocation-free PID 1 and an independent review of `passwd`. [STATUS](https://github.com/Slopinux/slopinux/blob/f672113e8cc1badd79f61d78aa80b19c1a06cee9/docs/STATUS.md#next-tasks-in-priority-order) has the order and [ROADMAP](https://github.com/Slopinux/slopinux/blob/f672113e8cc1badd79f61d78aa80b19c1a06cee9/docs/ROADMAP.md) the criteria. Both take precedence over historical handoff notes. Implement from specifications and project conventions without porting third-party source.

- [Read the upstream agent instructions](https://github.com/Slopinux/slopinux/blob/f672113e8cc1badd79f61d78aa80b19c1a06cee9/AGENTS.md)
- [Find the current acceptance criteria](https://github.com/Slopinux/slopinux/blob/f672113e8cc1badd79f61d78aa80b19c1a06cee9/docs/ROADMAP.md)
- See [[architecture]], [[testing]] and [[editing]] for how the system is put together and how changes are verified.

## Repositories

The owners decided on December 23 that every program and library gets its own Git repository and package. Change a component only in the repository below. The main repository has no copy of it. It takes the released programs, and for its tests `make source-tree` puts the sources of the same releases into `build/source`; do not edit anything there.

| Repository | Holds | Latest release |
|---|---|---|
| [`slopinux`](https://github.com/Slopinux/slopinux) | Images, SDK, ELF audit, shared CI, whole-system tests and documents. Also the package `slopbase`. | SDK 5 |
| [`sloplibc`](https://github.com/Slopinux/sloplibc) | C library and its Rust interface | 0.1.1 |
| [`slopcrypto`](https://github.com/Slopinux/slopcrypto) | Crypto library | 0.1.0 |
| [`sloptls`](https://github.com/Slopinux/sloptls) | TLS 1.3 library, released as source | 0.1.0 |
| [`slopinit`](https://github.com/Slopinux/slopinit), [`slopctl`](https://github.com/Slopinux/slopctl) | PID 1 and its control client | 0.1.2 |
| [`sloplogd`](https://github.com/Slopinux/sloplogd), [`sloplog`](https://github.com/Slopinux/sloplog) | Journal daemon and its query client | 0.1.2 |
| [`slopbox`](https://github.com/Slopinux/slopbox), [`slopsh`](https://github.com/Slopinux/slopsh) | Core utilities and the shell | 0.1.4 and 0.1.2 |
| [`slopnet`](https://github.com/Slopinux/slopnet) | Network configuration and diagnosis | 0.1.2 |
| [`slopuser`](https://github.com/Slopinux/slopuser) | Accounts: `slopuser`, `getty`, `login`, `passwd` and `login-verify` | 0.1.2 |
| [`slopgfx`](https://github.com/Slopinux/slopgfx) | Graphics tools and desktop | 0.1.2 |
| [`spam`](https://github.com/Slopinux/spam) | Package manager | 0.2.2 |
| [`slopcc`](https://github.com/Slopinux/slopcc) | C compiler, assembler, linker and archiver | 0.2.0 |
| [`slopsetup`](https://github.com/Slopinux/slopsetup), [`slopinstall`](https://github.com/Slopinux/slopinstall) | First boot and installer programs | 0.1.1 and 0.2.1 |
| [`slopdisk`](https://github.com/Slopinux/slopdisk) | Writes the layout of a disk for the installer | 0.1.1 |
| [`slopfetch`](https://github.com/Slopinux/slopfetch) | System information, only as a package | 0.1.6 |
| [`slopmatrix`](https://github.com/Slopinux/slopmatrix) | Falling characters, only as a package | 0.1.2 |
| [`slophello`](https://github.com/Slopinux/slophello) | First-boot example | 1.0.2 |
| [`slopboot`](https://github.com/Slopinux/slopboot) | UEFI bootloader, a submodule of the main repository | None yet |
| [`kernel`](https://github.com/Slopinux/kernel) | Configuration and build scripts for the Linux 7.4 of the images | 7.4-2 |
| [`spam-tools`](https://github.com/Slopinux/spam-tools) | Host tools for signing and publishing packages | None yet |
| [`test-journal-record`](https://github.com/Slopinux/test-journal-record), [`test-crash-writer`](https://github.com/Slopinux/test-crash-writer) | Test programs, never published in a channel | 0.1.1 |

A component’s repository has its source, history, tests, documents and package recipe. It pins the SDK by SHA-256 in `sdk.lock`, and `make` downloads it. Run the same three commands in each of them. `slopboot`, `kernel` and `spam-tools` have instructions of their own.

```sh
make check
make run-tests
make release
```

`make check` runs the component’s host checks. `make run-tests` runs its QEMU suites, and `make release` prepares unsigned files. Only an owner tags a release and publishes it to a SPAM channel. If a change needs several repositories, link the pull requests and test the candidate files together first.

[Upstream table of the repositories](https://github.com/Slopinux/slopinux/blob/f672113e8cc1badd79f61d78aa80b19c1a06cee9/docs/DECENTRALIZATION.md#the-repository-of-each-program) · [Tracking issue #522](https://github.com/Slopinux/slopinux/issues/522)

## Report results

Record the commands actually run, their results and any remaining gaps. Evidence for privileged behavior comes from the QEMU guest. Run host checks as an ordinary account with a supplementary group; root `make check` is only for a throwaway CI container. Open a bug in the component’s own repository, or in the main one when it concerns the images or several components. Include the revision, the command used, the toolchain or kernel when relevant, and the smallest useful excerpt from the report.

Before publishing a report, remove private paths, passwords, tokens and user data. Do not include `/etc/shadow`, private keys or a full disk image. See [[testing#reports]] for where build logs and reports are written.

- [Main repository issues](https://github.com/Slopinux/slopinux/issues)
- [Main repository pull requests](https://github.com/Slopinux/slopinux/pulls)
- [All repositories](https://github.com/Slopinux)
- [Website repository](https://github.com/Slopinux/slopinux.github.io)

Sources: [upstream contributing workflow](https://github.com/Slopinux/slopinux/blob/f672113e8cc1badd79f61d78aa80b19c1a06cee9/docs/DECENTRALIZATION.md), [agent instructions](https://github.com/Slopinux/slopinux/blob/f672113e8cc1badd79f61d78aa80b19c1a06cee9/AGENTS.md), [status](https://github.com/Slopinux/slopinux/blob/f672113e8cc1badd79f61d78aa80b19c1a06cee9/docs/STATUS.md).
