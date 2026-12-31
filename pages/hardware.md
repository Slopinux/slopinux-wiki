# Supported computers
[[Alias:Hardware]]

Slopinux has been tested in about 100 different virtual machines with QEMU. **We have no results from real computers yet**, so this page says what the kernel has drivers for, and what did not work.

## What is needed

| | |
|---|---|
| Processor | x86-64, one or more. Up to 64 are used |
| Firmware | UEFI with **Secure Boot switched off**. An old BIOS does not work |
| Memory | 384 MiB for the installer, 192 MiB for the installed system and for Live |
| Disk | at least 512 MiB and less than 2 TiB, with sectors of 512 bytes, completely empty |

## Disks

Virtio (`vda`), SATA (`sda`), NVMe (`nvme0n1`), SCSI and USB. An installed disk also starts at another controller, because the system finds it by its identifier.

## Network cards

| Works | In |
|---|---|
| `virtio-net` | QEMU, virt-manager, Boxes, Proxmox |
| `e1000`, `e1000e` | VirtualBox, VMware, many PCs |
| `igb`, `igc`, `i82559er`, `r8169` | PCs and servers. `igc` and `r8169` are not tested |

`vmxnet3` (VMware), `pcnet`, `rtl8139`, `ne2k`, `tulip` and USB cards need the kernel `7.4-2`. With an older kernel no `eth0` appears; choose `e1000` in the settings of the virtual machine.

Only the first card, `eth0`, gets an address by itself. There is no Wi-Fi.

## Screen, keyboard and mouse

All graphics cards of QEMU work in text mode and in the [[slopgfx|desktop]], up to 3840×2160 points. Letters are tiny there. Real cards show the picture that the firmware has set up. Keyboards and mice work at PS/2 and USB.

## Not supported

- Hyper-V: its drivers are in the kernel `7.4-2`, but nobody has tried it yet
- Secure Boot, an old BIOS, disks with sectors of 4096 bytes
- sound, Wi-Fi, Bluetooth, suspend with a battery

If something works or does not work on your computer, please [[contributing|tell us]].
