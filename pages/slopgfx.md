# The slopgfx desktop
[[Alias:Graphics]]
[[Alias:Desktop]]

`slopgfx` is the display workstream’s framebuffer tooling and experimental desktop. It writes pixels through the kernel’s fbdev and DRM interfaces without linking a graphics library. It provides image viewing, drawing demos, simple windows and a compositor with a terminal.

At the December 31, 2026 snapshot, `slopgfx` is developed in [its own repository](https://github.com/Slopinux/slopgfx) and recorded there as integration-tested. Version 0.1.2 is published in the `core` and `dev` channels. The desktop has a taskbar and Apps menu, text fields, a file browser, a notes editor, a clipboard, a wallpaper and an optional login. The image tools read PNG, BMP and PPM.

Two images include `slopgfx`: the dedicated `gfx-initramfs` and the [[live|Live ISO]]. The default images, the installer and the installed disk do not. This is an experimental, single-display desktop, not a replacement for the text console.

## Starting

On the host, run `make run-gfx QEMU_DISPLAY=gtk`. A QEMU window opens. The graphics initramfs loads QEMU’s `bochs-drm`, input modules and devpts, and leaves a serial root shell in the **terminal running make**. Enter the initial commands there:

```sh
slopgfx info
slopgfx desktop terminal
```

`info` reports resolution, bits per pixel, and the framebuffer stride. After opening the terminal window, click the QEMU screen and type `id`. In the demo session, the graphical shell runs as UID 65534 with `HOME=/`, `PATH=/bin`, and `TERM=slopterm`. The serial shell remains a root session.

`make run-test-gfx` is the headless QEMU integration suite with QMP, screenshots, input and a clean poweroff. Press `F2` or `Ctrl-Alt-Backspace` to leave a desktop session and return to the console. In Live, press `G` in the SlopBoot menu to start the desktop or run `slopgfx desktop --live terminal` from the console after connecting devices.

The desktop needs an active, unused `tty1` console, `root`, a keyboard and a mouse or tablet, and a 32-bit XRGB8888 `/dev/fb0` framebuffer with resolution from 640×480 to 4096×2160.

## Commands

| Command | Purpose |
|---|---|
| `info`, `mode` | Report the framebuffer mode and whether the active VT is in text or graphics mode |
| `clear RRGGBB` | Fill the screen with a packed 24-bit colour; `--hold SECONDS` keeps graphics mode for up to 3600 s |
| `image FILE` | Show a PNG, BMP or P6 PPM image, centred and clipped. `--fit` or `--scale 1..16` resize it and `--background` sets the colour behind transparent pixels |
| `view FILE` | Open an image in a keyboard viewer with zoom and panning |
| `text [--] TEXT` | Draw centred printable ASCII with an original 5×7 font; `--color`, `--scale 1..16` and literal newlines are supported |
| `demo` | Draw eight vertical colour bars and a diagonal line |
| `desktop` | Run the supervised compositor and start one or two apps: `counter`, `palette`, `bars`, `terminal`, `fields`, `files` or `pad` |
| `login` | Ask for a user and password, then open a terminal as that user (graphics image only) |
| `bench` | Run the 10-second synthetic drag benchmark; add `--kms` for page-flip presentation |

The framebuffer path expects 32 bpp XRGB8888 from the driver and refuses unsupported formats. Images are bounded to 16,777,216 pixels / 64 MiB. PNG support covers non-interlaced 8-bit files, and BMP support covers uncompressed 24- and 32-bit files. The `text` font covers 95 printable ASCII glyphs in 6×8 cells; it has no kerning, wrapping or anti-aliasing.

## Desktop and shortcuts

At the serial prompt, `slopgfx desktop` starts two independent Counter windows, and `slopgfx desktop files pad` opens the file browser and the notes editor. Up to six windows fit in a session; start more from the Apps menu or with F1. Unknown names or extra arguments exit 2 before taking the VT.

**Left Alt** activates desktop shortcuts. After the last window is closed, you can open another from the Apps menu.

| Shortcut | Action |
|---|---|
| `F1` | Open Apps; choose an item with arrows and Enter |
| `Alt-T` | New terminal |
| `Alt-Tab` | Move to the next visible window |
| `Alt-1` to `Alt-6` | Select or restore a window; press again to minimize it |
| `Alt-F9`, `Alt-F10` | Minimize or toggle maximize |
| `Alt-F4` | Close the active window |
| `Esc` | Close an open menu; everywhere else it goes to the program |
| `F2`, `Ctrl-Alt-Backspace` | End the desktop and return to the console. It asks first if SlopPad has unsaved text |

Every keyboard, mouse and tablet works, also one that is plugged in later. **CAPS** and **NUM** beside Apps show Caps Lock and Num Lock; the lights of the keyboard do not follow them here.

Drag the title bar to move a window, or the white bottom-right corner to resize it. The six-window limit includes minimized processes. Window controls are implemented with these keyboard shortcuts; the taskbar also selects windows.

Clients receive sealed shared drawing buffers and private sockets, not framebuffer or input device descriptors. The compositor provides focus, damage tracking, resize, maximise, bounded close, scoped `slopui` automation and optional event-driven DRM/KMS page flips with explicit fbdev fallback.

## Terminal and Polish characters

`slopgfx desktop terminal terminal` opens two separate PTY sessions. `exit` or `Ctrl-D` on an empty line closes the current terminal. `Shift-Page Up` and `Shift-Page Down` scroll through up to 256 lines of screen history. Typing brings you back to the live output.

Use right Alt with `a c e l n o s x z` to type `ą ć ę ł ń ó ś ź ż`. Shift produces uppercase letters. Try `echo Łódź`. Characters outside the supported set may appear as `?`. The terminal does not compose double-width characters.

The terminal runs [[slopsh]] in a PTY window as uid 65534 with `PATH=/bin`, `HOME=/` and `TERM=slopterm`. `Alt-T` opens another. It shows UTF-8 text in Latin-1 and Polish letters, arrows, box drawing and block characters, has 16 colours and 256 lines of scrollback, and reflows wrapped lines on resize. There is no clipboard or mouse reporting.

## Applications

- **SlopFiles** (`slopgfx desktop files`) starts in `/`. Arrows move the selection, Enter opens a directory, Backspace goes up, and F5 refreshes. The program displays metadata and does not follow symbolic links. `partial` may indicate, among other things, that the 512-entry limit was exceeded. It is read-only.
- **SlopPad** (`slopgfx desktop pad`) opens an empty note. `Ctrl-S` saves a new copy at `/tmp/pad-PID-N.txt`; the name is shown in the status bar. The limit is 128 lines of 1000 characters; longer text goes on in the next line. The program does not reopen a saved note, and it does not ask when you close only its window. It asks when you end the desktop. Copies in `/tmp` disappear after a restart.
- **Text Fields** (`slopgfx desktop fields`) provides two single-line editors. Copy, cut and paste work between Text Fields and SlopPad windows.
- **Counter and Palette** (`slopgfx desktop counter palette`) show two independent processes with buttons and colour swatches. **Bars** (`slopgfx desktop bars`) opens the framebuffer demo in a window.

## Images

In the `run-gfx` image, exit the desktop and run in the serial console:

```sh
slopgfx image /etc/slop/test.ppm --fit --hold 5
slopgfx view /etc/slop/alpha.png --background 0000ff
```

`image` displays an image for a set time. `view` opens one PNG, BMP, or PPM P6 file. In the QEMU window, use `F` to fit, `1` for 1:1 scale, `+` and `-` to change zoom, arrows to pan, `H` to hide the description, and `Q` to exit.

## Graphical login

Run `slopgfx login` at the serial prompt of the graphics image. The test account is `alice` with the password `secret`. The password is checked by `login-verify`, a separate program from the `slopuser` package that only root can run, and the terminal then runs as that user. Programs in the session cannot gain privileges, so change passwords from a console login. The image also has a root serial shell, so this prompt tests the login and does not lock the machine.

## Scripted controls

Only the explicitly selected window can receive a scoped automation grant. Run a trusted [[slopsh]] command with `--control N SCRIPT` or `--observe N SCRIPT`; the grant expires after 30 seconds, on target exit or teardown, and `F8` revokes it. The amber panel shows the selected window and whether it is Read or Act.

```sh
slopgfx desktop --control 1 'slopui press counter/main/increment'
slopgfx desktop --observe 2 'slopui inspect'
```

`slopui` offers `inspect`, `get`, `set`, `wait`, `press` and `click` against stable control IDs such as `counter/main/increment` and `fields/main/first`. Counter, Text Fields, SlopFiles and SlopPad accept grants; `--observe` allows only reading. Waits use subscribe-and-wait rather than polling. Presses can carry `--generation N`; timeouts default to 2000 ms and accept 1–10000 ms as the last option. Exit 0 means success; 1 means denied, disabled, stale, timeout or unknown outcome; 2 means invalid syntax or selector. Even an explicitly selected script is trusted code running as the unprivileged display user.

## KMS and benchmark

`slopgfx desktop --kms` opens `/dev/dri/card0`, requires one active CRTC matching the fbdev mode, creates two scanout buffers and requests event-driven page flips. A setup or first-submit failure falls back explicitly to unsynchronised fbdev; a lost flip event during operation ends the session rather than guessing which buffer is free. `F2` restores the original framebuffer and text console.

`slopgfx bench` drives 600 synthetic mouse reports at 60 Hz for ten seconds over eight retained images and reports copied pixels, renderer CPU time, composition latency and synthetic input-to-copy latency. `--kms` adds input-to-event timing and uses flip completions instead of copy completion. The recorded 2026-12-17 KVM measurements on QEMU bochs-drm at 1280×800 had no late frames and a p95 input-to-event time under two 60 Hz refresh periods; timings vary by host and are not a CI pass gate.

Limits remain: one active CRTC matching fbdev, no vsync on the default fbdev path and no GPU rendering. SIGINT/SIGTERM restore text mode, but a `SIGKILL`ed supervisor can leave the VT in graphics mode.

## Compatibility labs

These are separate Linux-host experiments in the `slopgfx` repository, not guest services or a general Linux application layer:

- `make slopgfx-test-run` exercises the private client protocol and compositor inside the host test suite.
- `make gfx-wayland-test` runs a separate Linux Wayland client (host `libwayland-client`, `wayland-scanner` and stable `xdg-shell.xml`) against a narrow generated protocol subset: one surface, a reusable 4 MiB memfd pool, full damage, one callback and pointer input.
- `make gfx-x11-test` runs a separate Linux XCB client against a narrow request subset with one window, GC, 32-bit ZPixmap PutImage, Expose and WM_DELETE_WINDOW. Each peer has its own ID space; the normal suite kills a bridge and confirms a new one works on the same native desktop.
- The local companion prototype sends a first full frame, then only bounded damaged rectangles and a local click over a private stream. A third identical client commit receives no extra rectangle or click. There is no guest Wayland/X11 socket, remote transport, toolkit support or shared-memory handle export.

These host labs need optional host libraries and are not part of the default website build or QEMU boot. See the [upstream compatibility section](https://github.com/Slopinux/slopgfx/blob/71814503708a3e5350490b6cab425390d4de2bba/docs/slopgfx/README.md#linux-compatibility-lab) for the exact accepted requests and limits.

## Walkthrough and troubleshooting

Use this first if you are new to the graphics image:

```sh
slopgfx info
slopgfx desktop terminal
slopgfx desktop files pad
slopgfx image /etc/slop/test.ppm --fit --hold 5
```

If `/dev/fb0` is missing, check `slopctl status modules-gpu` and `dmesg` in the graphical image. For device problems, compare `ls /dev/input` with the result after restarting `make run-gfx`. `make run-vga` starts a different, text-only image. `slopgfx desktop --kms` additionally needs a suitable DRM device; start with plain `desktop`.

## Tests and limits

In the `slopgfx` repository, `make slopgfx-test-run` (in `make check`, normal and UBSan builds) covers colour packing, fills, rectangles, lines, image decoding, blitting, the font table, text metrics and rendering, the hold clock, terminal and Bars behaviour, alternating scanouts, script grants, deterministic display lifetimes, resize tokens, damage and window restore. In the main repository, `make run-test-gfx` (in `make run-tests`) boots the graphics image and uses QMP screenshots and input to check rendering, VGA/VT restoration, desktop interaction, resizing and maximise, close and timeout recovery, Ctrl-Z, Counter controls, slopsh automation and revocation, Bars, the PTY terminal, graphical login, both benchmarks and KMS fallback and teardown.

Upstream records these remaining limits: six windows, a single active CRTC matching fbdev, XRGB8888 only, a small set of glyphs of one cell each, trusted scripts, root-only `/dev/fb0`, no public application protocol, and text mode is not restored if the supervisor is killed. See [upstream status](https://github.com/Slopinux/slopgfx/blob/71814503708a3e5350490b6cab425390d4de2bba/docs/slopgfx/STATUS.md) and [display workstream gates](https://github.com/Slopinux/slopinux/blob/f672113e8cc1badd79f61d78aa80b19c1a06cee9/docs/ROADMAP.md#delivery-gates).

Sources: [slopgfx manual](https://github.com/Slopinux/slopgfx/blob/71814503708a3e5350490b6cab425390d4de2bba/docs/slopgfx/README.md), [slopgfx status](https://github.com/Slopinux/slopgfx/blob/71814503708a3e5350490b6cab425390d4de2bba/docs/slopgfx/STATUS.md), [graphics service configuration](https://github.com/Slopinux/slopinux/tree/f672113e8cc1badd79f61d78aa80b19c1a06cee9/config/slop/services-gfx/), and [Live configuration](https://github.com/Slopinux/slopinux/tree/f672113e8cc1badd79f61d78aa80b19c1a06cee9/config/slop/live/).
