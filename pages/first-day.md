# First day
[[Alias:First steps]]

You have [[installation|installed Slopinux]] and see `login (tty1):` or `login (ttyS0):`. This page has what people look for first.

[[#switching-off]] · [[#updates-and-programs]] · [[#text-files-without-an-editor]] · [[#users-and-passwords]] · [[#clock-and-time-zone]] · [[#what-is-not-there-yet]]

## Switching off

Log in as `root` and type:

```sh
slopctl poweroff
```

`slopctl reboot` starts the machine again. Only `root` can do both, and there is no `su` or `sudo`: type `exit` and log in as `root`. The power button of a computer or virtual machine also switches it off, and Ctrl-Alt-Del restarts it, but not while the [[slopgfx|desktop]] is open. All of these stop the services and write your files to the disk first. [[slopinit]] says what a second Ctrl-Alt-Del does.

Do not just close the window of a virtual machine: what was saved in the last half minute can be lost. `sync` writes everything to the disk at once.

## Updates and programs

As `root`, with a network:

```sh
spam update
spam upgrade
spam search slop
spam install slopcc
```

`spam update` asks for new versions, `spam upgrade` installs them, `spam search` looks for names and `spam install` adds a program for all users. `spam remove NAME` takes it away, and `spam rollback` goes back to the packages before the last change. More is in [[spam|SPAM]] and [[repositories]].

## Text files without an editor

There is no text editor for the console yet. A new file, up to the line `END`:

```sh
cat > notes.txt <<'END'
first line
second line
END
```

`>>` instead of `>` adds lines at the end. To change a line, print the file with `cat notes.txt`, and write it again. The [[slopgfx|desktop]] has SlopPad, a small editor for notes.

`cp notes.txt notes.old` keeps the old version. Do that before you change a file in `/etc`: a wrong file there can keep the system from starting a service. [[repair]] helps then.

## Users and passwords

Your own password:

```sh
passwd
```

As `root`, a new user with a home directory, and a password for that user:

```sh
slopuser add bob
slopuser passwd bob
```

[[slopuser]] has the other commands.

## Clock and time zone

`date` shows the local time, which is UTC until you set a time zone. `date -u` always shows UTC. The clock comes from the computer. If it is wrong, `root` can set it in UTC:

```sh
date -u -s "2027-01-15 18:30:00"
```

Without `-u` the time that you give is local time. In a virtual machine with KVM the new time lasts only until the next start, because the machine then takes the clock of its host.

For local time set `TZ` in your session, with a rule and not with a name. This is central Europe:

```sh
export TZ=CET-1CEST,M3.5.0,M10.5.0/3
date
```

A name such as `Europe/Warsaw` is not known here and silently gives UTC.

## What is not there yet

- a text editor for the console, `man`, and a pager such as `less`
- a program to download files, such as `curl`. SPAM downloads only packages
- another keyboard layout than the American one in the console. The desktop has [[slopgfx#terminal-and-polish-characters|Polish letters]]
- Wi-Fi, sound, and printing

If a page of this wiki names a command that you do not have, it is probably a package or part of another image: look with `ls /bin` and `spam search`.
