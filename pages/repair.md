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

If the system does not start since an upgrade or a removal, go back to the packages from before. First look at the states that SPAM has kept:

```sh
spam --sysroot /mnt history
```

The newest state is at the top. Each line has the ID of the state, the number of its packages and the change that led to it. Find the change after which the system did not start any more, and take the state **below** it. Put its ID in the place of `g-ID`. The first command only shows what would change:

```sh
spam --sysroot /mnt rollback g-ID --dry-run
spam --sysroot /mnt rollback g-ID
spam --sysroot /mnt check
```

Read the list of the first command: the package with the missing program has to come back in it. Do not leave the ID out. Without one, `rollback` undoes only the last change, which may be a harmless later one, and a second `rollback` [[spam#rolling-back-changes|undoes the first]].

`check: PASS` means that every file of the packages in this state is complete. SPAM cannot know that a program is missing if no package in the state has it. If the system still does not start, repeat this with an older state.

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
