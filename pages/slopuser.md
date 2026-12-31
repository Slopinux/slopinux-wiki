# Users and login
[[Alias:Accounts]]
[[Alias:Login]]

`slopuser` and `passwd` manage accounts. It is easiest to practice on a copy of a [[installation|virtual disk]]. Changes in Live disappear after power-off; in `make run`, the `slopuser` tool is not installed. At the December 28, 2026 snapshot, `slopuser`, `getty`, `login` and `passwd` are still developed in the main repository, with their move to a separate repository prepared.

[[#creating-an-account]] · [[#changing-a-password-and-locking]] · [[#login-incorrect]] · [[#check-and-repair]] · [[#rescue-mode]]

## User session

`getty` prepares the terminal, `login` checks the account and password, sets groups and IDs, changes to the home directory, and starts the user's shell. After logging in, check:

```sh
id
whoami
pwd
printf '%s\n' "$HOME" "$SHELL" "$PATH"
```

`exit` ends the session and restores the login prompt. `make run-login` is for experiments with public test accounts. Do not use those accounts' data on your own system. [[installation#first-boot|First disk boot]] asks you to set new passwords.

## Creating an account

On the root console of a disk with the unused name `alice`:

```sh
slopuser check
slopuser add alice
slopuser passwd alice
slopuser check
```

`add` picks UID and GID, creates an account with home directory `/home/alice`, shell `/bin/slopsh`, and an initially locked password. First check that no other user's home directory remains under that name. `slopuser passwd alice` prompts for the new password and confirmation. Enter passwords only at the prompt.

The form `slopuser add alice 1100 1100` explicitly selects both IDs. Before assigning them, make sure they do not belong to other accounts and that no files with that UID remain on the disk. Check group names and IDs with `cat /etc/group`.

## Changing a password and locking

| Command | Who and why |
|---|---|
| `passwd` | Logged-in user: enters the current password, then the new one twice |
| `passwd alice` | Root: sets the named account's password |
| `slopuser lock alice` | Root: blocks password authentication |
| `slopuser unlock alice` | Root: removes the lock from an account with a password |
| `slopuser groupadd team` | Root: creates a group; optional second argument is the GID |
| `slopuser groupdel team` | Root: removes a group if it is not a user's primary group |
| `slopuser del alice` | Root: deletes the account; first check processes and safeguard data |

Locking login does not end existing sessions. After changing account data, the user should log in again. For services with `user = alice`, also check [[slopinit#reloading|reload definitions]], because PID 1 reads identity when loading a service.

A regular user can have at most 256 processes in all sessions together. `root` has no such limit.

When a regular user changes a password, `passwd` limits attempts to enter the old password. After five failures, a pause begins: 30 s, then 60 s, 2 min, 4 min, up to 5 min on further failures. The counter resets, among other cases, after 15 minutes without errors. This mechanism does not apply to root or console login.

## Login incorrect

The message deliberately does not reveal whether an account exists. After failed authentication, `login` waits two seconds. Check the keyboard layout, user name, and account state. From another root session, check `sloplog -u login -n 20`.

If several accounts stop working at once, check the account database. A single malformed line can invalidate reading the whole file.

## Check and repair

`slopuser check` should exit with status 0 and print `slopuser: check: passwd, group and shadow are valid`. On a problem, it prints the file, line number, and cause. Exit code `1` means failure; `2` means an invalid invocation.

| File | Purpose | Typical permissions |
|---|---|---|
| `/etc/passwd` | Names, UID, GID, home directories, and shells | `0644`, root |
| `/etc/group` | Groups and membership | `0644`, root |
| `/etc/shadow` | Authentication data and password expiry | `0600`, root |

Privileged reading requires, among other things, a single hard link and no write access for group or others. Do not publish the contents of `shadow`. `ls -l /etc/shadow` is enough to check metadata.

If the check reports an interrupted operation or leftover temporary files, secure the disk and use `slopuser repair`, then run `slopuser check` again. `repair` completes the recorded transaction and cleans up its remnants. It will not reconstruct an arbitrary corrupted line or password. Attempt state in `/etc/.slopuser.attempts` is separate and not covered by this check.

### Rescue mode

If nobody can log in, an administrator with access to a private console can add the kernel parameter `slop.rescue` once in the boot configuration. This applies to a system where `/init` is already slopinit. Keep existing parameters that identify the filesystem. The SlopBoot menu does not provide a command-line editor.

The rescue shell runs as root without authentication, before reading service definitions. Run `slopuser check`, fix the identified cause, or restore working files from a backup. After a successful check, `exit` continues booting. Remove the parameter before the next boot. Do not leave it in the permanent configuration.

Sources: [account management code](https://github.com/Slopinux/slopinux/tree/22baa53b98cebef6de4372f36e2e04b10abc8808/slopuser), [architecture](https://github.com/Slopinux/slopinux/blob/22baa53b98cebef6de4372f36e2e04b10abc8808/docs/ARCHITECTURE.md), `scripts/tests/login-console-test.py`.
