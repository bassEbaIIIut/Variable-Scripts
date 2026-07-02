# Variable Scripts

A small collection of dependency-free command-line utilities for everyday
file management. Every script is a single file that runs on any Python 3.8+
interpreter with no third-party packages, so you can drop it anywhere and
use it right away.

## Scripts

### `dedup.py` — find duplicate files
Groups files by identical content (SHA-256) and reports how much space you
could reclaim. Safe by default: it only lists duplicates unless you ask it
to delete them.

```bash
python scripts/dedup.py ~/Downloads ~/Pictures
python scripts/dedup.py ~/Downloads --min-size 1024 --delete
```

### `dirsize.py` — analyze disk usage
Shows the total size of a directory, the largest files in it, and a
breakdown of space used by file extension.

```bash
python scripts/dirsize.py ~/Projects
python scripts/dirsize.py /var/log --top 20
```

### `renamer.py` — bulk-rename files
Rename many files at once with find/replace, case conversion, space
replacement, or sequential numbering. Prints a preview by default and
checks for name collisions before touching anything.

```bash
python scripts/renamer.py ./photos --spaces-to-underscores --lower
python scripts/renamer.py ./photos --number --prefix vacation_ --width 3 --apply
```

## Requirements

Python 3.8 or newer. No installation and no dependencies.

## License

Released under the MIT License. See [LICENSE](LICENSE).
