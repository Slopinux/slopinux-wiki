# slopsh scripts

Run examples in a [[running|QEMU session]]. In the guest, use `/bin/slopsh`. Scripts written for other shells may need changes to variable expansion and tool options.

## First script

In a new `make run` session, save the following file. The quoted delimiter `'EOF'` preserves `$` characters in the body. Type the closing `EOF` with no leading spaces.

```sh
cat > /tmp/config.sl <<'EOF'
#!/bin/slopsh
set -u
set -o pipefail
directory=${1:-/etc/slop}
if [ ! -d "$directory" ]; then
    printf 'Missing directory: %s\n' "$directory" >&2
    exit 2
fi
find "$directory" -name '*.conf' | sort
EOF
slopsh /tmp/config.sl
```

The list should include `/etc/slop/sloplog.conf` and service files. Choose another directory with `slopsh /tmp/config.sl /etc/slop/services/available`. Check the error path:

```sh
slopsh /tmp/config.sl /no-such
echo $?
```

The expected status is `2`. Check `$?` immediately, because the next command changes it. Running with `slopsh FILE` does not require the executable bit. To invoke a script directly, keep the first `#!` line and run `chmod 700 /tmp/config.sl`.

## Arguments and quoting

- `$0` is the script name, `$1` is the first argument, `$#` is the argument count, and `"$@"` expands to all arguments while preserving their boundaries.
- `${1:-value}` selects the default value for an unset or empty parameter.
- Single quotes preserve literal text. Double quotes allow variables and `$(command)` to expand.
- slopsh does not split the result of `$x` into words and does not treat a glob character coming from a variable as a filename pattern. A pattern written directly, such as `/bin/slop*`, is expanded. Use `find ... -name '*.conf'` so that the program `find` receives the pattern.

With `-c`, the first argument after the command text sets `$0`. The example prints `test: two words`:

```sh
slopsh -c 'printf "%s: %s\n" "$0" "$1"' test 'two words'
```

## Pipeline status

```sh
false | cat
echo $?
set -o pipefail
false | cat
echo $?
set +o pipefail
```

The first result is `0`, the second is `1`. With `pipefail`, the pipeline status is that of the last failing stage, or `0` if all stages succeed. When filtering, remember that `grep` also reports no matches as failure. If that case is normal, handle it explicitly in an `if`.

## Redirections

```sh
ls /bin /no-such > /tmp/list 2> /tmp/errors
cat /tmp/errors
wc -l < /tmp/list
ls /bin /no-such > /tmp/combined 2>&1
```

To read a file line by line and keep the blanks at the start and end of each line:

```sh
while IFS= read -r line; do
    printf '[%s]\n' "$line"
done < /tmp/list
```

This is the only use of `IFS`. Every other one, such as `IFS=,`, ends the script with an error, because slopsh does not split words.

`>` replaces file contents, while `>>` appends. `2>&1` copies the current standard output destination, so order matters. If `2>&1` appears before `> /tmp/combined`, errors still go to the previous output. The shell supports descriptors 0 through 9.

## Functions and loops

```sh
show() {
    local file="$1"
    if [ -f "$file" ]; then
        printf '%s: ' "$file"
        wc -l < "$file"
    fi
}
for file in /etc/slop/services/available/*.conf; do
    show "$file"
done
```

`local` limits a value's lifetime to the function invocation. Use `return` to end a function and `exit` to end the script. To run a task in the background and collect its result, use `sleep 1 &`, then `pid=$!` and `wait "$pid"`.

## Diagnostics

If a program does not exist, the shell says `command not found` and gives status 127. If it exists but cannot be started, the status is 126.

`slopsh -x FILE` writes executed commands to `stderr`, including expanded arguments. Do not enable tracing for sensitive data. `set -u` catches unset variables. `set -e` stops the script after an unhandled error, with exceptions including conditions in `if` and `while`. Before enabling it, check which statuses are expected in that script.

Use `$(...)` instead of backticks. A compound simple command may contain at most 256 words and redirections. Pass larger data sets through program input.

Sources: [slopsh syntax](https://github.com/Slopinux/slopsh/blob/e65f2113abb32c7789491793ad01ae48d78127ea/docs/slopsh/README.md) (Syntax and execution, Shell options, Deviations from POSIX), [test script](https://github.com/Slopinux/slopinux/blob/22baa53b98cebef6de4372f36e2e04b10abc8808/tests/slopsh/posix.sl). See [[slopsh#limits-and-gaps|slopsh limits]] for the full list of unsupported features.
