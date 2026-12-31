# SPAM repositories

A repository provides metadata, archives, and optionally build recipes. This article covers the [[spam]] client. Use the same account and [[spam#scope-and-profile|scope]] throughout the procedure.

The repositories are separate channels under `https://spam.piwo.ovh`: `core` has the programs of the base system, `slopcc` and `slopgfx` as binaries; `dev` has the newest releases, the C library, `slopcc`, `slopfetch` and `slopmatrix`, most of them also as recipes; `extra` has `slopfetch`; `community` is empty. Packages are signed by an owner on their own computer, except those of `slophello`, which its CI signs. This is test infrastructure, not a production trust root, and the cryptography has not had an independent review. The former `main` channel was withdrawn.

## Before adding a source

1. Check `spam repo list`. Repositories are used in the order they were added. The first one containing a package name determines the source for that name. A later source may contain a newer version and still not be selected.
2. Obtain the full SHA-256 digest of version 1 `root` metadata from the operator and confirm it over an independent, trusted channel. Do not confuse it with a `.slpkg` archive checksum or a package publisher key.
3. For HTTPS, prepare a PEM file containing the proper CA certificate. Slopinux does not ship a bundle of certificates. An installed system has only the one that `https://spam.piwo.ovh` needs, in `/etc/slop/gts-root-r4.pem`. Check the clock (`date`) and [[slopnet#connection-diagnostics|DNS and TCP connectivity]].

> An [[installation|installed system]] has all that a download needs: `spam`, the drivers of [[hardware|many network cards]], an address by DHCP and the certificate. It also adds `core` by itself at the first connection. [[live|Live]] starts without a network card in the examples of this wiki, and it does not have the certificate.

## Local source

The command below is a template. Replace `DIGEST` with all 64 hexadecimal digits. The directory must contain a published repository with metadata. To install a single archive, use [[spam#local-installation|local installation]].

```sh
spam repo add local /srv/packages --root-sha256 DIGEST
spam repo list
spam repo update local
```

Use an absolute path without `.` or `..` components. Repositories are shared by all profiles in one scope. You can register up to 16 sources per scope.

## HTTPS source

The example refers to the `dev` test channel. Before use, check the current address, digest, and certificate with the operator. In [`docs/spam/LIVE-REPO.md` at the 22baa53b snapshot](https://github.com/Slopinux/slopinux/blob/22baa53b98cebef6de4372f36e2e04b10abc8808/docs/spam/LIVE-REPO.md), the following was published:

```text
https://spam.piwo.ovh/dev
c0254defa77f37ade7dad314b0b9c920fba4cd34678e47c3a66a501711fb5fc1
```

If the confirmed digest matches, run this on an installed system, as `root` for the whole system or with your own account for yourself:

```sh
digest=c0254defa77f37ade7dad314b0b9c920fba4cd34678e47c3a66a501711fb5fc1
spam repo add dev https://spam.piwo.ovh/dev --root-sha256 "$digest" --ca /etc/slop/gts-root-r4.pem
spam repo list
```

The CA file must be a regular file up to 4 MiB, have a single hard link, belong to the caller or root, and be protected from writes by other users. The path may not contain symbolic links. The server must support TLS 1.3 and negotiate `http/1.1` over ALPN.

The first refresh happens already during `repo add`. After success, SPAM keeps its own copy of the CA. Replacing the original does not change that copy. To change it deliberately, use `spam repo set-ca dev FILE` after checking the new certificate.

## Installing from a repository

```sh
spam update
spam search slophello
spam info slophello
spam install slophello --dry-run
```

After checking the source and version, use `spam install slophello`, then `spam verify slophello` and `spam files slophello`. The `dev` channel listing of December 22, 2026 included `slophello` and [[slopcc]]. That is historical information; current availability is shown by `spam search` after a successful `update`. The former `main` channel was withdrawn.

## Removing a source

`spam repo remove dev` disables the source while keeping installed packages and remembered trust state. Adding the same source again can resume checking from the last trusted state.

> `spam repo remove --forget dev` also deletes trust history. The next registration starts from scratch. Do not use this option as a way around a version rollback error or expired metadata.

## Diagnostics

| Symptom | What to do |
|---|---|
| Source missing after logging in as another user | Compare the user scope and the system scope |
| TCP works, HTTPS refuses connection | Check host name, clock, CA, TLS 1.3, and ALPN; do not disable verification |
| Metadata expired | Check the clock and `spam repo update dev`. If the operator has not renewed signatures, pause installation |
| Expected version is missing | Check source priority, `spam repo list`, `spam info`, and profile pins |
| Package is visible but command is missing | Compare `spam files NAME`, the active profile, and `PATH` |

Sources: [test channel description](https://github.com/Slopinux/slopinux/blob/22baa53b98cebef6de4372f36e2e04b10abc8808/docs/spam/LIVE-REPO.md), [SPAM client documentation](https://github.com/Slopinux/spam/blob/460658f71c22471ff5421de9f4023d923d83da3b/docs/spam/README.md) (Repository commands, HTTPS repositories), [sloptls reference](https://github.com/Slopinux/sloptls/blob/0b6145bd19bc20c3aa56e690ad5f69169702a072/docs/sloptls/README.md), [architecture notes](https://github.com/Slopinux/slopinux/blob/22baa53b98cebef6de4372f36e2e04b10abc8808/docs/ARCHITECTURE.md). The project’s cryptographic implementations have not undergone an independent audit.
