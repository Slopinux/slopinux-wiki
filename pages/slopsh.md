# slopsh
[[Alias:Shell]]

`/bin/slopsh` is Slopinux’s native shell. One parser and evaluator serve `-c`, script files and the interactive prompt. Stage 5 is complete; this guide summarizes language version 1 and its documented limits at the December 28, 2026 snapshot. The shell is also developed in [its own repository](https://github.com/Slopinux/slopsh); version 0.1.1 is published in the `core` and `dev` channels.

## Running slopsh

`make run-slopsh` boots [[slopinit]] with the journal and a `console = interactive` slopsh unit on the serial console. The prompt is `slopsh$ ` when stdin and stderr are terminals, and `> ` continues an incomplete command. Quit with `slopctl poweroff` or QEMU’s `Ctrl-A X`; `exit` and Ctrl-D at an empty prompt end the shell, which slopinit restarts. Ctrl-C ends the foreground command or discards the draft while preserving the shell. Ctrl-Z stops a foreground job.

Without arguments, slopsh reads stdin. `slopsh -c COMMAND` runs one command string, and `slopsh SCRIPT ARG...` runs a script with `$0` set to the file name. Use `--` before a script name beginning with `-`. There are no startup scripts. The editor reads settings from `$HOME/.slopsh.conf` and can persist history in `$HOME/.slopsh_history`, subject to ownership and permission checks. An optional `# slopsh-version: 1` marker goes on the first line or immediately after a shebang; an unsupported version is rejected before any command runs.

The editor requires a foreground terminal and a `TERM` other than `dumb`. For scripts, see [[scripts]].

## Language at a glance

slopsh supports quoted and unquoted words, `$NAME` and `${NAME}`, `$?`, `$#`, `$$`, `$0`–`$9` and `${N}`, local and exported variables, assignments, `export`, `unset`, `:`, `exit`, `PATH` lookup, kernel shebangs and foreground child statuses.

Its script features include concurrent text pipelines, ordered file and descriptor redirections, `&&` and `||`, pathname expansion, command substitution, compound commands, functions and here-documents. Commands may span physical lines when a quote or `$(` is open, a line ends with a backslash or an operator, or a compound command is incomplete.

```sh
#!/bin/slopsh
# slopsh-version: 1
project=Slopinux
greet() {
    local name="$1"
    printf 'Hello, %s from %s\n' "$name" "$project"
}
for name in Ada Linus; do
    greet "$name"
done
```

- Lists: `;`, newlines, `&&` and `||`, with equal precedence and left-to-right grouping.
- Pipelines and redirections: concurrent `|` stages, `<`, `>`, `>>`, `n<&m`, `n>&m` and descriptor closure for fds 0–9.
- Expansion: `*`, `?` and `[...]` with ranges and classes; `$(...)` nested up to 16 levels. Expanded text is never re-parsed: it is not split into fields and not globbed.
- Compound commands: `if`/`elif`/`else`, `while`, `until`, `for`, `case`, `!`, `( ... )` subshells and `{ ...; }` groups.
- Jobs and editor: `&`, `jobs`, `fg`, `bg`, `wait` and `trap`; multiline editing, history search, Tab completion, highlighting and suggestions. Tab on an argument of `spam` (when `spam` is the first command on the line) asks `spam completion` in an isolated session.
- Functions and builtins: `NAME()` functions with arguments, `return`, recursion, dynamic `local`, `break`/`continue`, `cd`, here-documents and `true`, `false`, `test`/`[` builtins.

[[slopbox]] is the usual command source: `slopbox printf '%s\n' ready waiting | slopbox grep -F ready`, or the same commands through their symlinks. The shell passes arguments, streams and statuses directly.

## Line editing and history

| Key | Action |
|---|---|
| `Ctrl-A`, `Ctrl-E` | Start or end of the current line |
| `Ctrl-B`, `Ctrl-F` | Character left or right |
| `Ctrl-U`, `Ctrl-K` | Delete text to the start or end of the line |
| `Ctrl-W` | Delete the word before the cursor |
| `Ctrl-L` | Clear the screen |
| `Ctrl-P`, `Ctrl-N` | Previous or next history entry |
| `Ctrl-R` | Search history; press again to move to an older match |
| `Tab` | Complete a command or path |
| `Ctrl-D` | Delete the character under the cursor; on an empty line, exit the shell |

After `Ctrl-R`, type a fragment such as `slopctl`. Enter copies the matching command into the editor. Check the text before running it. `Esc` or `Ctrl-G` cancels the search.

At the end of a line, a gray hint shows the latest command with that prefix. Right arrow or `Ctrl-F` accepts the visible part. Enter alone runs only the typed text.

At the command position, `Tab` searches `PATH`; after arguments it completes files and directories. With multiple matches it inserts the common prefix. Hidden names require starting with a dot. Completion does not work inside quotes, expansions, or the body of an embedded document. For a simple `spam` invocation, the shell may ask the program for suggestions through `spam completion`.

The in-memory history holds the last 100 commands. A multi-line command is one entry. Empty commands and identical consecutive entries are skipped.

```sh
set -o nolog
printf 'not saved in history\n'
set +o nolog
```

The `nolog` option pauses adding entries to the shell history. It does not affect the host’s serial port log or the service journal.

The file `$HOME/.slopsh_history` stores up to 100 entries and 256 KiB. Entries are separated by a NUL byte. The shell checks the owner, mode `0600`, file type, and hard-link count. `HOME` must be an absolute path to a directory owned by the user and not writable by group or others. If writing is unavailable, in-memory history still works.

## Configuration

On your own account in a [[installation|disk-based system]], create `$HOME/.slopsh.conf`. If the file already exists, keep your previous settings. Example contents:

```ini
highlight = on
suggestions = on
prompt = "{user}@{cwd} {mark} "
prompt_right = "{status} {duration}"
prompt_status = nonzero
prompt_duration = on
prompt_duration_min_ms = 1000
prompt_colors = auto
```

Run `slopsh` in an existing session to check the configuration. `exit` returns to the previous shell. The `{mark}` token shows `#` for root and `$` for other users. `{cwd}` shortens the home directory to `~`. Run `false` to show a nonzero status, and `sleep 2` to check the duration. If the terminal is too narrow, the right prompt disappears; long left prompts shorten while retaining editing space. The default stays `slopsh$ ` until configured.

The file is read once when the interactive editor starts. It has a 4 KiB limit and must be a regular file owned by the current user with one link, not writable by group or others. A syntax error or unknown token falls back to defaults and prints a diagnostic. Outside quotes, `#` starts a comment. The shell does not execute `.slopsh.conf` contents and does not read `.profile` automatically. `PS1`/`PS2` do not configure prompts. The interactive editor reads this file once at startup.

## Jobs and pipelines

Type `sleep 60`, press `Ctrl-Z`, then run `jobs -l`. The stopped job shows `Stopped (SIGTSTP)` and its job number. If it is job 1:

```sh
bg %1
jobs
fg %1
```

`bg` resumes in the background; `fg` returns it to the foreground. `Ctrl-C` interrupts the foreground program. The number after `%` comes from `jobs`; it is different from the PID passed to `kill`. Job control requires a controlling terminal.

`ls /bin | grep -F slop | sort` passes each program’s standard output to the next program’s input. `stderr` remains on the terminal. By default, the pipeline status is the status of the last command. See the [[scripts#pipeline-status|pipefail example]] and [[slopbox|tool options]].

## Limits and gaps

Stage 5 completed on December 4, 2026. Job control, traps and the interactive editor are implemented and covered by host and QEMU checks. Typed values, structured pipelines and structured `slopbox` output remain planned for Stage 11. Full POSIX conformance is not claimed; upstream maintains a behavior-by-behavior conformance table.

There is no field splitting or re-parsing: variable and command-substitution results remain data and are not globbed. Positional `"$@"`/`$*`, parameter operators such as `${NAME:-default}`, tilde expansion, signed 64-bit arithmetic `$((...))`, `read`, `umask`, `getopts` and shell options are implemented. Backquotes, `<>` redirection and descriptors above 9 remain unsupported. Physical lines are limited to 16 KiB, complete commands to 64 KiB, and expanded commands to 4,096 arguments.

Here-documents use `memfd_create(2)`, requiring `CONFIG_MEMFD_CREATE`. A here-document started inside `$(...)` must have its body before the closing `)`. Expansion results match literally in case patterns. Editor completion does not operate inside quotes, expansions or here-documents. Unusable or untrusted configuration files produce a diagnostic and leave every default in effect.

`slopbox` commands retain documented subsets: `grep` matches fixed strings, `sort -n` reads decimal prefixes without exponents, `mount`/`umount` do not read `/etc/fstab`, and `dmesg` needs `CAP_SYSLOG`. See [[slopbox]] and upstream for the complete deviations and test mapping.

## Try it

Build once from the main repository, then boot the shell inside QEMU:

```console
make
make run-slopsh
make slopsh-test
make slopsh-bench
```

`make slopsh-test` is part of `make check`; `make slopsh-bench` is an optional host benchmark for startup, a 1,000-line script, a text pipeline and resident memory. The console test is part of `make run-tests` as `make run-test-slopsh`. To change the shell, work in [its own repository](https://github.com/Slopinux/slopsh) instead; its release process is described in [[contributing]].

Sources: [slopsh manual](https://github.com/Slopinux/slopsh/blob/e65f2113abb32c7789491793ad01ae48d78127ea/docs/slopsh/README.md) (language version 1, limits and phase reports), [known issues](https://github.com/Slopinux/slopsh/blob/e65f2113abb32c7789491793ad01ae48d78127ea/docs/slopsh/STATUS.md), [roadmap](https://github.com/Slopinux/slopinux/blob/22baa53b98cebef6de4372f36e2e04b10abc8808/docs/ROADMAP.md), [slopsh configuration](https://github.com/Slopinux/slopinux/blob/22baa53b98cebef6de4372f36e2e04b10abc8808/config/slop/slopsh-root.conf), and the slopsh tests. See also [[scripts]] and [[slopbox]].
