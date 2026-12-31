# Networking with slopnet
[[Alias:Networking]]

`slopnet` configures IPv4/IPv6 interfaces and routes, resolves names, keeps a DHCPv4 lease and checks connectivity. It also includes ping and TCP diagnostics. Run the commands below **in the guest**; inspecting state, lookup and TCP checks can run as an ordinary user, while changing links, addresses or routes needs privilege.

At the December 31, 2026 [f672113e snapshot](https://github.com/Slopinux/slopinux/commit/f672113e8cc1badd79f61d78aa80b19c1a06cee9), networking and its resolver/host-capability review fixes are merged, and `slopnet` is developed in [its own repository](https://github.com/Slopinux/slopnet/tree/abfb77f513dc3cd42e6456c09c1ab309935c8311). Stage 9 is implemented and system-tested; its completion declaration remains with the owner. The shared resolver and timed TCP connect live in [[sloplibc]] and SPAM’s HTTP/1.1 and HTTPS download paths use them, including [[repositories|TLS repositories]].

## Quick check

After [[running#first-session|make run]], the system enables the virtio card in QEMU user networking. Check:

```sh
slopnet check
slopnet link
slopnet addr
slopnet route
```

A typical first line for the development image:

```text
links=1/1 addresses=1 default=inet nameservers=1 result=ok
```

In `links`, the numerator counts enabled interfaces with carrier and the denominator counts all interfaces. Both exclude `lo`. `addresses` counts global and `site`-scope addresses. `default` shows default-route families. `nameservers` comes from `/etc/resolv.conf`. `result=ok` describes local state; a DNS server or remote host may still be unreachable.

`result=problem` and `missing=` identify the missing element: `link`, `address`, `default-route`, or `nameserver`. `slopnet` commands return `0` on success, `1` on failure, and `2` on syntax or usage errors. `slopnet --help` lists subcommands.

`make run` and `make run-slopsh` configure the network before the root shell: IPv4 `10.0.2.15/24`, gateway `10.0.2.2` and DNS `10.0.2.3` over QEMU NAT, with no inbound port forwarding. Network failure is reported while leaving the shell available for diagnosis.

| Command | Purpose |
|---|---|
| `link`, `addr`, `route` | Show or change interfaces, IPv4/IPv6 addresses and main-table unicast routes |
| `up` | Apply per-interface boot configuration; `up -n` prints the plan |
| `lookup` | Read hosts entries, then query DNS A/AAAA records |
| `ping`, `connect`, `check` | Send echo requests, test a TCP connection, or summarize link, route and nameserver state |
| `dhcp IFACE` | Maintain an IPv4 lease until stopped, including renewal, rebinding and expiry |

`connect` is a TCP diagnostic, not an HTTP or TLS client.

## Static configuration

For each interface, create a file `/etc/slop/slopnet/NAME.conf`. Read the name from `slopnet link`. The settings below apply **only to the default QEMU NAT network**. In `make run`, `eth0.conf` already exists. It exists on an [[installation|installed system]] too, with the one line `method = dhcp`: put the lines of a fixed address in its place.

```ini
address = 10.0.2.15/24
gateway = 10.0.2.2
nameserver = 10.0.2.3
```

Check the plan before applying it:

```sh
slopnet up -n
```

```text
link lo up
link eth0 up
addr add 10.0.2.15/24 dev eth0
route add default via 10.0.2.2 dev eth0
nameserver 10.0.2.3
```

`slopnet up` reads all files, enables `lo` and selected interfaces, adds addresses and routes, and writes configured DNS servers. On success it prints nothing. Reapplying the same configuration is allowed. Addresses that an earlier configuration has set and no file names any more are removed, and so is a default route that does not fit the file. `slopnet up` does not remove what you added with `slopnet addr add`. But when the first IPv4 address of a subnet goes, Linux also removes the later ones of the same subnet. So look at `slopnet addr show eth0` after a change, and add such an address again.

### Changing between DHCP and a fixed address

Change the file as `root`, check it, and restart the service. It ends a running DHCP client, removes the old address and sets the new one:

```sh
slopnet up -n
slopctl restart network
slopnet check
```

With a mistake in a file nothing is configured, and `slopctl status network` shows `failed`. The reason is in the journal: `sloplog -u network`. Once after an update from slopnet 0.1.1 the old address can stay until you restart the computer, because that version did not mark its addresses.

### File rules

- `method = static` is the default. `address` requires a prefix length; up to eight IPv4 or IPv6 addresses may be given per interface. `method = dhcp` takes no static address or gateway.
- `gateway` appears at most once per family. Across all files, three `nameserver` entries may be given in total.
- Put your own comments on separate lines beginning with `#`. A `#` after `=` is part of the value.
- The file must be a regular file without a symbolic link. When run as root, it must be owned by root and must not be writable by group or others. Limits: 4096 bytes per line, 65535 bytes per file.
- To check another directory without applying changes, use `slopnet up -n -d DIRECTORY`. A syntax error stops configuration before kernel changes.

### Temporary changes

The example is for an **isolated test machine** where `eth0` exists and the given address is free. Add a second address, check the result, then remove exactly that same address:

```sh
slopnet addr add 192.0.2.15/24 dev eth0
slopnet addr show eth0
slopnet addr del 192.0.2.15/24 dev eth0
```

These commands change kernel state while leaving `.conf` files unchanged. Do not disable the interface carrying your current remote session.

## DHCP

An image with a DHCPv4 server on its network can use an interface file with `method = dhcp`. Remove static `address` and `gateway` from it. `slopnet up` prepares the interface; maintaining the lease requires a separate `slopnet dhcp eth0` process. Without an argument, the client selects the only interface with `method = dhcp`.

The process stays in the foreground. In the test image, a `simple` unit with `restart = always` supervises it. A template is in `config/slop/services-net-dhcp/available/` of the `slopnet` repository. Do not run a second client at the same time. To test the complete scenario on the host, use `make run-test-slopnet-dhcp` in the `slopnet` repository.

When a lease is acquired, expect `bound ADDRESS/PREFIX`. If the server provides option 6, the client replaces DNS. If the cable or the network changes, the client asks for a new address by itself. A server that gives an address for less than 10 seconds is ignored. On expiry, NAK, or normal shutdown, the client removes the lease route and address and restores configured DNS if it replaced it. `SIGKILL` or a crash prevents cleanup. DHCP blocks SIGTERM/SIGINT and polls them through a `signalfd` along with the DHCP socket, so normal stop, expiry or NAK restores configured nameservers before removing the lease route and address. After a failure, compare `addr`, `route`, and `resolv.conf` with the configuration files.

## DNS and resolver

`slopnet lookup` checks, in order, numeric address syntax, `/etc/hosts`, and DNS. The hosts line format is `ADDRESS NAME ALIAS`. If the name is local, the resolver does not query a DNS server. To separate IPv4 from IPv6, use `lookup -4` or `lookup -6`. The resolver searches `/etc/hosts` first, then DNS, with UDP retries and TCP fallback for truncated replies.

`/etc/resolv.conf` accepts up to three `nameserver ADDRESS` entries. It supports `options timeout:N` (1–30 s, default 5) and `attempts:N` (1–5, default 2). `search` and `domain` are ignored. Manual changes may be replaced by `slopnet up` or DHCP.

`slopnet up` and `slopnet dhcp` replace `/etc/resolv.conf` with their configured or leased nameservers. Hosts and resolver files must be regular files, at most 64 KiB and not group- or world-writable. System `/etc/hosts` and `/etc/resolv.conf` may have any owner, including a resolver service account; caller-selected paths must be owned by root or the caller. Resolver replacement uses explicit mode `0644` and fsyncs both the file and its parent directory, reporting failures.

### Shared resolver and TCP API

`slopresolv.h` in [[sloplibc]] exposes `slop_resolve`, status texts, resolver configuration and `slop_tcp_connect`. The API is re-entrant, uses caller-supplied buffers and has an overall lookup/connect time limit. It is tested as an ordinary user and used by `slopnet` and SPAM’s HTTP/HTTPS download library.

`slop_tcp_connect` tries resolved addresses and returns a blocking, close-on-exec socket. Its connect timeout sets no read or write timeout: callers must use socket timeouts or polling for later I/O. Rust callers should allocate the 64 KiB resolver buffer on the heap.

## Connection diagnostics

Run the steps in order. The last two need external network access.

```sh
slopnet ping -c 1 127.0.0.1
slopnet route
slopnet lookup -4 www.kernel.org
slopnet connect -W 5 www.kernel.org 443
```

1. `1 sent, 1 received` confirms the local loopback. If `eth0` is missing, the kernel has no driver for the card: see [[hardware|which cards work]]. In `make run` also check `slopctl status modules` and [[building#kernel-and-modules|module compatibility]].
2. In `make run`, expect the route `inet default via=10.0.2.2 dev=eth0`. If it is missing, check `slopctl status network` and `slopnet up -n`.
3. Give `lookup` a bare host name, without `https://` or a slash. `no nameservers configured` means no servers are set; `no reply from the nameservers` means no response; `no such name` means the name does not exist.
4. `connected to … port 443` on stderr confirms TCP. `connect` may then wait for data until the timeout expires. It does not negotiate TLS, so it does not check the certificate of an [[repositories|HTTPS repository]].

ICMP to the Internet may be filtered independently of TCP. `ping` chooses the first resolved address and succeeds after at least one reply; it uses an unprivileged ping socket when the kernel permits it, otherwise a raw socket needing `CAP_NET_RAW`. `connect` may try successive addresses within the shared timeout. Internet access depends on connectivity, and the runner does not change host sysctls.

## Network tests

In the [`slopnet` repository](https://github.com/Slopinux/slopnet), run the static and DHCP guest suites. Each boots slopinit with a virtio network card on QEMU user networking; local DNS and TCP test servers run on the host. No internet is needed. Both suites are also part of `make run-tests` there.

```console
make run-test-slopnet KERNEL=/path/to/vmlinuz
make run-test-slopnet-dhcp KERNEL=/path/to/vmlinuz
```

Use a real kernel path. The build selects `virtio_pci`, `virtio_net` and dependencies from the matching `/usr/lib/modules/RELEASE` or `/lib/modules/RELEASE` tree, skipping drivers built into the kernel. A content stamp refreshes images when the kernel selection or module contents change; missing drivers are build errors. Python 3.14’s `compression.zstd` is needed for `.ko.zst` modules; xz and gzip modules use `lzma` and `gzip`. Network images are reproducible for a fixed kernel and module set.

The suites check addresses, routes, ping, DNS over UDP and TCP, and TCP connections. A service running as `sloptest` (uid 1000) repeats lookups and TCP checks and verifies that adding an address is refused. The DHCP suite also stops the client and checks that its route, address and lease nameservers are removed and configured nameservers restored. Reports live in `build/reports/`; the [networking guide tests](https://github.com/Slopinux/slopnet/blob/abfb77f513dc3cd42e6456c09c1ab309935c8311/docs/slopnet/TESTING.md) describe them in detail.

## Limits and follow-ups

There are no DNS search domains, cache, EDNS or DNSSEC; no DHCPv6, DHCP relays, INIT-REBOOT, option overload, ARP probe/DECLINE or address-conflict probing; and no Slopinux IPv6 autoconfiguration beyond the kernel’s own. The Stage 9 scope excludes a firewall, TLS and default network-listening services. DHCP renewal, rebinding, NAK and expiry use a simulated-clock host suite; the guest DHCP suite gets a lease from QEMU’s built-in server and checks normal stop cleanup. A `SIGKILL` or crash leaves lease state behind.

Review fixes #84–#88 and #93/#95/#96 have merged: capability-aware host-test guards, resolver ownership rules, explicit mode and durable replacement, API timeout documentation and CI root checks. One documented limit remains: only the target of root’s system resolver symlinks is checked, not every ancestor directory. Never point those system paths into user-writable directories. See [[testing#test-requirements-and-safety|test requirements]] and [known issues](https://github.com/Slopinux/slopnet/blob/abfb77f513dc3cd42e6456c09c1ab309935c8311/docs/slopnet/STATUS.md#known-issues).

Sources: [slopnet reference](https://github.com/Slopinux/slopnet/blob/abfb77f513dc3cd42e6456c09c1ab309935c8311/docs/slopnet/README.md), [known issues and next tasks](https://github.com/Slopinux/slopnet/blob/abfb77f513dc3cd42e6456c09c1ab309935c8311/docs/slopnet/STATUS.md), [configuration keys and file checks](https://github.com/Slopinux/slopnet/blob/abfb77f513dc3cd42e6456c09c1ab309935c8311/docs/slopnet/README.md#files), [default interface](https://github.com/Slopinux/slopinux/blob/f672113e8cc1badd79f61d78aa80b19c1a06cee9/config/slop/run/etc/slop/slopnet/eth0.conf), [network service](https://github.com/Slopinux/slopinux/blob/f672113e8cc1badd79f61d78aa80b19c1a06cee9/config/slop/services-run/available/network.conf), [Stage 9 criteria](https://github.com/Slopinux/slopinux/blob/f672113e8cc1badd79f61d78aa80b19c1a06cee9/docs/ROADMAP.md#stage-9--networking).
