# SPAM
[[Alias:Packages]]

SPAM (Slop PAckage Manager) installs signed `.slpkg` archives, resolves dependencies, and keeps successive profile states. The `spam` program is in [[live|Live]] and on the [[installation|UEFI disk]]. The `make run` image does not include this command.

At the December 28, 2026 snapshot, SPAM is developed in [its own repository](https://github.com/Slopinux/spam) and version 0.2.1 is published in the `core` and `dev` channels. It supports signed local, HTTP and HTTPS repositories with mirrors, publishing and key rotation, removal records, history/rollback/clean, outdated/upgrade, lockfiles, export/import, configuration files, `doctor`, `env shell`, completion, metapackages and `cache clean`. `spam build NAME` and `spam install --build NAME` build a signed recipe from a repository in an isolated sandbox whose seccomp filter is mandatory. Recipes may fetch HTTPS sources with an explicit `--ca` file. Named groups are postponed and cross-compilation is not built.

[[#scope-and-profile]] · [[#local-installation]] · [[#versions]] · [[#upgrading]] · [[#removal]] · [[#rolling-back-changes]]

## Scope and profile

First check `id`. Two `spam list` invocations from different accounts may legitimately show different results.

| Scope | When it is the default | State directory |
|---|---|---|
| `--user` | Regular user | `$HOME/.local/share/spam` |
| `--system` | Root | `/var/lib/spam` |

`--user` run by root selects root's private scope. A regular user can read, for example, `spam list --system`, but cannot modify the system scope, even with `--dry-run`. Private operations require a valid home directory. In the demo terminal with `HOME=/`, use your own account on a disk instead.

Within a scope, each **profile** has its own set of packages, dependencies, and history. All profiles in the same scope share one list of [[repositories|repositories]]. Profile names are case-sensitive.

```sh
spam profile list
spam list
spam list --system
```

### Working profile

On a regular account, create a profile with the unused name `work`:

```sh
spam profile create work
spam list --profile work
spam env shell work
```

The last command starts a shell with the profile's programs at the front of `PATH`. `exit` restores the previous session. When managing packages, still pass `--profile work`. The `default` profile is permanently integrated into the system. In the user scope its programs are available through `~/.local/bin`.

> The `--root DIRECTORY` option points to an alternative SPAM **state** directory. It does not install an operating system into that directory. `spam --sysroot DIRECTORY` works with a whole system that is mounted there, and `spam bootstrap DIRECTORY PACKAGE` makes one: the [[installation|installer]] uses both.

## Local installation

The example below assumes a trusted directory contains the `example.slpkg` archive for package `example` and the verified public key of its publisher, `publisher.pub`. The files are not part of the image. To install by name from a repository, see [[repositories#installing-from-a-repository|installing from a repository]].

```sh
spam install ./example.slpkg --key ./publisher.pub --dry-run
spam install ./example.slpkg --key ./publisher.pub
spam info example
spam files example
spam verify example
```

Read the plan from the first command before running the second. It has one short line for each package. `--key` accepts an Ed25519 public key: 32 binary bytes or 64 lowercase hexadecimal digits with an optional final LF. The file should have one hard link, belong to the caller or root, and not be writable by group or others. The path may not traverse symbolic links or `..` components.

If the package needs a local library, add `--with ./library.slpkg`. You can repeat the option. All explicitly supplied archives, including unused ones, are verified with the same key. SPAM does not automatically scan neighboring files. `--with-optional` includes optional dependencies.

### Checking dependencies

| Command | Question |
|---|---|
| `spam deps example` | What does the package require? |
| `spam rdeps example` | Which packages require it? |
| `spam graph example` | What does the dependency graph look like? |
| `spam owns bin/example` | Which package owns a path in the profile tree? |
| `spam list --json` | How do I get the list for further processing? |

## Versions

Several versions of the same package can coexist. The commands below assume `example` has installed versions from the `1.2` series, including `1.2.3`.

```sh
spam versions example --json
spam current example
spam use example@1.2
spam pin example@1.2.3
spam unpin example
```

`use` selects the newest matching installed version as the default. `pin` selects and pins the specified version. `unpin` removes the pin. To preserve an exact set of versions and archives for the whole profile, use `spam lock`; `spam unlock` removes that lock.

## Upgrading

```sh
spam update
spam outdated
spam upgrade --dry-run
```

`update` fetches metadata. `outdated` and `upgrade` use the result of the last refresh. Check the proposed installations, removals, and retained versions. To carry out the plan, use `spam upgrade` or limit the operation to one package with `spam upgrade example`.

## Removal

```sh
spam rdeps example
spam remove example --dry-run
```

If the plan is correct, run `spam remove example`. SPAM refuses to remove a package that the running system needs, such as `slopsh` or `slopinit`. Only the option `--allow-remove-system` allows it, and `slopbase`, which needs all these packages, must go first. The computer may then not start any more: see [[repair]]. To remove a specific version, append `@1.2.3`. Before removing unneeded dependencies, inspect `spam autoremove --dry-run`. `spam mark-explicit NAME` keeps a program needed independently of other packages. A separate `spam autoremove` commits the changes.

## Rolling back changes

```sh
spam history
spam rollback --dry-run
```

`spam rollback` creates a new state corresponding to the previous one. Repeating it without an argument can **undo the first rollback**. To go back several changes, choose a specific `g-…` identifier from `spam history` and pass it as the argument to `spam rollback`.

`spam clean` frees space. `spam clean --dry-run --yes` shows what it would do, and `spam clean --yes` does it: the current state and the three before it stay, and packages that none of these states needs are removed from the disk. A package that you removed a moment ago is therefore freed after three more changes at the earliest. It stays longer if another profile or a lockfile needs it. SPAM says how much it has freed and how much it keeps. Operations on a profile do not restore a user's personal files.

## Repair and migration

- `spam doctor` checks profiles, links, repositories, and caches, among other things. `spam doctor --json` makes saving a report easier.
- `spam check` can repair state. A regular user running `spam check --system` gets a read-only check.
- `spam export ~/packages.txt` saves a list of explicitly installed names and versions. `spam import ~/packages.txt --profile work` uses available repositories. Export does not include the archives themselves.
- If a program is on the list but the shell cannot find it, check the scope, profile, `spam files NAME`, and `printf '%s\n' "$PATH"`. After changing a version, check `spam current NAME`.

Sources: [SPAM client documentation](https://github.com/Slopinux/spam/blob/460658f71c22471ff5421de9f4023d923d83da3b/docs/spam/README.md) (Local CLI, Dependencies, Versions, Scopes and profiles, History, Upgrades), [SPAM repository](https://github.com/Slopinux/spam), [architecture notes](https://github.com/Slopinux/slopinux/blob/22baa53b98cebef6de4372f36e2e04b10abc8808/docs/ARCHITECTURE.md), `docs/spam/BOOTSTRAP.md` at revision `22baa53b`. See also [[repositories]] for package sources.
