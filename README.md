# Slopinux Wiki

The English-language Slopinux documentation and wiki content and theme. It contains the system guides that previously lived under the website’s `/docs/` path, organized around the wiki menu. License: [MIT](LICENSE).

Want to improve an article? Fork this repository, make changes in your copy,
and open a pull request against `Slopinux/slopinux-wiki` on the `main` branch.
[Step-by-step instructions](pages/editing.md).

For a local preview you need Python 3.10+, `make`, and the
[slopwiki](https://github.com/Slopinux/slopwiki) generator in the sibling
directory `../slopwiki/`.

In the `slopinux-wiki/` directory, run:

```sh
make
```

Open `build/site/index.html` in a browser. `make` enables offline full-text
search on the all-pages index. `make check` verifies links and checks that two
builds produce identical files. You can also invoke the generator directly:
`../slopwiki/slopwiki.py`. If it lives elsewhere, pass
`make SLOPWIKI=/path/to/slopwiki.py`.

- `pages/*.md` — articles, including the home page `index.md`, the platform
  guides and the [editing guide](pages/editing.md).
- `pages/menu.txt` — grouped menu layout.
- `theme/` — template, styles, icons, logo, and illustration.
- `build/site/` — generated wiki, ready to copy to a server or read offline.
- `tests/check_site.py` — deterministic offline build and link test.
- `tests/examples.py` — pastes the commands for the ISOs, with stand-ins for `curl`,
  `make` and QEMU, and checks that they stop at the first step that fails.

The generated site is published by the `Slopinux/slopinux.github.io` repository
at <https://slopinux.github.io/wiki/>. All generated links are relative, so the
same output also works from a subdirectory or directly from disk.
