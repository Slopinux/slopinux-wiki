# Diagnostics
[[Alias:Troubleshooting]]

Start by determining where the first error appeared: during building, before the kernel starts, during boot, or in a user session. The last `make: *** … Error 1` line usually only reports that a target was interrupted.

## Symptom index

| Symptom | Go to |
|---|---|
| `MISSING`, `WRONG VERSION`, missing `modules.dep` | [[#building]] |
| Black screen, no console, accelerator error | [[#boot]] |
| Installer refuses to write | [[installation#installation-errors]] |
| `Login incorrect` | [[slopuser#login-incorrect]] |
| `command not found` or status 127 | [[#command-not-found]] |
| Service has state `exited`, no logs visible | [[#services-and-journal]] |
| DNS, ICMP, or HTTPS does not work | [[#network-and-packages]] |
| Files are missing after reboot | [[#lost-changes]] |

## Building

On the host, run `make check-env` in the **system** source directory. In the `slopinux-wiki` repository, `make check` and `make` test and build the wiki. If the check reports missing static files, verify that the compiler can print their full paths:

```sh
gcc -static -print-file-name=crt1.o
gcc -static -print-file-name=libc.a
gcc -static -print-file-name=libgcc.a
```

A result equal to the bare file name means GCC did not find the file. These files are used for the audit control test. On `WRONG VERSION`, compare `rustc --version` and `clippy-driver --version`. For modules, check [[building#kernel-and-modules|the version of the kernel specified by KERNEL]].

`SlopBoot revision mismatched or unverifiable` concerns UEFI images. Compare `git ls-tree HEAD -- slopboot` and `git -C slopboot rev-parse HEAD`. After preserving changes in the submodule, perform [[building#slopboot|the synchronization]].

## Boot

1. On the host, run `make run-test`. This is a short kernel and minimal image test. If the problem is KVM-related, compare `make run-test QEMU_ACCEL=tcg`.
2. If that test passes, run `make run`. Look for `slopinit: boot (pid 1)`. Its absence points to the kernel, serial console, and `/init`.
3. If you see `boot complete` but no prompt, check [[running#run-variants|the selected terminal]]. For `run-vga`, click the QEMU window. For `run-gfx`, run the first command on the serial console.
4. In UEFI, check the firmware, image type, and boot order. In SlopBoot, press `V` to show kernel messages. No menu in `make run` is normal.

When repeating a test with a different kernel, pass `KERNEL=...` in every command. A passing minimal test does not yet confirm that network, disk, or graphics drivers are present.

## Command not found

In the guest, run:

```sh
id
printf '%s\n' "$PATH"
ls /bin
slopbox --help
```

If the tool appears in the `slopbox` list, try `slopbox NAME`. If `/bin/NAME` works but `NAME` alone does not, check `PATH`. If `spam` and `slopuser` are missing, first determine whether you are using [[running#what-the-image-contains|the right image]]. For a program installed by SPAM, compare the scope, profile, and `spam files NAME`.

## Services and journal

On the root console:

```sh
slopctl list
slopctl status logger
sloplog -u slopinit -n 20
```

For `oneshot`, `state=exited` together with `exit=0` means success. If a `simple` service disappears, check `exec`, `workdir`, the account, and whether the program exits immediately. For `notify`, check when readiness is reported. For both types, first inspect services listed in `requires`.

If access to the socket is denied, check the UID: the graphical demo terminal has different privileges from the serial shell. Kernel and interactive-console messages have [[sloplog#where-to-look-for-a-message|other sources]].

## Network and packages

Start with `slopnet check`, then `slopnet route`, `slopnet lookup NAME`, and `slopnet connect -W 5 NAME 443`. Use a bare host name without a URL scheme. Success at one stage does not guarantee the next. If TCP works, continue with [[repositories#diagnostics|certificates and signed metadata]]. For problems with local profile state, start with `spam doctor`.

## Lost changes

`make run`, `make run-login`, `make run-gfx`, and Live use RAM. For a disk-based system, check `cat /proc/mounts`: after installation, the expected source of `/` is an ext4 partition on `vda2`. Compare the `file=` path in the QEMU command with the machine's saved location. `/tmp` remains a temporary directory.

## Reporting bugs

On the host, save the output of `git rev-parse HEAD`, the exact `make` target, the `KERNEL` path, KVM or TCG mode, the guest `uname -r`, the first error, and the shortest sequence of steps from a fresh boot. Include the relevant [[testing#reports|report fragment]]. Before publishing, remove private paths, passwords, tokens, and user data. Do not include `/etc/shadow`, private keys, or a full disk image.

See [[contributing]] for where to open an issue in the component’s own repository or the main repository.

Sources: [upstream README](https://github.com/Slopinux/slopinux/blob/22baa53b98cebef6de4372f36e2e04b10abc8808/README.md), [status and known issues](https://github.com/Slopinux/slopinux/blob/22baa53b98cebef6de4372f36e2e04b10abc8808/docs/STATUS.md), [test matrix](https://github.com/Slopinux/slopinux/blob/22baa53b98cebef6de4372f36e2e04b10abc8808/docs/TESTING.md).
