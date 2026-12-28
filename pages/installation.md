# Installing in a virtual machine

The following procedure creates a persistent system on one empty virtio disk in QEMU. You can also boot a [[#prebuilt-disk-image|copy of the prebuilt disk image]] without going through the installer.

[[#requirements]] · [[#preparing-the-images]] · [[#starting-the-installer]] · [[#first-boot]] · [[#installation-errors]]

> The installer writes to the entire disk `/dev/vda`. Attach only a new image file. Never pass a host physical device to QEMU. Someone at the console during first boot sets both passwords.

## Requirements

- An x86-64 host with QEMU, OVMF, and the [[building#requirements|image-building tools]]. Use a private console. Secure Boot must be disabled; the loader, its configuration and initramfs are unsigned.
- A kernel with built-in EFI stub support, DOS/MBR partitions, virtio PCI and block, ext4, serial console, automatic devtmpfs mounting, and gzip initramfs. Drivers needed to mount `/` must be available before that filesystem can be read.
- An empty disk of **exactly 321 MiB** with 512-byte logical sectors. The EFI partition gets 64 MiB starting at offset 1 MiB; ext4 gets the remaining 256 MiB.
- For the ISO, the [[building#slopboot|SlopBoot submodule]] and the extra UEFI image tools listed in [[building#media|the media targets]]. The kernel must include its boot and disk drivers; the Live ISO also needs the matching modules.

## Preparing the images

On the **host**, in the Slopinux source directory, prepare the [[building#slopboot|SlopBoot submodule]]. Run the following steps in the same host shell. After an error, stop and fix the cause.

```sh
make iso
vm=$(mktemp -d build/vm.XXXXXXXX) || exit 1
printf 'Machine directory: %s\n' "$vm"
truncate -s 321M "$vm/disk.img"
```

Save the printed path. `make iso` creates `build/slopinux.img` and `build/slopinux.iso`. The separately created `$vm/disk.img` becomes the machine disk. **Do not resize an image in use.** For another installation, create a new directory.

## Starting the installer

Define a shell function on the host. If the firmware path on your host differs, adjust `-bios`. The example deliberately provides no network device.

```sh
boot() {
    qemu-system-x86_64 -m 1536 -bios /usr/share/edk2/x64/OVMF.4m.fd \
        -display none -serial stdio -monitor none -nic none \
        -drive "file=$vm/disk.img,format=raw,if=virtio" "$@"
}
boot -cdrom build/slopinux.iso -boot order=d,strict=on
```

1. After booting from the ISO, wait for `Type INSTALL vda to confirm:`. The installer first reads the whole disk and checks that it contains only zeros.
2. Check the disk path passed to QEMU one more time. On the installer console, type exactly `INSTALL vda` and press Enter. Any other answer cancels the operation.
3. Wait for `Installation verified. Remove ISO and boot the disk.` The installer syncs writes, re-reads the disk, and compares it with the image. The machine powers off.
4. In the host terminal, type just `boot`. Without `-cdrom`, QEMU boots from the disk.

## First boot

At `Slopinux setup - new username:`, enter a user name, for example `alice`. Allowed length is 1 to 32 characters. The first character is `a`–`z`; subsequent characters may also be digits or `_`.

Set and confirm the user password first, then the `root` password. Use separate passwords dedicated to this machine only. The configurator replaces `/init` with `slopinit` and hands control over to it. On `Setup failed. Powering off; retry on next boot.`, power the same machine on again. If an account with UID 1000 already exists, the user-name selection step is skipped.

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

## Prebuilt disk image

If you want to go directly to account setup, run the following on the host **instead of** preparing an empty disk and booting from the ISO:

```sh
make image
vm=$(mktemp -d build/vm.XXXXXXXX) || exit 1
cp build/slopinux.img "$vm/disk.img"
```

Define the function from [[#starting-the-installer]] and run `boot` alone. Do not work directly on `build/slopinux.img`: a later image build may replace it.

## Installation errors

| Symptom | What to check |
|---|---|
| `Need a 321 MiB virtio disk with 512-byte sectors.` | `if=virtio`, size `336592896` bytes, 512-byte sectors |
| `Disk not blank or unreadable; refusing install.` | Create a separate empty image. The old one may contain data or a partial write |
| `Installation aborted.` | Read earlier messages. Check that `/dev/vda` is available and the confirmation was exact |
| Installer reappears after installation | Run `boot` without ISO parameters |
| Kernel waits for `/dev/vda2` | Check disk layout, virtio drivers, MBR support, and ext4 support in the kernel |

Sources: [installer](https://github.com/Slopinux/slopinstall/tree/a0b005778c94b4aafb79f232401d300bbd3c1509), [first-boot configurator](https://github.com/Slopinux/slopsetup/tree/7367feaa66916b541d6786dba280e8acf6ed8214), [image creation](https://github.com/Slopinux/slopinux/blob/22baa53b98cebef6de4372f36e2e04b10abc8808/scripts/stage10.py), [media targets](https://github.com/Slopinux/slopinux/blob/22baa53b98cebef6de4372f36e2e04b10abc8808/Makefile). See also [[slopuser|accounts]] and [[testing|installer tests]].
