# Running in QEMU
[[Alias:QEMU]]

The shortest path to a shell is `make run` from the Slopinux directory on the host. QEMU loads the kernel directly and unpacks the filesystem into RAM. You can repeat experiments without installing the system on a disk.

## Run variants

| Host target | Where to type commands | What it starts |
|---|---|---|
| `make run` or `make run-slopsh` | Host terminal, `ttyS0` | Root shell and virtio networking with NAT |
| `make run-login` | Host terminal | Login console with test accounts |
| `make run-vga` | QEMU window, `tty1` | Shell on VGA; kernel messages remain on the serial port |
| `make run-vga-login` | `tty1` and `ttyS0` | Two independent login prompts |
| `make run-gfx` | Host terminal first | Shell controlling [[slopgfx|graphics]] in the QEMU window |
| `make run-test` | Host terminal | Short boot test with `slophello` |

`make run-slophello` runs a minimal test program. After `Slopinux slophello: boot ok`, the machine powers off. This helps distinguish a kernel boot problem from a service problem. `make run-test-slopinit` runs the service self-test, and `make run-tests` runs the QEMU suites described in [[testing]].

## First session

After [[building|preparing the host]], run `make run` on it. Among the messages, expect `slopinit: boot (pid 1)`, then `slopinit: boot complete (4 unit(s))` and `slopsh$`. From that point on, type commands in the guest.

```sh
whoami
uname -r
slopctl list
slopnet check
```

`whoami` should print `root`. The `$` sign is part of the default [[slopsh]] prompt even for UID 0. `uname -r` shows the kernel version QEMU booted.

| Unit | Usual state after boot | Meaning |
|---|---|---|
| `logger` | `running` | The [[sloplog|journal]] is running |
| `modules` | `exited` | Module loading finished |
| `network` | `exited` | Address, route, and DNS setup finished |
| `shell` | `running` | An interactive console is open |

Both exited services are one-shot tasks. Check `slopctl status network`: on success, the `exit` field is `0`. The shell being present does not prove that [[slopnet|network]] configuration succeeded. In the development image, the default network is IPv4 `10.0.2.15/24`, gateway `10.0.2.2` and DNS `10.0.2.3` over QEMU NAT, with no inbound port forwarding. Network failure is reported while leaving the shell available for diagnosis.

## What the image contains

Check `ls /bin`. In `make run`, available tools include [[slopbox]], `slopctl`, `sloplog`, and `slopnet`. To use `spam` or `slopuser`, choose [[live|Live]] or a [[installation|disk image]]. `slopfetch` is a package. Building an additional program into `build/bin/` on the host does not copy it into the guest automatically.

Every `make run` session starts from the archive `build/run-initramfs.cpio`. Files created in the guest disappear after shutdown, even if you write them in `/etc` or `/home`. The console log remains on the host in `build/logs/`. Avoid entering secrets during experiments. The plain `slopsh-initramfs.cpio` stays kernel-independent for image checks and reproducibility; the default `make run` development image includes slopnet and requires the drivers of the kernel, which are built into the default one.

## VGA and graphics images

`make run-vga` boots `vga-initramfs` with slopsh on `tty1` and a serial kernel log; `make run-vga-login` puts getty/login on both `ttyS0` and `tty1`. `make run-test-vga` and `make run-test-vga-shell` are their headless QMP tests.

`make run-gfx QEMU_DISPLAY=gtk` boots the dedicated `gfx-initramfs` with the kernel’s `bochs`, `i8042`, `atkbd`, `evdev` and `psmouse` drivers and devpts, leaving a serial root shell. At that prompt run `slopgfx desktop`, `slopgfx desktop files pad` or `slopgfx desktop terminal`. `F2` or `Ctrl-Alt-Backspace` ends a session and goes back to tty1; Esc goes to the program. Default images do not load graphics modules or include `slopgfx`. See [[slopgfx]] for commands, shortcuts, the terminal and troubleshooting.

For a persistent test system, `make stage6-root-image` builds a reproducible 256 MiB ext4 root on virtio. `make run-test-stage6-system` boots it twice to check login, accounts, per-user services and journal persistence; see [[testing#data-persistence]]. For real UEFI media, use [[live]] or [[installation]].

## Acceleration and display

The startup script uses KVM when its availability test succeeds. Otherwise it uses slower TCG emulation. The chosen mode appears on the line `run: accelerator:`. To compare behavior without KVM, run `make run QEMU_ACCEL=tcg` on the host. CI requires KVM; runners probe KVM before selecting it, with TCG as fallback.

For variants with a window, you can choose `QEMU_DISPLAY=gtk` or `QEMU_DISPLAY=sdl`, provided QEMU has the respective module. `QEMU_DISPLAY=none` hides the window; with a shell only on VGA, it is not convenient to use.

## Shutdown

On the root console, type `slopctl poweroff`. Wait for `slopinit: powering off` and the return to the host shell. In `make run`, the message `shell did not stop, sending SIGKILL` may appear during a normal shutdown: the interactive shell ignores SIGTERM, and the unit has one second to finish.

`exit` or `Ctrl-D` on an empty line closes only the shell. The `shell` unit has `restart = always`, so the prompt returns after a moment. The emergency sequence `Ctrl-A`, then `X` terminates QEMU in `-nographic` mode. With a writable disk attached, interrupting the machine risks data loss.

Sources: `Makefile` (`run` target), [run-qemu.sh](https://github.com/Slopinux/slopinux/blob/f672113e8cc1badd79f61d78aa80b19c1a06cee9/scripts/run-qemu.sh), [initramfs creation](https://github.com/Slopinux/slopinux/blob/f672113e8cc1badd79f61d78aa80b19c1a06cee9/scripts/make-slopinit-initramfs.sh), [development image services](https://github.com/Slopinux/slopinux/tree/f672113e8cc1badd79f61d78aa80b19c1a06cee9/config/slop/services-run/available).
