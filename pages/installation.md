# Installing in a virtual machine

The following procedure creates a persistent system on one empty disk in QEMU. The installer writes the disk layout and then installs the base programs as [[spam|SPAM]] packages, without a network. You can also boot a [[#prebuilt-disk-image|copy of the prebuilt disk image]] without going through the installer.

[[#requirements]] · [[#getting-the-iso]] · [[#starting-the-installer]] · [[#first-boot]] · [[#updates]] · [[#installation-errors]]

> The installer writes to the entire disk that you name. Attach only a new image file. Never pass a host physical device to QEMU. Someone at the console during first boot sets both passwords.

## Requirements

- An x86-64 host with QEMU and OVMF. Use a private console. Secure Boot must be disabled; the loader, its configuration and initramfs are unsigned.
- At least 384 MiB of memory for the installer. 1536 MiB, as in the command below, is a good amount.
- An empty disk of **at least 512 MiB** and less than 2 TiB, with 512-byte logical sectors: virtio, SATA, NVMe or USB. [[hardware]] has more. The EFI partition gets 64 MiB starting at offset 1 MiB; ext4 gets the rest of the disk.
- The installer ISO, downloaded or built.

## Getting the ISO

**Download it.** The [download page](https://slopinux.github.io/download/) has `slopinux.iso`, its SHA-256 and the date until which it installs. Its packages come from the official channel `core`, so the installed system can be updated from there. The list of packages on the ISO is signed for about a month. After that the installer refuses to work, and you need a newer ISO. The commands make a new directory for the machine, and stop at the first step that fails:

```sh
dir=$(mktemp -d "$PWD/slopinux-vm.XXXXXXXX") && cd "$dir" &&
    curl -fO https://slopinux.github.io/download/slopinux.iso &&
    curl -fO https://slopinux.github.io/download/SHA256SUMS &&
    grep ' slopinux.iso$' SHA256SUMS | sha256sum --check &&
    truncate -s 2G "$dir/disk.img" &&
    vm=$dir iso=$dir/slopinux.iso &&
    printf 'Machine directory: %s\n' "$vm"
```

**Or build it.** `make iso` builds an ISO for development. It has the same programs, but as packages signed with keys that are thrown away: a system from it never gets updates from the official channel. This needs the [[building#slopboot|SlopBoot submodule]] and the UEFI image tools listed in [[building#media|the media targets]]. Another kernel (`KERNEL=`) must have EFI stub, DOS/MBR partitions, virtio PCI and block, ext4, serial console, automatic devtmpfs mounting and gzip initramfs built in. In the Slopinux source directory run:

```sh
make iso &&
    dir=$(mktemp -d "$PWD/build/vm.XXXXXXXX") &&
    truncate -s 2G "$dir/disk.img" &&
    vm=$dir iso=$PWD/build/slopinux.iso &&
    printf 'Machine directory: %s\n' "$vm"
```

Go on only if the last line names the machine directory, and save that path. `$vm/disk.img` becomes the machine disk. **Do not resize an image in use.** For another installation, create a new directory. Run the following steps in the same host shell.

## Starting the installer

Define a shell function on the host. If the firmware path on your host differs, adjust `-bios`. With KVM, add `-enable-kvm`. The installation needs no network; the network card is for the installed system.

```sh
boot() {
    qemu-system-x86_64 -m 1536 -bios /usr/share/edk2/x64/OVMF.4m.fd \
        -display none -serial stdio -monitor none -nic user,model=virtio-net-pci \
        -drive "file=${vm:?}/disk.img,format=raw,if=virtio" "$@"
}
boot -drive "file=${iso:?},media=cdrom,if=none,id=iso" -device ide-cd,drive=iso,bootindex=0
```

1. After booting from the ISO, press Enter at `Press Enter to install Slopinux from this console:`. The question is on the screen and on the serial console, and the installer goes on where you answer. It checks that the signed list of its packages is still valid, and shows the disks of the computer with their size and model.
2. Check the disk path passed to QEMU one more time. With one disk the question is `Type INSTALL vda to confirm:`; type exactly that and press Enter. With several disks it is `Type INSTALL and the name of the disk to confirm:`, for example `INSTALL sda`. Any other answer cancels the operation.
3. Wait for `Slopinux is installed and verified. Remove the medium and boot the disk.` Only after the confirmation does the installer read the whole disk, which must contain only zeros, write the layout, install the packages, and check them again from the disk. Making the disk startable is its last step. Then it waits: read the message and press Enter to switch the machine off.
4. In the host terminal, type just `boot`. Without the ISO, QEMU boots from the disk.

`bootindex=0` makes the firmware start the ISO. Without it a disk that was already started once comes first, also with `-boot order=d`.

## First boot

Press Enter at `Press Enter to set up Slopinux on this console:`, which is again on the screen and on the serial console. At `Slopinux setup - new username:`, enter a user name, for example `alice`. It can have letters, digits, `.`, `_` and `-`, but no `.` or `-` at the start. If a name cannot be used, the setup says so and asks again.

Set and confirm the user password first, then the `root` password. If the two entries differ, press Enter and try again. Use separate passwords dedicated to this machine only. The configurator replaces `/init` with `slopinit` and hands control over to it. On `Setup failed. Powering off; retry on next boot.`, power the same machine on again. If an account with UID 1000 already exists, the user-name selection step is skipped.

### Checking persistence

Log in as the new user and run in the guest:

```sh
id
pwd
printf 'first boot\n' > "$HOME/test.txt"
exit
```

Log in as root and shut down with `slopctl poweroff`. On the host, run `boot` again. Log in as the regular user and check `cat "$HOME/test.txt"`. The output `first boot` confirms that the same disk was opened again.

After closing the host terminal, set `vm` to the previously saved directory and redefine the `boot` function. Before `make clean`, copy the powered-off machine's disk image somewhere safe outside `build/`.

## Updates

The installed system gets its address with DHCP at boot. At the first connection a system from the downloaded ISO adds the official channel `core` by itself, once. After that, as root:

```sh
spam repo list
spam update
spam upgrade
```

`spam update` asks the server for new versions, and `spam upgrade` installs them. Without the first command the second one only knows what was there at the last `update`. As an ordinary user both work with your own packages, not with those of the system.

If `core` is missing, `/run/add-core` has the reason of the last try. A fixed address goes into `/etc/slop/slopnet/eth0.conf`, see [[slopnet]]. `spam rollback` returns to the packages before the upgrade. The kernel and SlopBoot are not in a package, so an upgrade does not change them. See [[repositories]].

## Prebuilt disk image

`make image` builds an installed disk that has the programs without packages. If you want to go directly to account setup, run the following on the host **instead of** preparing an empty disk and booting from the ISO:

```sh
make image &&
    dir=$(mktemp -d "$PWD/build/vm.XXXXXXXX") &&
    cp build/slopinux.img "$dir/disk.img" &&
    vm=$dir
```

Define the function from [[#starting-the-installer]] and run `boot` alone. Do not work directly on `build/slopinux.img`: a later image build may replace it.

## Installation errors

| Symptom | What to check |
|---|---|
| `SlopBoot: failed at Linux EFI stub` | The machine has too little memory. Give it `-m 1536` |
| `The packages on this medium cannot be used. Is the date right?` | The ISO is older than about a month: download the current one. Or the clock of the machine is wrong |
| `This computer has too little memory` | Give the machine more: `-m 1536` |
| `This computer has no disk that Slopinux knows.` | A disk in the QEMU command, for example `if=virtio`; [[hardware]] has the controllers that work |
| `vda is not empty: byte … is not zero` | Create a separate empty image. The old one may contain data or a partial write |
| `Not confirmed.` | The answer must be exactly `INSTALL` and the name of a disk in the list, such as `INSTALL vda` |
| `Installation aborted.` | The same line says whether the disk was changed. Read the messages before it. A disk that was changed must be made empty again; it does not start until an installation is complete |
| Installer reappears after installation | Run `boot` without ISO parameters |
| Kernel waits for `PARTUUID=…-02` | The disk is at a controller that the kernel does not know, see [[hardware]] |

Sources: [installer](https://github.com/Slopinux/slopinstall), [first-boot configurator](https://github.com/Slopinux/slopsetup), [image creation](https://github.com/Slopinux/slopinux/blob/f672113e8cc1badd79f61d78aa80b19c1a06cee9/scripts/stage10.py), [media targets](https://github.com/Slopinux/slopinux/blob/f672113e8cc1badd79f61d78aa80b19c1a06cee9/Makefile). See also [[slopuser|accounts]] and [[testing|installer tests]].
