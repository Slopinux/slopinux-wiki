# sloplibc

sloplibc provides startup code, C library functions, and the Linux x86-64 kernel interface. It also supplies allocation, strings, stdio, mathematics, time, identity, terminal and socket interfaces, a re-entrant resolver and timed TCP connect, `mmap`/`ioctl` for framebuffer and DRM access, and native pthread lifecycle with static TLS. Version 0.1.1 is released from [its own repository](https://github.com/Slopinux/sloplibc) and published as a package in the `core` and `dev` channels; [[slopcc]] installs it with itself. Rust components call the C libraries through `sloplibc/rust/ffi.rs`. Public headers are in `include/` in the library repository. Before porting a program, check those headers for required declarations and the behavior of the functions you use.

## From startup to main

After loading a program, the kernel transfers control to `_start`. The startup code reads arguments, the environment, and the auxiliary vector, prepares the library, and calls `main`. Returning from `main` goes through library shutdown, including flushing streams. `_exit` terminates the process without the standard `exit` handling.

Include public headers in your own program, for example `<stdio.h>` and `<unistd.h>`. The [[slopcc|cc]] driver selects `start.o` and `libsloplibc.a`. When working in the Slopinux sources, use the component's existing rules so the linker map remains available.

## Interfaces

| Header | Example use |
|---|---|
| `stdio.h` | `printf` and `snprintf` formatting, stream operations |
| `stdlib.h`, `string.h` | Dynamic memory, environment access, comparing and copying data |
| `unistd.h`, `fcntl.h` | File descriptors, processes, pipes, `execve` |
| `sys/wait.h`, `signal.h`, `poll.h` | Waiting for processes and events |
| `dirent.h`, `sys/stat.h` | Reading directories and metadata |
| `pwd.h`, `grp.h`, `shadow.h` | Reading and validating account databases |
| `slopconfig.h` | Shared `key = value` configuration parser |
| `slopresolv.h` | Name resolution and opening TCP connections |

## I/O errors

A raw system call returns an error as a negative number. Public `read` and `write` functions return `-1` on error and set `errno`. They do not automatically retry after `EINTR`. When writing, also check for a shorter positive result. The following snippet returns `0` after writing the entire buffer, or `-1` on error:

```c
#include <errno.h>
#include <unistd.h>

int write_all(int fd, const char *buf, size_t left)
{
    while (left != 0) {
        ssize_t n = write(fd, buf, left);
        if (n < 0 && errno == EINTR)
            continue;
        if (n <= 0) {
            if (n == 0)
                errno = EIO;
            return -1;
        }
        buf += n;
        left -= (size_t)n;
    }
    return 0;
}
```

For a non-blocking descriptor, the caller must decide how to handle `EAGAIN` and partial progress. For stream-level buffering, use the `stdio` functions and check the result of flushing and closing the stream.

## ELF audit

During project builds, GCC works with `-ffreestanding`, `-fno-builtin`, and `-nostdinc`, among others. Linking uses `-static -no-pie -nostdlib -nostartfiles -nodefaultlibs`. The compiler can still generate, for example, a call to `memcpy` when copying a large structure.

On the host after `make` in the main repository, you can inspect a program without running it:

```sh
readelf -h build/bin/slopsh
readelf -l build/bin/slopsh
readelf -d build/bin/slopsh
nm -u build/bin/slopsh
```

Expect ELF64 for x86-64, no `INTERP` or `DYNAMIC` segments, no dynamic section, and no undefined symbols. This is only part of the check. `scripts/elf-audit.py` also checks the linker map and the origin of objects and helper functions. A statically linked foreign library may leave no `DT_NEEDED` behind.

## Tests

In the `sloplibc` repository, `make libc-test-run` runs the library suites, `make malloc-debug-run` tests allocation and deallocation, and `make run-test-libc` runs tests in QEMU. If a UBSan variant fails, see [[testing#ubsan-trap|how to analyze the trap]].

Sources: [sloplibc repository](https://github.com/Slopinux/sloplibc/tree/c35656f4124d2d432d6d7cbce50dc0d67e0a1be3), [interface and test inventory](https://github.com/Slopinux/sloplibc/blob/c35656f4124d2d432d6d7cbce50dc0d67e0a1be3/docs/sloplibc/STATUS.md), [architecture](https://github.com/Slopinux/slopinux/blob/f672113e8cc1badd79f61d78aa80b19c1a06cee9/docs/ARCHITECTURE.md), `scripts/toolchain.mk`, [ELF audit](https://github.com/Slopinux/slopinux/blob/f672113e8cc1badd79f61d78aa80b19c1a06cee9/scripts/elf-audit.py).
