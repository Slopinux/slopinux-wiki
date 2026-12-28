# Editing the wiki

We submit changes through GitHub. Fork the repository, edit files on your computer, and send a pull request (PR) to [Slopinux/slopinux-wiki](https://github.com/Slopinux/slopinux-wiki). To change an article, you only need the wiki repository and the generator. You do not need the system code or write access to the Slopinux organization.

## Fork and local copy

1. Sign in to GitHub and open the [fork creation form](https://github.com/Slopinux/slopinux-wiki/fork).
2. In the **Owner** field, choose your account. Keep the name `slopinux-wiki` and click **Create fork**.
3. On your computer, install Git, `make`, and Python 3.10 or newer. In a terminal, go to the directory where you want to keep both projects. Replace `YOUR_LOGIN` with your GitHub username.

```sh
git clone https://github.com/Slopinux/slopwiki.git
git clone https://github.com/YOUR_LOGIN/slopinux-wiki.git
cd slopinux-wiki
git remote add upstream https://github.com/Slopinux/slopinux-wiki.git
git switch -c fix-slopsh
```

`origin` points to your fork, and `upstream` points to the shared wiki repository. You fetch the generator only for previewing. If you already have it in `../slopwiki/`, skip the first command.

## Editing and preview

Open an article file in your editor, for example `pages/slopsh.md`. Each page is one UTF-8 text file. The file name without `.md` is the page ID. The first line contains the title. If you add an article, link to it from related content and choose a group for it in `pages/menu.txt`.

After saving your changes, run this in `slopinux-wiki/`:

```sh
make check
make
git status --short
```

Open `build/site/index.html` in a browser. Check the changed article and follow its links. If the check reports an error, fix the source and repeat both `make` commands. See [[#generating]] for more details.

## Commit and push changes

Stage only files that belong to the change. The example below uses `pages/slopsh.md`. Change the path and message to match your edit. For a new page, also stage the changed menu file and the article that links to it.

```sh
git add -- pages/slopsh.md
git diff --cached
```

> Review the full result before committing. Forks and PRs are public. Do not include passwords, tokens, keys, private data, or files from `build/`. If you staged a file by mistake, remove it from the staging area with `git restore --staged -- path`.

```sh
git commit -m "wiki: fix example in the slopsh article"
git push -u origin fix-slopsh
```

## Pull request

1. Open your fork on GitHub and click **Compare & pull request**. If the button does not appear, open the [comparison page](https://github.com/Slopinux/slopinux-wiki/compare) and choose **compare across forks**.
2. Set **base repository** to `Slopinux/slopinux-wiki`, and choose `main` as **base**. Under **head repository**, choose `YOUR_LOGIN/slopinux-wiki`, and choose branch `fix-slopsh` in **compare**.
3. Check the file list and diff. Give a short title, describe why the change is needed, include the `make check` result, and explain what you checked in a browser or on a running system. Click **Create pull request**.

If a reviewer asks for changes, make them on the same branch, check the result again, stage the changed files, and run another `git commit` and `git push`. GitHub updates the open PR automatically.

After your change is accepted, start the next change in `slopinux-wiki/` from the current `main`. Choose a new branch name for it:

```sh
git switch main
git pull --ff-only upstream main
git switch -c next-fix
```

## Article scope

Start with the reader's task. Make clear whether it concerns the host, the guest serial console, a graphical terminal, Live, or a disk-based system. State required privileges. For commands that change state, include a result check and a way back to the previous state. Put data-loss warnings before the command.

Test examples in the image they refer to. For variable results such as PIDs and timings, describe which fields to compare. At the end, point to the source file, configuration, or test in the Slopinux repository. Label planned features as plans. When changing the system version, check related articles too.

## File names

Use lowercase letters `a`–`z`, digits, `_`, and `-`. Start with a letter or digit. `index.md` is the home page, and the name `all` is reserved for the generated page index (`all.html`). Keep all `.md` files directly in `pages/`. Titles and body text may contain Unicode characters.

## Example page

```md
# My guide

Start with [[building|building the system]].

## First steps

- Run `make run`.
- See [[slopsh#history]].
```

## Links

`[[slopsh]]` inserts the page title: [[slopsh]]. After a vertical bar you can provide a different label, for example `[[slopsh|shell]]`. Click a section heading to read its ID from the address.

A link to a section in the same file looks like `[[#links]]`. Every page automatically gets backlinks at the bottom.

A section ID comes from the heading converted to lowercase. Spaces and punctuation become hyphens; duplicates get suffixes `-2`, `-3`, and so on. After changing a heading, update links that point to that section too. For external addresses, use `[label](https://example.org)`.

## Formatting

- Separate paragraphs with a blank line. Use `## Section` and `### Subsection` with plain-text titles.
- Emphasize terms with `**bold**`, and commands and paths with single backticks. Do not nest formatting.
- Start list lines with `- ` or `1. `. Start quotations and warnings with `> `.
- Start and end every table row with a vertical bar. The first row is the header. Keep the same number of columns.
- Open and close code blocks with three backticks. `console` adds a prompt before each line, so use `text` or `sh` for output and multi-line commands.

## Generating

In the `slopinux-wiki/` directory, run:

```sh
make check
make
```

These commands assume the [slopwiki generator](https://github.com/Slopinux/slopwiki) is in `../slopwiki/`. For another location, use `make check SLOPWIKI=/path/to/slopwiki.py` and `make SLOPWIKI=/path/to/slopwiki.py`. The build enables full-text search on `all.html`; without JavaScript the complete index still works. New articles appear in the index. Set the order and groups in `pages/menu.txt`, and add a page ID and SVG path to `theme/icons.txt` if you want a distinct menu icon.

`make check` verifies local links and section IDs, among other things, and compares two independent builds. It does not run examples from articles or query external servers. Before publishing, review tables, code blocks, and links in a browser. Edit files in `pages/`; the next build replaces changes in `build/site/`.
