# When the system does not start
[[Alias:Repair]]
[[Alias:Rescue]]

The [[live|Live ISO]] can mount the disk of an [[installation|installed system]] and change it. Nothing on the disk runs meanwhile, so you can also repair a system in which nobody can log in.

[[#starting-live-with-the-disk]] · [[#going-back-to-earlier-packages]] · [[#a-wrong-service-file]] · [[#an-unfinished-installation]]

> Copy the disk image first: `cp disk.img disk.copy`. Do not start Live while the machine with the same disk is running.

## Starting Live with the disk

On the host, with the disk image as a second drive:

```sh
qemu-system-x86_64 -m 1024 -bios /usr/share/edk2/x64/OVMF.4m.fd -nic none \
    -drive file=slopinux-live.iso,media=cdrom,if=none,id=live -device ide-cd,drive=live,bootindex=0 \
    -drive file=disk.img,format=raw,if=virtio
```

`bootindex=0` is important: without it the firmware starts the disk. The menu of Live has `Live` in its title. Press `T` or Enter there for text mode. On a real computer choose the USB stick or DVD in the boot menu of the firmware.

In Live, mount the second partition. On another controller the disk is `sda2` or `nvme0n1p2`; `ls /sys/block` shows the disks.

```sh
mkdir -p /mnt
mount -t ext4 /dev/vda2 /mnt
```

When you have finished, always write everything back and switch Live off:

```sh
umount /mnt
slopctl poweroff
```

## Going back to earlier packages

If the system does not start since an upgrade or a removal, go back to the packages from before:

```sh
spam --sysroot /mnt history
spam --sysroot /mnt rollback
spam --sysroot /mnt check
```

`check: PASS` means that every file of the packages is complete again.

## A wrong service file

A service that cannot start says why in the journal, and `slopctl status NAME` shows it. If you cannot log in, look at the files from Live:

```sh
ls /mnt/etc/slop/services/enabled
cat /mnt/etc/slop/services/available/getty-vga.conf
```

`enabled` has links to the files in `available`. To switch a service off, remove its link:

```sh
rm /mnt/etc/slop/services/enabled/NAME.conf
```

Never remove `logger`, `passwd` or the two `getty` services. [[slopinit]] describes the lines of a file.

## An unfinished installation

If the installation was interrupted, the disk does not start, and the firmware says that it has found nothing to boot. Make an empty disk again and repeat the [[installation]]. The installer refuses a disk that is not empty, so it cannot go on where it stopped.
