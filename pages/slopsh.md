# slopsh

`/bin/slopsh` is the Slopinux shell. When started in a terminal, it provides line editing, history, and job control. From a file or through `-c`, it runs [[scripts]].

[[#line-editing]] · [[#history]] · [[#configuration]] · [[#jobs]] · [[#pipelines]]

## Line editing

The default prompt is `slopsh$ `. An unclosed quote or the start of a multi-line command shows `> `. Finish the command or press `Ctrl-C` to return to an empty line.

| Key | Action |
|---|---|
| `Ctrl-A`, `Ctrl-E` | Start or end of the current line |
| `Ctrl-B`, `Ctrl-F` | Character left or right |
| `Ctrl-U`, `Ctrl-K` | Delete text to the start or end of the line |
| `Ctrl-P`, `Ctrl-N` | Previous or next history entry |
| `Ctrl-R` | Search history; press again to move to an older match |
| `Tab` | Complete a command or path |
| `Ctrl-D` | Delete the character under the cursor; on an empty line, exit the shell |

After `Ctrl-R`, type a fragment such as `slopctl`. Enter copies the matching command into the editor. Check the text before running it. `Esc` or `Ctrl-G` cancels the search.

At the end of a line, a gray hint shows the latest command with that prefix. Right arrow or `Ctrl-F` accepts the visible part. Enter alone runs only the typed text.

At the command position, `Tab` searches `PATH`; after arguments it completes files and directories. With multiple matches it inserts the common prefix. Hidden names require starting with a dot. Completion does not work inside quotes, expansions, or the body of an embedded document. For a simple `spam` invocation, the shell may ask the program for suggestions through `spam completion`.

## History

The in-memory history holds the last 100 commands. A multi-line command is one entry. Empty commands and identical consecutive entries are skipped.

```sh
set -o nolog
printf 'not saved in history\n'
set +o nolog
```

The `nolog` option pauses adding entries to the shell history. It does not affect the host's serial port log or the service journal.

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

Run `slopsh` in an existing session to check the configuration. `exit` returns to the previous shell. The `{mark}` token shows `#` for root and `$` for other users. `{cwd}` shortens the home directory to `~`. Run `false` to show a nonzero status, and `sleep 2` to check the duration. If the terminal is too narrow, the right prompt disappears.

The file is read once at startup. It has a 4 KiB limit and must be a regular file owned by the current user with one link, not writable by group or others. A syntax error or unknown token falls back to defaults. Outside quotes, `#` starts a comment. The shell does not execute `.slopsh.conf` contents and does not read `.profile` automatically. `PS1` does not set the prompt.

## Jobs

Type `sleep 60`, press `Ctrl-Z`, then run `jobs -l`. The stopped job shows `Stopped (SIGTSTP)` and its job number. If it is job 1:

```sh
bg %1
jobs
fg %1
```

`bg` resumes in the background; `fg` returns it to the foreground. `Ctrl-C` interrupts the foreground program. The number after `%` comes from `jobs`; it is different from the PID passed to `kill`. Job control requires a controlling terminal.

## Pipelines

`ls /bin | grep -F slop | sort` passes each program's standard output to the next program's input. `stderr` remains on the terminal. By default, the pipeline status is the status of the last command. See the [[scripts#pipeline-status|pipefail example]] and [[slopbox|tool options]].

Sources: [slopsh manual](https://github.com/Slopinux/slopinux/blob/1a2d7274/docs/slopsh/README.md) (Interactive editing and history, Background jobs), `config/slop/slopsh-root.conf`, `tests/slopsh/`.
