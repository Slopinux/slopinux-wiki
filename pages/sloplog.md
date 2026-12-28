# System journal
[[Alias:Journal]]

`sloplogd` receives messages from PID 1, the login program, and applications. `sloplog` reads them through the `/run/slop/logq.sock` socket. Run queries as root inside Slopinux. At the December 28, 2026 snapshot, `sloplogd` and `sloplog` are developed in [their own repositories](https://github.com/Slopinux/sloplogd) and version 0.1.1 is published.

## Reading the journal

```sh
slopctl status logger
sloplog -n 20
sloplog -u slopinit -n 5
sloplog -u login -f
```

The last command follows login events. Stop it with `Ctrl-C`. In `make run`, the absence of `login` entries is normal: the image boots without authentication. To see the filter work, use a [[slopinit#custom-service|test unit]].

| Option | Action |
|---|---|
| `-n N` | Show the last N records |
| `-u NAME` | Filter by service name, for example `network` |
| `-i IDENT` | Select an application sender identifier from `/dev/log` |
| `-f` | Follow new entries; without a count, start with the last 10 |

Exit code `2` means a syntax error; `1` means a query error. Entries `devlog:…` contain sender data. Giving a message the identifier `login` does not make it a trusted message from the login program.

## Where to look for a message

- **Service startup:** `sloplog -u slopinit` and `slopctl status NAME`. Filter the program's own output with `sloplog -u NAME`.
- **Interactive console:** output of a `console = interactive` service goes directly to the terminal. In `make run`, a separate serial-port log is on the host under `build/logs/`.
- **Kernel:** in the guest, use `dmesg` with appropriate privileges. The daemon does not collect the kernel buffer.
- **Daemon failure:** check the state of `logger`. PID 1 has a queue of up to 64 KiB in total and up to 16 KiB per service name. Once the queue fills, records may be dropped; after the connection recovers, losses are reported.

## Files and rotation

The `/var/log/slop/` directory has mode `0700`. The `journal.log` file contains records with checksums. Records from `/dev/log` and regular-user services go to `untrusted/journal.log` with separate rotation. Use `sloplog` to read them. The daemon syncs entries and can recover the journal after a truncated final record.

On a disk image, the journal survives a reboot. In `make run`, it survives restarting the `logger` service itself, but disappears when the machine is powered off.

## Configuration

In the supplied image, `/etc/slop/sloplog.conf` contains:

```ini
max_file_size = 1048576
keep_files = 4
rate = 100
burst = 200
```

| Key | Range and unit |
|---|---|
| `max_file_size` | 8192–67108864 bytes per file |
| `keep_files` | 1–64 files total, including current files |
| `rate` | 1–1000000 replenished limit units per second per UID |
| `burst` | 1–1000000 messages in a one-time burst at the full limit |

With four files, two go to each part of the journal. For untrusted entries the allocation is half of `keep_files`, rounded down. Setting `1` leaves no space for that part. The size limit for a single `/dev/log` datagram is 4 KiB.

Keep a copy of a working configuration. After changing it as root, run `slopctl restart logger`, check `slopctl status logger`, and read the new entries. `slopctl reload logger` concerns the service definition, not the contents of `sloplog.conf`.

Sources: [default settings](https://github.com/Slopinux/slopinux/blob/22baa53b98cebef6de4372f36e2e04b10abc8808/config/slop/sloplog.conf), [sloplogd repository](https://github.com/Slopinux/sloplogd/tree/afaa462b8e4a564599f7d00c9962502a7fb8b5ce), [sloplog repository](https://github.com/Slopinux/sloplog/tree/68f4a17427e7902d899f33ec494e5ce0f10f2367), [architecture](https://github.com/Slopinux/slopinux/blob/22baa53b98cebef6de4372f36e2e04b10abc8808/docs/ARCHITECTURE.md).
