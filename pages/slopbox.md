# slopbox

slopbox contains the basic tools in one program. In the Slopinux image, names such as `/bin/ls` are usually links to `slopbox`. The supported option set is smaller than in GNU tools.

## Help and command selection

```sh
readlink /bin/ls
slopbox --help
slopbox ls --help
ls -l /etc
```

The first command should print `slopbox`. `slopbox NAME` lets you invoke a tool even when the corresponding link is not installed in a given image. Use `--help` as the sole tool argument. `df -h` selects human-readable units, while `echo --help` prints the text `--help`.

## Files and directories

| Task | Example |
|---|---|
| Current directory and hidden files | `pwd`, `ls -a -l` |
| File metadata or a link target | `stat /bin/slopbox`, `readlink /bin/ls` |
| A new directory and file | `mkdir -p /tmp/test`, `touch /tmp/test/data` |
| Copy and rename | `cp /tmp/test/data /tmp/test/copy`, `mv /tmp/test/copy /tmp/test/archive` |
| Change mode | `chmod 600 /tmp/test/data` |
| Search for files | `find /etc/slop -name '*.conf' -type f` |

`cp` takes a source and destination, optionally with `-p`. There is no recursive copy. `chmod` accepts a numeric mode such as `755`. `find` supports `-type f`, `-type d`, `-type l`, and `-name`. To include links under `services/enabled`, omit `-type f`.

## Text filtering

```sh
grep -F -n 'exec = ' /etc/slop/services/available/*.conf
cut -d : -f 1 /etc/passwd
ls /bin | sort | head -n 5
```

`grep` searches for fixed text. For a pattern containing regular-expression characters such as a dot, use `-F`. `grep -F '^root:'` also searches for a literal `^`. To extract user names, `cut` as above is a better fit.

| Command | Selected options |
|---|---|
| `grep` | `-i` ignore case, `-v` invert match, `-n` line numbers, `-c` count, `-l` file names, `-q` no output |
| `cut` | `-d` delimiter, `-f` fields, `-b` bytes, `-c` characters, `-s` skip lines without a delimiter |
| `head`, `tail` | `-n N` selects the first or last N lines |
| `wc` | `-l` lines, `-w` words, `-c` bytes |
| `sort` | `-n` numeric, `-r` reverse, `-u` unique |
| `uniq` | `-c` with counts, `-d` only duplicated, `-u` only unique |
| `tee` | Prints and writes at once; `-a` appends to the file |

`uniq` collapses only adjacent duplicates. Sort lines first to count all occurrences:

```sh
printf 'cat\ndog\ncat\n' | sort | uniq -c
```

```text
      2 cat
      1 dog
```

`sort -n` compares an initial decimal number, without exponent notation. For strings containing control characters, use `printf` with a fixed format such as `printf '%s\n' "$text"`.

## Processes and disk space

`ps -e` reads `/proc` and shows the process name from the `comm` field. To inspect jobs in the current shell, [[slopsh#jobs-and-pipelines|jobs]] is useful. `kill -0 PID` checks existence and permission without sending a terminating signal. Manage services through [[slopinit|slopctl]] to account for restart policies.

`df -h / /tmp` shows filesystem usage for the given paths. The name column displays the path passed to the command. To determine actual mount points, use `cat /proc/mounts`. `mount` expects a source and target; it does not list mounts or read `fstab`.

## Clock, disk and screen

| Task | Example |
|---|---|
| Set the clock, as `root` and in UTC. Without `-u` the time is local time | `date -u -s "2027-01-15 18:30:00"` |
| Write everything to the disk now, for example before a USB stick is pulled out | `sync` |
| Empty the screen, also after a binary file has upset it | `clear` |

A system that was installed before these commands existed has no names for them in `/bin`. Use `slopbox sync` and `slopbox clear` there.

## Binary data

```sh
hexdump -C -n 16 /bin/slopbox
xxd -l 16 /bin/slopbox
printf 'abc' | base64
printf 'YWJj\n' | base64 -d
```

The first ELF bytes are `7f 45 4c 46`. `base64` encodes the three bytes `abc` as `YWJj`. Decoding does not add a trailing newline. To search a file for readable text fragments, use `strings -n 8 FILE`.

Sources: [slopbox repository](https://github.com/Slopinux/slopbox/tree/32fbaf32e53818338a2f92ca8aa778dec4f33aeb), [documented command subsets](https://github.com/Slopinux/slopbox/blob/32fbaf32e53818338a2f92ca8aa778dec4f33aeb/docs/slopbox/DECISIONS.md#d-022--stage-4-5-commands-use-narrow-documented-subsets), [slopbox status](https://github.com/Slopinux/slopbox/tree/32fbaf32e53818338a2f92ca8aa778dec4f33aeb/docs/slopbox), and the main [SLOPBOX files](https://github.com/Slopinux/slopinux/tree/22baa53b98cebef6de4372f36e2e04b10abc8808/slopbox). See [[testing]] for the suites.
