# slopnet

`slopnet` displays and changes interface, address, and route state. It also includes a DHCPv4 client, DNS tools, and ICMP and TCP checks. Run the commands below **in the guest**. Administrator privileges are required to change configuration.

[[#quick-check]] · [[#static-configuration]] · [[#dhcp]] · [[#dns]] · [[#connection-diagnostics]]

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

In `links`, the numerator counts enabled interfaces with carrier and the denominator counts all interfaces. Both exclude `lo`. `addresses` counts global and `site`-scope addresses. `default` shows default-route families. `nameservers` comes from `/etc/resolv.conf`. `result=ok` describes local state. A DNS server or remote host may still be unreachable.

`result=problem` and `missing=` identify the missing element: `link`, `address`, `default-route`, or `nameserver`. `slopnet` commands return `0` on success, `1` on failure, and `2` on syntax error.

## Static configuration

For each interface, create a file `/etc/slop/slopnet/NAME.conf`. Read the name from `slopnet link`. The settings below apply **only to the default QEMU NAT network**. In `make run`, `eth0.conf` already exists.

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

`slopnet up` reads all files, enables `lo` and selected interfaces, adds addresses and routes, and writes configured DNS servers. On success it prints nothing. Reapplying the same configuration is allowed. Removing a line from a file does not delete an existing route.

### File rules

- `method = static` is the default. `address` requires a prefix length; up to eight IPv4 or IPv6 addresses may be given per interface.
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

The process stays in the foreground. In the test image, a `simple` unit with `restart = always` supervises it. A template is in `config/slop/services-net-dhcp/available/`. Do not run a second client at the same time. To test the complete scenario on the host, use `make run-test-slopnet-dhcp`.

When a lease is acquired, expect `bound ADDRESS/PREFIX`. If the server provides option 6, the client replaces DNS. On expiry, NAK, or normal shutdown, the client removes the lease route and address and restores configured DNS if it replaced it. `SIGKILL` prevents cleanup. After a failure, compare `addr`, `route`, and `resolv.conf` with the configuration files.

## DNS

`slopnet lookup` checks, in order, numeric address syntax, `/etc/hosts`, and DNS. The hosts line format is `ADDRESS NAME ALIAS`. If the name is local, the resolver does not query a DNS server. To separate IPv4 from IPv6, use `lookup -4` or `lookup -6`.

`/etc/resolv.conf` accepts up to three `nameserver ADDRESS` entries. It supports `options timeout:N` (1–30 s, default 5) and `attempts:N` (1–5, default 2). `search` and `domain` are ignored. Manual changes may be replaced by `slopnet up` or DHCP.

## Connection diagnostics

Run the steps in order. The last two need external network access.

```sh
slopnet ping -c 1 127.0.0.1
slopnet route
slopnet lookup -4 www.kernel.org
slopnet connect -W 5 www.kernel.org 443
```

1. `1 sent, 1 received` confirms the local loopback. If `eth0` is missing, check `slopctl status modules` and [[building#kernel-and-modules|module compatibility]].
2. In `make run`, expect the route `inet default via=10.0.2.2 dev=eth0`. If it is missing, check `slopctl status network` and `slopnet up -n`.
3. Give `lookup` a bare host name, without `https://` or a slash. `no nameservers configured` means no servers are set; `no reply from the nameservers` means no response; `no such name` means the name does not exist.
4. `connected to … port 443` on stderr confirms TCP. `connect` may then wait for data until the timeout expires. It does not negotiate TLS, so it does not check the certificate of an [[repositories|HTTPS repository]].

ICMP to the Internet may be filtered independently of TCP. `ping` chooses the first resolved address and succeeds after at least one reply. `connect` may try successive addresses within the shared timeout.

Sources: [full slopnet syntax](https://github.com/Slopinux/slopinux/blob/1a2d7274/docs/slopnet/README.md), `config/slop/run/etc/slop/slopnet/eth0.conf`, `config/slop/services-run/available/network.conf`.
