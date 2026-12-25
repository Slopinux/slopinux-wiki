# Testing

Run the commands below on the host in the Slopinux source directory as a regular user. To check the wiki itself, use the separate [[editing#generating|make check in the documentation directory]].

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

`make run-test` is a short boot test using `slophello`. `make run-tests` runs the combined QEMU suite. For separate Live and installer targets, prepare [[building#slopboot|SlopBoot]] and OVMF firmware. `make run-test-spam-core` checks the SPAM client and running an installed program as a regular user.

## Reproducing a result

On the host, record the source revision, check the environment, and start with the smallest suite that covers the problem:

```sh
git rev-parse HEAD
make check-env
make slopsh-test
make run-test-slopsh
```

If you use a different kernel, add `KERNEL=/path/to/vmlinuz` to the last invocation. To keep results separate from normal builds, add `BUILD=build/test` to commands. Compare the same sources and parameters. When testing an accelerator's effect, change only `QEMU_ACCEL=tcg` or `QEMU_ACCEL=kvm`.

## Data persistence

`make run-test-stage6-system` boots a disk-based system twice. During the first session it creates an account and saves markers. In the next one it checks login, password change, and the availability of a journal entry from the earlier boot.

`make run-test-stage6-crash` tests journal writes during forced interruption of the machine. `make run-test-userdb-recovery` tests account database corruption and rescue mode. Use dedicated test images. To test the real UEFI installer path, use `make run-test-stage10`.

## Broader checks

`make check` includes program tests, the ELF audit, static analysis, image checks, and reproducibility. `make analyze` runs static analysis, and `make repro-check` compares rebuild results. `make slopcc-components-test` runs a separate component build suite using the project's own tools. Full suites can take much longer than a single-program test.

## Reports

Look for the path printed after `report:` or `log:`. With the default `BUILD`, check `build/reports/` and `build/logs/`. The `qemu-timing:` line gives the acceleration mode, time, and limit. If a limit is exceeded, inspect the last completed step. Compare the console with a working boot in the same mode.

### UBSan trap

UBSan variants use a trap instruction without linking an external diagnostics library. `SIGILL` may result from detecting undefined behavior. Keep the exact version of the binary under test and the instruction address. In the output of `objdump -d FILE`, look up that address and the preceding instructions. Not every `SIGILL` comes from UBSan.

Sources: [test suite index](https://github.com/Slopinux/slopinux/blob/1a2d7274/docs/TESTING.md), files `docs/*/TESTING.md`, `Makefile`, rules in `*/rules.mk`, and `.github/workflows/ci.yml`.
