# slopfetch

`slopfetch` displays information about the running system using files, environment variables, and kernel calls. It is available in [[live|Live]] and on the [[installation|disk image]], among others.

## Usage

```sh
slopfetch
slopfetch --no-logo --no-color
slopfetch --version
```

`--no-logo` skips the text graphic. `--color` forces ANSI colors even when redirected, and `--no-color` disables them. By default, color is used on a terminal if `NO_COLOR` does not have a non-empty value. An unknown option exits with status 2.

## Interpreting the fields

| Field | Source and meaning |
|---|---|
| `OS` | `PRETTY_NAME` or `NAME` in `/etc/os-release` or `/usr/lib/os-release`; a fallback name otherwise |
| `Host`, `Kernel` | Machine name and running kernel release from `uname` |
| `Uptime` | Time since boot from `/proc/uptime` |
| `Memory` | `MemTotal` and `MemAvailable` from `/proc/meminfo`, or `MemFree` |
| `CPU` | Processor data from `/proc/cpuinfo`; under QEMU, it reflects the model visible to the guest |
| `Disk` | Usage of the filesystem containing `/`, calculated with `statfs` |
| `User`, `Shell` | User name from the account database for the UID, and shell from `$SHELL`, among other sources |
| `Terminal` | Value of `$TERM`, or terminal availability information |

`n/a` or `unknown` may mean the source file is missing or its format is unrecognized. Bytes outside printable ASCII are replaced with `?`. If a name is displayed with question marks, compare the output with `uname -n`.

## Why the package count differs from spam list

The `Packages` field counts objects with names matching SHA-256 sums in `/var/lib/spam/store`, or in `$HOME/.local/share/spam/store` when there is no system store. The store may contain multiple versions and dependencies used only at build time. Removing a program from a profile does not automatically remove its object.

To determine what is installed in a particular [[spam#scope-and-profile|profile]], use `spam list` and `spam list --system`. For a bug report, `slopfetch --no-logo --no-color` is usually enough; remove user- and machine-identifying data before sharing it.

Sources: [slopfetch repository](https://github.com/Slopinux/slopfetch/tree/655633b631b61b5f01b66ba6d5ba2f0ca364ea3b), [slopfetch fields and limits](https://github.com/Slopinux/slopfetch/blob/655633b631b61b5f01b66ba6d5ba2f0ca364ea3b/docs/slopfetch/README.md). Version 0.1.3 is published in the `core` and `dev` channels.
