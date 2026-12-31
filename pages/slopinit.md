# slopinit
[[Alias:Services]]

slopinit is the PID 1 process. It mounts filesystems needed for boot, reads service definitions, starts services in dependency order, and supervises their processes. Use `slopctl` for control.

`slopinit` and `slopctl` are developed in [their own repositories](contributing#repositories); version 0.1.2 is published in the `core` and `dev` channels. The owner’s rule forbids heap allocation in PID 1, but slopinit still allocates while forwarding journal entries, setting up the default environment and loading units; removing that is open work. See [[architecture#services-and-logs|services and logs]].

[[#service-state]] · [[#custom-service]] · [[#definition-format]] · [[#dependencies]] · [[#reloading]]

## Service state

In the guest, as **root**, run:

```sh
slopctl list
slopctl status logger
```

The output of `list` includes name, state, autostart information, PID, and description. `status` reports `name`, `state`, `enabled`, `pid`, `exit`, and `description` fields. `pid=0` means no service process is running. For a one-shot task, the expected result is `state=exited` and `exit=0`.

| Command | Effect |
|---|---|
| `slopctl start NAME` | Starts the service in the current system |
| `slopctl stop NAME` | Stops the service and its process group |
| `slopctl restart NAME` | Stops and starts the service again |
| `slopctl enable NAME` | Enables autostart |
| `slopctl enable --now NAME` | Enables autostart and starts the service |
| `slopctl disable NAME` | Removes the autostart entry; use `stop` too for immediate shutdown |
| `slopctl reload` | Re-reads definitions and applies changes |
| `slopctl poweroff`, `slopctl reboot` | Powers off the system or requests a reboot |

The power button does the same as `slopctl poweroff`, and Ctrl-Alt-Del the same as `slopctl reboot`. While the [[slopgfx|desktop]] is open, Ctrl-Alt-Del does nothing: leave it first with `F2`. After a mistake in a file `slopctl status NAME` says what is wrong, and `slopctl reload` leaves a running service as it is. If no login works because of such mistakes, slopinit starts a login for `root` on each console, so the files can be repaired.

Wait for the normal restart whenever you can, also if a service needs a minute to stop. A second Ctrl-Alt-Del is only for a shutdown that does not end: from the moment that the console says so, it restarts at once. **It can lose data**: what services write while they stop, and on a slow disk also files that you saved shortly before the first Ctrl-Alt-Del, because slopinit waits only three seconds for the disk.

The client connects to `/run/slop/control.sock` (mode `0600`). In a graphical window running as a regular user, permission denial is expected. Check `id`. Do not change socket permissions to bypass the denial.

## Custom service

The following example can be completed in a fresh [[running#first-session|make run]] session. The service writes one line to the journal and exits. If `test.conf` already exists, choose another name.

```sh
cat > /etc/slop/services/available/test.conf <<'EOF'
description = Journal test
exec = /bin/echo
arg = wiki-ok
type = oneshot
restart = no
after = logger
console = no
EOF
slopctl reload
slopctl enable --now test
slopctl status test
sloplog -u test -n 5
```

The newest line can reach the journal a moment later, and right after `slopctl restart logger` `sloplog` may fail once. Try it again then.

If a service does not start, `slopctl start` and `slopctl status` say why: a line `reason=`, for example a program that does not exist, or a line of the file that is wrong. `exit=` is the status with which the program ended. There can be at most 64 service files; with more, `slopctl reload` changes nothing and says so.

The first `reload` registers the definition. `test` may appear with result `unchanged`, because it has no autostart entry yet. After `enable --now`, expect:

```text
name=test
state=exited
enabled=yes
pid=0
exit=0
description=Journal test
```

The [[sloplog|journal]] should contain an entry `test[PID]: wiki-ok`. After the test, remove only the definition you created:

```sh
slopctl disable test
slopctl stop test
rm /etc/slop/services/available/test.conf
slopctl reload
```

## Definition format

The file `/etc/slop/services/available/NAME.conf` contains one `key = value` per line. Blank lines and comments beginning with `#` are ignored. Pass the name without `.conf` to `slopctl`. Autostart is a link `enabled/NAME.conf` pointing to `../available/NAME.conf`.

`exec` is the program path. Each `arg` is one argument. The shell does not automatically interpret pipes, variables, or redirections. To run a script, set `exec = /bin/slopsh` and then `arg = /path/to/script`. Use files that other users cannot modify.

| Type | When startup is complete | Limit |
|---|---|---|
| `simple` | When the process starts; it should remain in the foreground | No application readiness wait |
| `oneshot` | When the program exits with status 0 | `start_timeout` defaults to 30 s; `0` disables it |
| `notify` | After `READY=1` from the service session on the `NOTIFY_SOCKET` socket | `ready_timeout` from 1 to 3600 s, default 30 s |

- `restart = no`, `on-failure`, or `always`. For `oneshot`, only `no` is allowed. `restart_delay` sets the initial delay in seconds. Repeated rapid failures lengthen the pause.
- `stop_timeout` sets the time between SIGTERM and forced SIGKILL. Default: 5 s.
- `workdir` requires an absolute path. `user` selects an account; `group` may be given together with `user`. For your own long-running process, choose [[slopuser|a separate account]] with minimal privileges.
- `console = no` sends output to the journal; `yes` also sends it to the console. `interactive` assigns a terminal directly to a `simple` process. Such a session does not go to the journal. `tty` selects `tty1`–`tty63` or `ttyS0`–`ttyS3` for an interactive session.

## Dependencies

`after = logger network` sets ordering. `requires = network` also makes startup conditional on `network` succeeding. If a required service stops and is not restored, slopinit stops dependent services, starting with those farthest down the chain.

In `make run`, the `network` unit requires `modules`, while `shell` has only `after = logger network`. Therefore, even after a network configuration error, you can open a console and inspect `slopctl status modules`, `slopctl status network`, and `sloplog -u network`.

## Reloading

A full `slopctl reload` discovers new units, starts newly enabled ones, stops removed or disabled ones, and restarts running units whose definition changed. It prints `started`, `stopped`, `restarted`, `unchanged`, or `failed` for each. The form `slopctl reload NAME` works for a known, enabled unit. After changing only a program's configuration file, restarting that program is usually needed.

> Before changing `shell` or `getty`, make sure you have a second console. Restarting the unit you are working in may terminate your session. In RAM images, all definition changes disappear when the machine is powered off.

Sources: [slopinit repository](https://github.com/Slopinux/slopinit/tree/5eb35f2f74e8b658120e241401d286ff33332fcf), [slopctl repository](https://github.com/Slopinux/slopctl/tree/688943fb8053eadfe8bb718e4113d03a105345c6), [service architecture](https://github.com/Slopinux/slopinux/blob/f672113e8cc1badd79f61d78aa80b19c1a06cee9/docs/ARCHITECTURE.md), [development services](https://github.com/Slopinux/slopinux/tree/f672113e8cc1badd79f61d78aa80b19c1a06cee9/config/slop/services-run/).
