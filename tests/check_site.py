"""Build the actual wiki twice and follow its local references offline."""

from html.parser import HTMLParser
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest


class Document(HTMLParser):
    def __init__(self, content):
        super().__init__()
        self.ids = []
        self.urls = []
        self.feed(content.decode())
        self.close()

    def handle_starttag(self, tag, attrs):
        for key, value in attrs:
            if key == "id":
                self.ids.append(value)
            if key in ("href", "src"):
                self.urls.append(value)


class SiteTest(unittest.TestCase):
    def build(self):
        Path("build").mkdir(exist_ok=True)
        with tempfile.TemporaryDirectory(dir="build") as output:
            subprocess.run([sys.executable, generator, "--search", "full", "-o", output],
                           check=True, timeout=10, stdout=subprocess.DEVNULL)
            return {p.name: p.read_bytes() for p in Path(output).iterdir()}

    def test_wiki_offline(self):
        files = self.build()
        self.assertEqual(files, self.build())
        self.assertIn("landscape.svg", files)
        self.assertIn(b'id="wiki:search"', files["all.html"])
        docs = {name: Document(data) for name, data in files.items() if name.endswith(".html")}
        expected = {p.stem + ".html" for p in Path("pages").glob("*.md")}
        self.assertEqual(set(docs), expected | {"all.html"})
        self.assertIn("index.html", docs)
        for name, doc in docs.items():
            self.assertIn(name, docs["all.html"].urls)
            self.assertEqual(len(doc.ids), len(set(doc.ids)))
            for url in doc.urls:
                if url.startswith(("https://", "http://")):
                    continue
                dest, _, anchor = url.partition("#")
                self.assertIn(dest or name, files)
                if anchor:
                    self.assertIn(anchor, docs[dest or name].ids)


if __name__ == "__main__":
    generator = sys.argv.pop(1)
    unittest.main()
