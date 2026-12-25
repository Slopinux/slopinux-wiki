# Slopinux Wiki

The English-language Slopinux wiki content and theme. License: [MIT](LICENSE).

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

Open `build/site/index.html` in a browser. `make check` verifies links and
checks that two builds produce identical files. You can also invoke the
generator directly: `../slopwiki/slopwiki.py`. If it lives elsewhere, pass
`make SLOPWIKI=/path/to/slopwiki.py`.

- `pages/*.md` — articles, including the home page `index.md` and the
  [editing guide](pages/editing.md).
- `pages/menu.txt` — menu layout.
- `theme/` — template, styles, icons, logo, and illustration.
- `build/site/` — generated wiki, ready to copy to a server or read offline.
