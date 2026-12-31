# Slopinux Live

Live is a system booted from an ISO image into RAM. It provides a root text console, a desktop with a terminal, [[slopuser]], and [[spam]]. When you power it off, changes stored in RAM are lost. Its ISO can be [downloaded](https://slopinux.github.io/download/) or built with `make live-iso`. `make run-tests-media` boots the disk, installer and Live media through OVMF firmware and checks installation and persistence.

> Anyone with console access can obtain root without a password. Use a private virtual machine without a disk for experiments. Live does not mount disks automatically, but root can write to visible devices. The audio, network and hardware support limits are the same as the development images; see [[building#media|the media targets]].

## Starting

With the ISO and `SHA256SUMS` from the [download page](https://slopinux.github.io/download/):

```sh
grep ' slopinux-live.iso$' SHA256SUMS | sha256sum --check &&
    qemu-system-x86_64 -m 1024 -bios /usr/share/edk2/x64/OVMF.4m.fd \
        -nic none -cdrom slopinux-live.iso
```

To build it yourself, prepare [[building#slopboot|SlopBoot]], UEFI image tools, and [[building#kernel-and-modules|the selected kernel modules]]. Both commands assume OVMF is at the path used in the project. If your host stores the firmware elsewhere, change the `-bios` argument.

```sh
make live-iso &&
    qemu-system-x86_64 -m 1024 -bios /usr/share/edk2/x64/OVMF.4m.fd \
        -nic none -cdrom build/slopinux-live.iso
```

The QEMU window shows the SlopBoot menu. Keys work after the window receives focus.

| Key | Action |
|---|---|
| `T`, `Enter`, or 8 seconds | Shell on `tty1` |
| `V` | Text mode with fuller kernel messages |
| `G` | [[slopgfx|Desktop]] with a terminal running under UID 65534 |

## First commands

On the text console, run `uname -a`, `id`, `ls /bin`, and `slopctl list`. In the graphical terminal, compare the `id` output with that from `tty1`. To return from the desktop to the root console, use `F2` or `Ctrl-Alt-Backspace`. Shut down with `slopctl poweroff` on the root console.

The example starts QEMU without a network card. Live does not configure networking automatically. The presence of `slopnet` in `/bin` does not mean a card driver has been loaded. If you need ready-made NAT and DNS, choose [[running#first-session|make run]].

## Returning to the console after choosing graphics

The desktop needs a keyboard, a mouse reporting relative motion, and a 32-bit XRGB framebuffer. Live waits up to four seconds for input devices. If they fail, it stays in text mode. After connecting devices, try on `tty1`:

```sh
slopgfx info
slopgfx desktop --live terminal
```

## UEFI and media

UEFI x86-64 with Secure Boot disabled is supported. The image contains an EFI partition; simply copying the ISO files to a USB drive will not carry it over. The project tests boot in QEMU with OVMF. Booting on physical hardware remains experimental and requires, among other things, suitable keyboard drivers in the kernel.

Live does not include the installer. To install in QEMU, use the separate `slopinux.iso` image described in the [[installation|installation guide]].

Sources: [Live session scripts](https://github.com/Slopinux/slopinux/tree/22baa53b98cebef6de4372f36e2e04b10abc8808/config/slop/live), [stage10.py](https://github.com/Slopinux/slopinux/blob/22baa53b98cebef6de4372f36e2e04b10abc8808/scripts/stage10.py), [live-iso-test.py](https://github.com/Slopinux/slopinux/blob/22baa53b98cebef6de4372f36e2e04b10abc8808/scripts/tests/live-iso-test.py), [upstream README](https://github.com/Slopinux/slopinux/blob/22baa53b98cebef6de4372f36e2e04b10abc8808/README.md).
