# Testing
[[Alias:Tests]]

Use the host checks for fast feedback and the QEMU suites to exercise actual boot and guest behavior. Run these commands from the main repository’s root as an ordinary user; each component’s own repository has the same `make check` and `make run-tests` for its own suites.

At the December 28, 2026 [22baa53b snapshot](https://github.com/Slopinux/slopinux/commit/22baa53b98cebef6de4372f36e2e04b10abc8808), `make run-tests` lists 48 QEMU suite targets. It runs 36 suites first, then 12 that boot the programs as compiled by `slopcc`.

## Run the suites

```console
make check
make run-tests
```

`make check` covers host unit and error-path tests, GCC static analysis, Rust Clippy, ELF and initramfs checks, generated-input fuzzing, UBSan trap builds, allocator checks, decisions/object-dependency checks and reproducibility. Run it as an ordinary account with at least one supplementary group (required by the `passwd` ownership tests). Root `make check` is only for the project’s throwaway CI container; never run it as root on a developer host.

`make run-tests` includes slophello, libc and UBSan, six slopinit suites, the interactive shell, VGA, `slopbox` find-race, `slopgfx` graphics, console login, static and DHCP networking, Stage 6 ext4 persistence, crash recovery and installed packages, account recovery, the SDK, Rust, eight SPAM suites, UBSan system images and compiler tests. `make run-test` is a short boot test using `slophello`. `make run-tests-media` boots the disk, installer and Live through OVMF firmware and SlopBoot; [[building#media]] lists the extra tools it needs.

CI on `main` runs five jobs: `make check` as an ordinary user and as root in a throwaway container, `make run-tests`, `make run-tests-media`, and `make slopcc-components-test`, which repeats the components’ host suites on programs built by the pinned `slopcc`. All five passed in the [last completed run](https://github.com/Slopinux/slopinux/actions/runs/52207772163), at 18a25523 on December 28. The [run for this snapshot](https://github.com/Slopinux/slopinux/actions/runs/52289416972) was pending when checked.

A component’s repository runs its own suites against a pinned SDK, which brings the C library, the build rules, the ELF audit and a small test image. The compiler’s own suites, including self-hosting, run in the [`slopcc`](https://github.com/Slopinux/slopcc) repository. Suites that need several components stay in the main repository. In every component repository with CI, the latest run on `main` had passed when checked on December 28. One open report concerns [two `sloplibc` tests that fail on a busy computer](https://github.com/Slopinux/slopinux/issues/594).

Recent suites add coverage for TLS primitives and the TLS 1.3 client (vectors, RFC 8448 trace replays, OpenSSL loopback, X.509 path/host-name/anchor fuzzing), signed local/HTTP/HTTPS repositories, publishing and removing packages, the build sandbox/recipes/build dependencies, history/rollback fault matrices, lock/export/import, doctor, completion, source-archive extraction, `slopgfx` host/guest behaviour, images built from installed packages and from lock files, and the media’s installation and boot paths. SPAM’s real CLI and installed ELF programs run as an ordinary guest user, and system-scope cases run as root. Reports in `build/reports/` identify the booted kernel and toolchain.

Optional Rust host target tests (`make run-test-rust-std`, `make rust-native-package`, `make run-test-rust-native`) build with the checked source archives under `build/`, use more memory (2 GiB for the native package guest), use a test signing key and are not part of default images, `make check` or `make run-tests`. This wiki update did not rerun OS suites.

## Choosing a suite

| Change | Host test | QEMU run |
|---|---|---|
| C library | `make libc-test-run` | `make run-test-libc` |
| Service startup | `make slopinit-test-run` | `make run-test-slopinit` |
| Journal | `make sloplog-test` | `make run-test-stage6-system` |
| Tools | `make slopbox-test` | `make run-test-slopinit` |
| Shell | `make slopsh-test` | `make run-test-slopsh` |
| Users | `make slopuser-test-run` | `make run-test-login` |
| Graphics | `make slopgfx-test-run` | `make run-test-gfx` |
| Network | `make slopnet-test` | `make run-test-slopnet`, `make run-test-slopnet-dhcp` |
| Compiler | `make slopcc-cc-test` | `make run-test-slopcc-package` |
| UEFI media | `make stage10-test` | `make run-test-live`, `make run-test-stage10` |

`make slopsh-test` is part of `make check`; `make slopsh-bench` is an optional benchmark. For separate Live and installer targets, prepare [[building#slopboot|SlopBoot]] and OVMF firmware. `make run-test-spam-core` checks the SPAM client and running an installed program as a regular user.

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

Sources: [upstream test matrix and quality gates](https://github.com/Slopinux/slopinux/blob/22baa53b98cebef6de4372f36e2e04b10abc8808/docs/TESTING.md), [recorded test results and exclusions](https://github.com/Slopinux/slopinux/blob/22baa53b98cebef6de4372f36e2e04b10abc8808/docs/STATUS.md), [CI workflow](https://github.com/Slopinux/slopinux/blob/22baa53b98cebef6de4372f36e2e04b10abc8808/.github/workflows/ci.yml), files `docs/*/TESTING.md`, [Makefile](https://github.com/Slopinux/slopinux/blob/22baa53b98cebef6de4372f36e2e04b10abc8808/Makefile).
