# The slopgfx desktop

slopgfx provides display output and simple windows in Slopinux. For a first try, choose a QEMU graphical display or press `G` in the [[live|Live]] menu.

## Starting

On the host, run `make run-gfx QEMU_DISPLAY=gtk`. A QEMU window opens. Enter the initial commands in the **terminal running make**, at the guest prompt:

```sh
slopgfx info
slopgfx desktop terminal
```

`info` reports resolution, bits per pixel, and the framebuffer stride. After opening the terminal window, click the QEMU screen and type `id`. In the demo session, the graphical shell runs as UID 65534 with `HOME=/`, `PATH=/bin`, and `TERM=slopterm`. The serial shell remains a root session.

The desktop needs an active, unused `tty1` console, root access to input and evdev keyboard/mouse devices, and a 32-bit XRGB8888 `/dev/fb0` framebuffer with resolution from 640×480 to 4096×2160.

## Windows and shortcuts

**Left Alt** activates desktop shortcuts. After the last window is closed, you can open another from the Apps menu.

| Shortcut | Action |
|---|---|
| `F1` | Open Apps; choose an item with arrows and Enter |
| `Alt-T` | New terminal |
| `Alt-Tab` | Move to the next visible window |
| `Alt-1` to `Alt-6` | Select or restore a window; press again to minimize it |
| `Alt-F9`, `Alt-F10` | Minimize or toggle maximize |
| `Alt-F4` | Close the active window |
| `Esc` | Close an open menu, or exit the desktop when no menu is open |
| `F2` | End the graphical session and switch consoles; in Live, return to the root shell |

Drag the title bar to move a window, or the white bottom-right corner to resize it. The six-window limit includes minimized processes. If a new program does not open, close an unused window.

## Terminal and Polish characters

`slopgfx desktop terminal terminal` opens two separate PTY sessions. `exit` or `Ctrl-D` on an empty line closes the current terminal. `Shift-Page Up` and `Shift-Page Down` scroll through up to 256 lines of screen history. Typing brings you back to the live output.

Use right Alt with `a c e l n o s x z` to type `ą ć ę ł ń ó ś ź ż`. Shift produces uppercase letters. Try `echo Łódź`. Characters outside the supported set may appear as `?`. The terminal does not compose double-width characters.

## Applications

- **SlopFiles** (`slopgfx desktop files`) starts in `/`. Arrows move the selection, Enter opens a directory, Backspace goes up, and F5 refreshes. The program displays metadata and does not follow symbolic links. `partial` may indicate, among other things, that the 512-entry limit was exceeded.
- **SlopPad** (`slopgfx desktop pad`) opens an empty note. `Ctrl-S` saves a new copy at `/tmp/pad-PID-N.txt`; the name is shown in the status bar. The limit is 128 lines of 64 cells. The program does not reopen a saved note and does not ask to save on close. Copies in `/tmp` disappear after a restart.
- **Counter and Palette** (`slopgfx desktop counter palette`) show two independent processes. `slopgfx desktop bars` opens a color demo.

## Images

In the `run-gfx` image, exit the desktop and run in the serial console:

```sh
slopgfx image /etc/slop/test.ppm --fit --hold 5
slopgfx view /etc/slop/alpha.png --background 0000ff
```

`image` displays an image for a set time. `view` opens one PNG, BMP, or PPM P6 file. In the QEMU window, use `F` to fit, `1` for 1:1 scale, `+` and `-` to change zoom, arrows to pan, `H` to hide the description, and `Q` to exit.

## Troubleshooting

If `/dev/fb0` is missing, check `slopctl status modules-gpu` and `dmesg` in the graphical image. For device problems, compare `ls /dev/input` with the result after restarting `make run-gfx`. `make run-vga` starts a different image. `slopgfx desktop --kms` additionally needs a suitable DRM device; start with plain `desktop`.

Sources: [slopgfx manual](https://github.com/Slopinux/slopinux/blob/1a2d7274/docs/slopgfx/README.md) (Desktop, Terminal, SlopPad, SlopFiles), `config/slop/services-gfx/`, `config/slop/live/`.
