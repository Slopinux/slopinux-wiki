# Architecture

Slopinux uses the Linux kernel for x86-64. The base userspace programs, from startup code to the package manager, are built in the project. Host compilers, QEMU, and image-building tools run on the host.

## Boot paths

| Environment | Path to the first process |
|---|---|
| [[running|make run]] | QEMU passes `run-initramfs.cpio` to the kernel. The kernel unpacks the archive and runs `/init` |
| [[live|Live]] | OVMF runs `EFI/BOOT/BOOTX64.EFI`. SlopBoot loads the kernel and compressed initramfs. `/init` starts Live services |
| [[installation|Installer]] | SlopBoot loads the kernel and an initramfs containing the installer and `disk.img`. The installer runs as PID 1 |
| First disk boot | The kernel mounts `/dev/vda2` as ext4. `/init` prepares accounts, replaces itself with `slopinit`, and executes it |
| Subsequent disk boots | `/init` is already `slopinit`. The `getty` service claims the serial console |

The EFI partition contains, among other things, `/vmlinuz` and `/slopboot.conf`. For a disk image, the kernel parameters include `root=/dev/vda2 rw rootfstype=ext4 rootwait init=/init`. Before `/lib` can be accessed, the kernel must be able to read the disk and mount ext4.

### Stage 6 test image

`make stage6-root-image` creates a separate ext4 filesystem for durability tests. It contains public test accounts and boots as the root filesystem of the whole virtual device `/dev/vda`. The UEFI installation image has a partition table and the main system on `/dev/vda2`. Do not change these paths in the kernel parameters.

## From PID 1 to a command

1. [[slopinit]] prepares `/proc`, `/sys`, `/dev`, `/run`, and `/tmp`, among other things, reads service definitions, and determines their startup order.
2. `logger` starts [[sloplog|sloplogd]]. In the development image, `modules` loads drivers, `network` runs `slopnet up`, and `shell` opens a console.
3. In the login image, `getty` prepares the terminal, and `login` checks the [[slopuser|account]], sets the environment and permissions, then executes the user's shell.
4. After typing `ls /`, the [[slopsh]] shell finds `/bin/ls` on `PATH`. A symlink points to [[slopbox]], which selects the implementation by the invoked name. [[sloplibc]] code mediates between the program and the kernel.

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

## Dependencies and program format

Base programs are static x86-64 ELF files. C code uses the project's own library and entry point. Components in Rust, including SPAM, use `no_std` mode and an interface to sloplibc. The native Rust toolchain is a separate, optional package. It is not included in default images.

Dependency checking is described in [[sloplibc#elf-audit|the ELF audit]]. The project's own compiler and tools are described in [[slopcc]]. SlopBoot is a separate UEFI program built in PE format.

Sources: [system architecture, chapters 1–7](https://github.com/Slopinux/slopinux/blob/1a2d7274/docs/ARCHITECTURE.md), `scripts/stage10.py`, `scripts/make-stage6-root-image.sh`, `scripts/make-slopinit-initramfs.sh`.
