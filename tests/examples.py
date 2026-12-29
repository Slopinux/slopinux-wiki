"""Paste the shell examples that start a downloaded or built image, and see that they stop when something is wrong.

A reader pastes a block as a whole, and the shell goes on after a line that failed. So each step has to depend on the
one before it: a wrong checksum must not start QEMU, and no file that was there before may change. curl, make and QEMU
are stand-ins here and the images are small files. The website tests its download page with the same class.
"""

import hashlib
import html
from pathlib import Path
import re
import subprocess
import tempfile
import unittest

STAND_INS = {
    "curl": 'for url; do :; done; [ -z "$FAIL_CURL" ] && cp "$SERVER/${url##*/}" .',
    "make": '[ -z "$FAIL_MAKE" ] && mkdir -p build && echo image >build/slopinux.iso && '
            'cp build/slopinux.iso build/slopinux.img && cp build/slopinux.iso build/slopinux-live.iso',
    "git": ":",
    "qemu-system-x86_64": 'echo "$*" >>"$STARTED"',
}
OLD_SIZE = 2 * 1024 ** 3 + 8  # larger than the disk of the examples, so that truncate would cut it


def markdown(page, language="sh|console"):
    """The code blocks of a wiki page."""
    return re.findall(rf"^```(?:{language})\n(.*?)^```", Path(page).read_text(), re.S | re.M)


def by_id(page, *names):
    """The blocks of an HTML page with these ids."""
    text = Path(page).read_text()
    return [html.unescape(re.search(rf'id="{name}">(.*?)</code>', text, re.S)[1]) for name in names]


class Examples(unittest.TestCase):
    def paste(self, code, *, change=None, missing=None, **failures):
        """Run the code where the downloads lie, and return the arguments of each start of QEMU."""
        with tempfile.TemporaryDirectory() as tmp:
            top = Path(tmp)
            tools, server, place = top / "tools", top / "server", top / "place"
            for directory in (tools, server, place, place / "slopinux-vm"):
                directory.mkdir()
            for name, script in STAND_INS.items():
                (tools / name).write_text(f"#!/bin/sh\n{script}\n")
                (tools / name).chmod(0o755)
            if "mktemp" in failures:
                (tools / "mktemp").write_text("#!/bin/sh\nexit 1\n")
                (tools / "mktemp").chmod(0o755)
            sums = ""
            for name in ("slopinux.iso", "slopinux.iso.report", "slopinux-live.iso"):
                sums += f"{hashlib.sha256(name.encode()).hexdigest()}  {name}\n"
                if name != missing:
                    (server / name).write_text(name + ("changed" if name == change else ""))
            (server / "SHA256SUMS").write_text(sums)
            for file in server.iterdir():
                (place / file.name).write_bytes(file.read_bytes())
            with (place / "disk.img").open("wb") as disk:
                disk.seek(OLD_SIZE - 8)
                disk.write(b"old disk")
            def contents(path):
                state = path.stat()  # the disk is too large to read
                return (state.st_size, state.st_mtime_ns) if path.name == "disk.img" else path.read_bytes()

            before = {path: contents(path) for path in place.iterdir() if path.is_file()}
            started = top / "started"
            started.touch()
            result = subprocess.run(["bash"], input=code, text=True, cwd=place, capture_output=True, timeout=20, env={
                "PATH": f"{tools}:/usr/bin:/bin", "SERVER": str(server), "STARTED": str(started),
                "FAIL_CURL": failures.get("curl", ""), "FAIL_MAKE": failures.get("make", "")})
            for path, old in before.items():
                self.assertEqual(contents(path), old, f"the old {path.name} changed")
            starts = started.read_text().splitlines()
            for start in starts:
                for file in re.findall(r"(?:file=|-cdrom )([^, ]+)", start):
                    path = place / file
                    self.assertTrue(path.is_file(), f"{file} is not there: {result.stderr}")
                    self.assertNotEqual(path, place / "disk.img")
            return starts

    def downloaded(self, code, image, starts=1):
        """Only the image with the right checksum is started."""
        self.assertEqual(len(self.paste(code)), starts)
        self.assertEqual(self.paste(code, change=image), [])
        self.assertEqual(self.paste(code, missing=image), [])


class Wiki(Examples):
    def test_installation(self):
        download, build, boot, *_ = markdown("pages/installation.md", "sh")
        self.assertIn("curl", download)
        self.downloaded(download + boot, "slopinux.iso")
        self.assertEqual(self.paste(download + boot, curl="yes"), [])
        self.assertEqual(self.paste(download + boot, mktemp="yes"), [])
        self.assertEqual(len(self.paste(build + boot)), 1)
        self.assertEqual(self.paste(build + boot, make="yes"), [])
        self.assertEqual(self.paste(build + boot, mktemp="yes"), [])

    def test_disk_image(self):
        boot = markdown("pages/installation.md", "sh")[2].rpartition("\nboot ")[0] + "\nboot\n"
        disk = next(block for block in markdown("pages/installation.md", "sh") if "make image" in block)
        self.assertEqual(len(self.paste(disk + boot)), 1)
        self.assertEqual(self.paste(disk + boot, make="yes"), [])

    def test_live(self):
        download, build, *_ = markdown("pages/live.md", "sh")
        self.downloaded(download, "slopinux-live.iso")
        for block in (build, next(block for block in markdown("pages/building.md") if "make live-iso" in block)):
            self.assertEqual(len(self.paste(block)), 1)
            self.assertEqual(self.paste(block, make="yes"), [])


if __name__ == "__main__":
    unittest.main()
