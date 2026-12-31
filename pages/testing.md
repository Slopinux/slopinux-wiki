# Testing
[[Alias:Tests]]

Use the host checks for fast feedback and the QEMU suites to exercise actual boot and guest behavior. Run them as an ordinary user. Each component’s own repository has its suites, and the main repository has those of the images, the SDK and the whole system. Both have the same two commands.

At the December 31, 2026 [f672113e snapshot](https://github.com/Slopinux/slopinux/commit/f672113e8cc1badd79f61d78aa80b19c1a06cee9), `make run-tests` in the main repository runs 17 QEMU suites of images made from the released programs. Then it runs 17 that need the sources: UBSan builds, the SDK, `slophello`, and 12 with the programs as compiled by `slopcc`.

## Run the suites

```console
make check
make run-tests
```

`make check` in the main repository tests the images, the tools, the SDK and the component repositories, with static analysis, Clippy, the ELF audit, UBSan trap builds and reproducibility. `make check-components` runs the components’ own host suites on the pinned sources. Run them as an ordinary account with at least one supplementary group (required by the `passwd` ownership tests). Root `make check` is only for the project’s throwaway CI container; never run it as root on a developer host.

`make run-tests` there includes five slopinit suites, the interactive shell, VGA, graphics, console login, Stage 6 ext4 persistence, crash recovery and installed packages, and account recovery. The suites of the C library, the network, SPAM and the compiler are in their repositories. `make run-test` is a short boot test using `slophello`. `make run-tests-media` boots the disk, installer and Live through OVMF firmware and SlopBoot; [[building#media]] lists the extra tools it needs.

CI on `main` runs `make check` as an ordinary user and as root in a throwaway container, `make check-components` as root, `make run-tests`, `make run-tests-media`, and `make slopcc-components-test`, which repeats the components’ host suites on programs built by the pinned `slopcc`. All passed in the [last completed run](https://github.com/Slopinux/slopinux/actions/runs/52959405780), at dc63d5b2 on December 31; the snapshot adds only a document to it.

A component’s repository runs its own suites against a pinned SDK, which brings the C library, the build rules, the ELF audit and a small test image. The compiler’s own suites, including self-hosting, run in the [`slopcc`](https://github.com/Slopinux/slopcc) repository. Suites that need several components stay in the main repository. In every component repository with CI, the latest run on `main` had passed when checked on December 31.

Recent suites add coverage for TLS primitives and the TLS 1.3 client (vectors, RFC 8448 trace replays, OpenSSL loopback, X.509 path/host-name/anchor fuzzing), signed local/HTTP/HTTPS repositories, publishing and removing packages, the build sandbox/recipes/build dependencies, history/rollback fault matrices, lock/export/import, doctor, completion, source-archive extraction, `slopgfx` host/guest behaviour, images built from installed packages and from lock files, and the media’s installation and boot paths. SPAM’s real CLI and installed ELF programs run as an ordinary guest user, and system-scope cases run as root. Reports in `build/reports/` identify the booted kernel and toolchain.

Optional Rust host target tests (`make run-test-rust-std`, `make rust-native-package`, `make run-test-rust-native`) build with the checked source archives under `build/`, use more memory (2 GiB for the native package guest), use a test signing key and are not part of default images, `make check` or `make run-tests`. This wiki update did not rerun OS suites.

## Choosing a suite

Run these in the repository of the component. Those of the last column with “(images)” are in the main repository, because they boot several components together.

| Change | Host test | QEMU run |
|---|---|---|
| C library | `make libc-test-run` | `make run-test-libc` |
| Service startup | `make slopinit-test-run` | `make run-tests`, `make run-test-slopinit` (images) |
| Journal | `make check` in `sloplogd` and `sloplog` | `make run-tests`, `make run-test-stage6-system` (images) |
| Tools | `make slopbox-test` | `make run-tests`, `make run-test-slopinit` (images) |
| Shell | `make slopsh-test` | `make run-tests`, `make run-test-slopsh` (images) |
| Users | `make slopuser-test-run` | `make run-tests`, `make run-test-login` (images) |
| Graphics | `make slopgfx-test-run` | `make run-tests`, `make run-test-gfx` (images) |
| Network | `make slopnet-test` | `make run-test-slopnet`, `make run-test-slopnet-dhcp` |
| Compiler | `make slopcc-cc-test` | `make run-tests`, `make run-test-slopcc-package` (images) |
| UEFI media | `make stage10-test` | `make run-test-live`, `make run-test-stage10` (images) |

`make slopsh-test` is part of `make check`; `make slopsh-bench` is an optional benchmark. In the main repository both run on the pinned sources. For separate Live and installer targets, prepare [[building#slopboot|SlopBoot]] and OVMF firmware. In the `spam` repository, `make run-test-spam-core` checks the SPAM client and running an installed program as a regular user.

## Reproducing a result

On the host, record the source revision, check the environment, and start with the smallest suite that covers the problem:

```sh
git rev-parse HEAD
make check-env
make slopsh-test
make run-test-slopsh
```

If you use a different kernel, add `KERNEL=/path/to/vmlinuz` to the last invocation. To keep results separate from normal builds, add `BUILD=build/test` to commands. Compare the same sources and parameters. When testing an accelerator’s effect, change only `QEMU_ACCEL=tcg` or `QEMU_ACCEL=kvm`. Runners probe KVM before selecting it, with TCG as fallback; CI requires KVM.

## Data persistence

`make run-test-stage6-system` boots a disk-based system twice. During the first session it creates an account and saves markers. In the next one it checks login, password change, and the availability of a journal entry from the earlier boot. The Stage 6 test image is built by `make stage6-root-image` as a reproducible 256 MiB ext4 root on virtio.

`make run-test-stage6-crash` tests journal writes during forced interruption of the machine. `make run-test-userdb-recovery` tests account database corruption and rescue mode. Recovery relies on ext4 journal replay; Slopinux has no fsck. The fixture passwords and salts are public test data; use dedicated test images. To test the real UEFI installer path, use `make run-test-stage10`.

## Test requirements and safety

Run host checks as an ordinary account. Effective-capability guards make refusal-path cases skip root or callers holding the relevant network/module capability. Privileged network changes, module loading and other Slopinux system components stay inside QEMU. Root host checks run only in the project’s throwaway CI container; never run `make check` as root on a developer host.

The default development boot, network images and graphics image require drivers matching `KERNEL`; see [[building#kernel-and-modules]], [[slopnet]] and [[slopgfx]]. Host-only Wayland and XCB graphics labs also need optional host libraries. Prefer the latest dated evidence over older emulation or timeout notes retained in status.

## Dependency audit

The ELF audit examines executables and their linker maps. It requires static x86_64 ELF output, rejects dynamic runtime dependencies and checks every linked input for unexpected host objects or libraries, including compiler helper attribution. Rust binaries are audited against an explicit sysroot allowlist for `core`, `alloc` and `compiler_builtins`. The opt-in Rust toolchain package has a separate package audit; base audit rules are never relaxed for it. See [[sloplibc#elf-audit|the ELF audit]].

Reproducibility checks compare clean builds byte for byte, including binaries, archives and disk images. Audit self-tests deliberately include binaries and linker maps that violate the runtime boundary.

## Memory, analysis and fuzzing

GCC’s analyzer checks C sources and Clippy checks every Rust crate, with warnings as errors. The debug allocator uses guard canaries and poisoning to detect specific heap misuse; the bounded size-class allocator has visit-count, differential, corruption-probe and Rust scaling tests. UBSan trap builds detect selected undefined behaviour without linking a sanitizer runtime, and their trap instrumentation is exercised on deliberate faults.

Deterministic generated-input suites exercise the preprocessor, parser, semantic analysis, shell, configuration, user/group database, journal records, network parsers, package formats, repository metadata, HTTP/HTTPS download paths, X.509/host names/trust anchors and graphics parsers. Test evidence is scoped to the suites, toolchain and kernel that were exercised; follow-up coverage and limitations are tracked in upstream status. `make analyze` runs static analysis, `make repro-check` compares rebuild results, and `make slopcc-components-test` runs a separate component build suite using the project’s own tools. Full suites can take much longer than a single-program test.

## Reports

Look for the path printed after `report:` or `log:`. With the default `BUILD`, check `build/reports/` and `build/logs/`. The `qemu-timing:` line gives the acceleration mode, time, and limit. If a limit is exceeded, inspect the last completed step. Compare the console with a working boot in the same mode. Remove private paths, passwords and user data before sharing a report; see [[contributing#report-results]].

### UBSan trap

UBSan variants use a trap instruction without linking an external diagnostics library. `SIGILL` may result from detecting undefined behavior. Keep the exact version of the binary under test and the instruction address. In the output of `objdump -d FILE`, look up that address and the preceding instructions. Not every `SIGILL` comes from UBSan.

Sources: [upstream test matrix and quality gates](https://github.com/Slopinux/slopinux/blob/f672113e8cc1badd79f61d78aa80b19c1a06cee9/docs/TESTING.md), [recorded test results and exclusions](https://github.com/Slopinux/slopinux/blob/f672113e8cc1badd79f61d78aa80b19c1a06cee9/docs/STATUS.md), [CI workflow](https://github.com/Slopinux/slopinux/blob/f672113e8cc1badd79f61d78aa80b19c1a06cee9/.github/workflows/ci.yml), files `docs/*/TESTING.md`, [Makefile](https://github.com/Slopinux/slopinux/blob/f672113e8cc1badd79f61d78aa80b19c1a06cee9/Makefile).
