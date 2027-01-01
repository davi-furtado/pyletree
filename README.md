<div align="center">

<img src="https://raw.githubusercontent.com/davi-furtado/pyletree/main/docs/assets/logo.svg" width="128" height="128" alt="" />

# PyleTree

_A simple and fast CLI tool to generate directory tree diagrams._

<img src="https://raw.githubusercontent.com/davi-furtado/pyletree/main/.github/icons/python.svg" width="48" height="48" alt="Python" title="Python" />

[![PyPI](https://img.shields.io/pypi/v/pyletree?style=for-the-badge&logo=pypi&logoColor=white&color=orange)](https://pypi.org/project/pyletree/)
[![License MIT](https://raw.githubusercontent.com/davi-furtado/pyletree/main/.github/icons/license-mit.svg)](https://github.com/davi-furtado/pyletree/blob/main/LICENSE)

🇺🇸 English | [🇧🇷 Português](https://github.com/davi-furtado/pyletree/blob/main/pt.md)

[See the docs](https://davi-furtado.github.io/pyletree/)

</div>

## About

PyleTree prints the structure of a folder as a tree, in the terminal or from your own Python code. It is a fork of RP Tree, by Leodanis Pozo Ramos.

![PyleTree in the terminal, showing a project with file and folder sizes](https://raw.githubusercontent.com/davi-furtado/pyletree/main/docs/assets/capa.svg)

### Table of contents

- [Features](#features)
- [Installation](#installation)
- [Usage](#usage)
- [Options](#options)
  + [General](#general)
  + [Modes](#modes)
  + [Ordering](#ordering)
  + [Size](#size)
  + [Display](#display)
  + [Ignoring](#ignoring)
  + [Depth](#depth)
  + [Output Formats](#output-formats)
- [Examples](#examples)
- [Python API](#python-api)
  + [Basic Usage](#basic-usage)
  + [Parameters](#parameters)
  + [Methods](#methods)
- [Sample Output](#sample-output)
- [Development](#development)
- [Release history](#release-history)
- [Contributing](#contributing)
- [Authors](#authors)
- [License](#license)

## Features

- Clean and readable tree output
- `.gitignore` support (it does not ignore either the `.git` directory or the `.gitignore` file; if you want to ignore them, add them to the ignore patterns)
- Custom ignore patterns
- Include-only filter patterns with smart directory inclusion
- Depth limiting
- Flexible sorting (alphabetical, directories/files first, by size)
- Reverse sort order
- File and directory size display
- Path-focused tree view
- Text-only mode with configurable indentation
- Dictionary (JSON) output format
- Optional compact mode (`--no-pipes`)
- Full Python API with `FileTree` class

## Installation

PyleTree needs Python 3.10 or later.

### From PyPI

```bash
pip install pyletree
```

### Local

```bash
git clone https://github.com/davi-furtado/pyletree.git
cd pyletree
pip install -e .
```

### With Docker

Instead of the steps above, with [Docker](https://docs.docker.com/get-started/get-docker/) installed, run this in the project folder:

```bash
docker build -t pyletree .
docker run --rm -v "${PWD}:/data:ro" pyletree
```

The second command prints the current folder, which shows up as `data/`. Options go at the end, for example `pyletree -dl 2`.

## Usage

```bash
pyletree [ROOT_DIR]
```

If no directory is provided, the current directory is used:

```bash
pyletree
```

Show help:

```bash
pyletree -h
```

## Options

### General

- `-h`, `--help` Show help message
- `-v`, `--version` Show version

### Modes

- `-do`, `--dir-only` Show directories only
- `-fo`, `--files-only` Show files only

### Ordering

- `-d`, `--dirs-first` List directories before files
- `-f`, `--files-first` List files before directories
- `-r`, `--reverse` Reverse alphabetical sort order

> Alphabetical order is always applied as base sorting.

### Size

- `-fs`, `--file-size` Display individual file sizes
- `-ds`, `--dir-size` Display cumulative sizes for directories
- `-b`, `--big-first` Order entries by size (largest first)
- `-s`, `--small-first` Order entries by size (smallest first)

> Size sorting (`-b`/`-s`) is mutually exclusive with ordering (`-d`/`-f`).

### Display

- `-n`, `--no-pipes` Remove vertical pipes between branches
- `-p`, `--path-tree` Generate a view focused exclusively on full paths
- `-bs`, `--backslash` Display paths with Windows-style backslashes
- `-t [N]`, `--text-only [N]` Text-only mode: tree in plain text with `N` spaces indentation (default: 2). Cannot be used with `-n`

### Ignoring

- `-git [DIR ...]`, `--git [DIR ...]` Ignore `.git` folder and respect rules from given `.git` directories or directories containing `.git` (defaults to current dir if omitted but flag is used)
- `-g [DIR_OR_FILE ...]`, `--gitignore [DIR_OR_FILE ...]` Respect `.gitignore` rules from given paths/dirs (defaults to current dir if omitted)
- `-i PATTERN [PATTERN ...]`, `--ignore PATTERN [PATTERN ...]` Ignore files/directories matching gitignore-style patterns
- `-fi PATTERN [PATTERN ...]`, `--filter PATTERN [PATTERN ...]` Include only files or directories matching gitignore-style patterns

### Depth

- `-dl N`, `--depth-level N` Limit tree depth (must be >= 0)

### Output Formats

- `-dt [N]`, `--dict-tree [N]` Output the tree structure as a JSON dictionary. `N` defines indentation spaces for CLI display only (default: 2). Use `0` for compact output

## Examples

Basic:

```bash
pyletree
```

Directories first:

```bash
pyletree . -d
```

Files only:

```bash
pyletree . -fo
```

Limit depth:

```bash
pyletree . -dl 2
```

Dictionary output:

```bash
pyletree . -dt 4
```

Ignore entries:

```bash
pyletree . -i node_modules dist .git
```

Filter entries with patterns:

```bash
pyletree . -fi *.py docs/
```

Use `.gitignore`:

```bash
pyletree . -g
```

No pipes mode:

```bash
pyletree . -n
```

Show file sizes:

```bash
pyletree . -fs
```

Show directory sizes:

```bash
pyletree . -ds
```

Sort by size (biggest first):

```bash
pyletree . -b -fs
```

Sort by size (smallest first):

```bash
pyletree . -s -fs
```

Reverse alphabetical order:

```bash
pyletree . -r
```

Path tree mode:

```bash
pyletree . -p
```

Windows-style paths:

```bash
pyletree . -p -bs
```

Text-only mode (4-space indent):

```bash
pyletree . -t 4
```

Git mode (ignore `.git` and apply `.gitignore` rules):

```bash
pyletree . -git
```

Combine options:

```bash
pyletree src/ -d -fs -dl 3 -i __pycache__
```

## Python API

You can also use PyleTree programmatically in your own Python code using the `FileTree` class. It returns an iterable that can also be printed directly.

### Basic Usage

```python
from pyletree import FileTree

# Create a tree for the current directory
tree = FileTree()

# Print the tree directly
print(tree)

# Or iterate over its lines
for line in tree:
    print(line)

# You can configure it with the same options of the CLI
custom_tree = FileTree(
    root_dir='src/',
    dir_only=True,
    ignore=['__pycache__']
)
print(custom_tree)
```

### Parameters

All parameters (except `root_dir`) are keyword-only:

| Parameter | Type | Default | Description |
| ------------------- | ----------------------------- | ------- | -------------------------------------------------------------------- |
| `root_dir` | `str \| Path` | `'.'` | Root directory path |
| `dir_only` | `bool` | `False` | Show directories only |
| `files_only` | `bool` | `False` | Show files only |
| `dirs_first` | `bool` | `False` | List directories before files |
| `files_first` | `bool` | `False` | List files before directories |
| `no_pipes` | `bool` | `False` | Remove vertical pipes between branches |
| `ignore` | `list[str] \| None` | `None` | Gitignore-style patterns to ignore |
| `filter` | `list[str] \| None` | `None` | Gitignore-style patterns to include only |
| `use_gitignore` | `bool \| str \| Path \| list` | `False` | Respect `.gitignore` rules. `True` uses current dir, or pass path(s) |
| `depth_level` | `int \| None` | `None` | Limit tree depth |
| `path_tree` | `bool` | `False` | Display full paths instead of names |
| `backslashed_paths` | `bool` | `False` | Display paths with Windows-style backslashes |
| `text_only` | `bool` | `False` | Plain text mode (no special characters) |
| `text_only_indent` | `int` | `2` | Indentation spaces for text-only mode |
| `file_size` | `bool` | `False` | Show individual file sizes |
| `dir_size` | `bool` | `False` | Show cumulative directory sizes |
| `sort_size` | `str \| None` | `None` | Sort by size: `'big'` or `'small'` |
| `reverse` | `bool` | `False` | Reverse alphabetical sort order |

### Methods

#### `get_tree() -> str`

Returns the tree as a formatted string:

```python
tree = FileTree('src/')
output = tree.get_tree()
```

#### `get_dict_tree() -> dict`

Returns the tree as a nested dictionary-like structure.
When `file_size=False` folder contents are represented as lists of names and nested dictionaries:

```python
tree = FileTree('src/')
data = tree.get_dict_tree()
# {'src/': ['main.py', 'utils.py', {'subfolder': ['README.md']}]}

# With file sizes
tree = FileTree('src/', file_size=True)
data = tree.get_dict_tree()
# {'src/': {'main.py': '1.2 KB', 'utils.py': '856 B'}}
```

#### `get_path(pattern) -> list[Path]`

Search for files or directories matching a pattern. Returns a list of resolved `Path` objects:

```python
tree = FileTree()

# Exact name match
tree.get_path('main.py')

# Glob pattern
tree.get_path('*.py')

# Path pattern
tree.get_path('src/*.py')
```

#### `dict(tree)`

`FileTree` supports `dict()` conversion through `keys()` and `__getitem__()`:

```python
tree = FileTree('src/')
data = dict(tree)
```

#### Iterating

`FileTree` is iterable — each iteration yields one line of the tree:

```python
tree = FileTree()
for line in tree:
    print(line)
```

#### String conversion

`str(tree)` or `print(tree)` returns the full tree as a string:

```python
tree = FileTree()
print(tree)           # prints the tree
text = str(tree)      # stores as string
```

## Sample Output

### Default

```text
project/
│
├── src/
│   ├── main.py
│   └── utils.py
│
├── tests/
│   └── test_main.py
│
└── README.md
```

### No pipes (`-n`)

```text
project/
├── src/
│   ├── main.py
│   └── utils.py
├── tests/
│   └── test_main.py
└── README.md
```

### Text-only mode (`-t`)

```text
project/
  src/
    main.py
    utils.py
  tests/
    test_main.py
  README.md
```

### Path tree (`-p`)

```text
C:/Users/user/project/
│
├── C:/Users/user/project/src/
│   ├── C:/Users/user/project/src/main.py
│   └── C:/Users/user/project/src/utils.py
│
├── C:/Users/user/project/tests/
│   └── C:/Users/user/project/tests/test_main.py
│
└── C:/Users/user/project/README.md
```

### File sizes (`-fs`)

```text
project/
│
├── src/
│   ├── main.py (1.2 KB)
│   └── utils.py (856 B)
│
├── tests/
│   └── test_main.py (420 B)
│
└── README.md (3.1 KB)
```

### Directory sizes (`-ds`)

```text
project/ (5.6 KB)
│
├── src/ (2.1 KB)
│   ├── main.py
│   └── utils.py
│
├── tests/ (420 B)
│   └── test_main.py
│
└── README.md
```

### Dictionary output (`-dt`)

```json
{
  "project/": {
    "src/": {
      "main.py": null,
      "utils.py": null
    },
    "tests/": {
      "test_main.py": null
    },
    "README.md": null
  }
}
```

## Development

```bash
git clone https://github.com/davi-furtado/pyletree.git
cd pyletree
uv sync --all-groups
uv run pytest
uv run ruff check .
```

### Documentation

- Live docs: https://davi-furtado.github.io/pyletree
- Docs are automatically rebuilt on push to `main` via GitHub Actions.

### Structure

Generated with [PyleTree](https://github.com/davi-furtado/pyletree) (`pyletree -git -d -n -i ".github/icons/*"`); the comments were added by hand:

```text
pyletree/
├── .github/
│   ├── ISSUE_TEMPLATE/
│   │   ├── bug_report.yml
│   │   └── feature_request.yml
│   ├── icons/           # images of this README and their links
│   ├── workflows/
│   │   ├── catch_version.py
│   │   ├── ci.yml       # checks the code on every push and pull request
│   │   ├── docs.yml     # publishes the documentation
│   │   └── release.yml
│   └── PULL_REQUEST_TEMPLATE.md
├── docs/                # documentation website
│   ├── assets/
│   │   ├── capa.svg
│   │   ├── capa.webp
│   │   └── logo.svg     # PyleTree logo
│   ├── stylesheets/     # documentation colors
│   ├── api.md
│   ├── index.md
│   └── usage.md
├── src/
│   └── pyletree/
│       ├── __init__.py
│       ├── __main__.py
│       ├── cli.py       # command-line options
│       ├── py.typed
│       └── pyletree.py  # tree generation and Python API
├── tests/               # automated tests
│   └── test_pyletree.py
├── .dockerignore
├── .editorconfig
├── .gitattributes
├── .gitignore
├── .python-version
├── AGENTS.md
├── CHANGELOG.md
├── Dockerfile           # Docker image
├── LICENSE
├── pt.md                # this README in Portuguese
├── pyproject.toml
├── README.md
├── uv.lock
└── zensical.toml        # documentation website settings
```

## Release history

### 2.8.1

- The CLI no longer fails on Windows when the output is redirected; it is forced to UTF-8.

### 2.8.0

- The minimum Python version is now 3.10.
- Gitignore-style negations (`!pattern`) work in `ignore`, and `.gitignore` files in subdirectories are honored.
- `FileTree` raises `ValueError` for contradictory options.
- Fixes for symlink loops, filters and caches.

### 2.7.0

- Added `backslashed_paths` to the Python API.
- Added `-bs`/`--backslash` to display paths with Windows-style backslashes.

### 2.6.4

- Docs website improved
- Changed `Pyletree` to `PyleTree` on docstrings

### 2.6.3

Changing manual cache to `lru_cache`

### 2.6.2

Internal improvements

### 2.6.1

Bug fixes & Improvements

### 2.6.0

#### Enhancements

- Added `--text-only` alias for the `-t` option.
- Swapped CLI short aliases for git mode and gitignore mode:
  + `-git` now maps to `--git`
  + `-g` now maps to `--gitignore`
- Added optional `N` indentation parameter to `-dt`/`--dict-tree` for CLI display (default 2, 0 for compact output).
- Updated documentation and examples to reflect the new CLI aliases and `dict-tree` display behavior.

### 2.5.0

#### Enhancements

- Added comprehensive docstrings across the `FileTree` class and CLI entry points.
- Improved typing annotations for `FileTree`, including iterator and mapping return types.
- Updated public Python API to snake_case method names and aligned README documentation.

### 2.4.0

#### API Changes

- `FileTree` instance attributes are now **public**. All user-configured parameters (`root_dir`, `dir_only`, `files_only`, `dirs_first`, `files_first`, `no_pipes`, `ignore`, `depth_level`, `path_tree`, `text_only`, `text_only_indent`, `file_size`, `dir_size`, `sort_size`, `reverse`) can be accessed directly without the `_` prefix.
  + Example: `tree.root_dir`, `tree.depth_level`, `tree.dir_only`
  + Internal attributes (`_tree_deque`, `_size_cache`, `_gitignore_list`, `_filter_cache`, `_ignore_spec`, `_filter_spec`) remain private.

#### Documentation

- Complete README with all CLI options, full API reference, and expanded examples.

### 2.3.1

- Improve README.md
- Improve code

### 2.3.0

#### Enhancements

- Integrated `-di`/`--dict-indent` into `-dt`/`--dict-tree`.
  + Example: `pyletree . -dt 4` (4-space indentation)
  + Example: `pyletree . -dt 0` (compact, no indentation)

### 2.2.0

#### Enhancements

- `-dt`/`--dict-tree` | Enhanced Dictionary Output: improved dictionary format with configurable indentation. Now returns `{root: {tree...}}` format and supports custom indentation via `-dt N`/`--dict-tree N` (default 2).
  + Example: `pyletree . -dt 4` (4-space indentation)
  + Example: `pyletree . -dt 0` (compact, no indentation)
  + Better structured output for programmatic use

### 2.1.0

#### New Features

- `-fi`/`--filter` | Include Patterns: display only files and directories matching gitignore-style patterns. Supports multiple patterns and maintains tree hierarchy by including parent directories of matching files.
  + Example: `pyletree . -fi *.py src/`
  + Smart directory inclusion: shows parent folders even if they don't match the pattern directly
  + Caching optimization for large directory trees

### 2.0.1

- `-g`/`--git` now accepts only directories or `.git` directories, or directories containing a `.git` folder.
- `-gi`/`--gitignore` continues to accept either a `.gitignore` file or the containing directory.

### 2.0.0

#### Visual & Metadata

- `-p`/`--path-tree` | Path Tree: generates a view focused exclusively on the paths of files and directories.
- `-t [N]` | Text-Only Mode: generates the tree in plain text (without special characters). Accepts an optional parameter `N` to define the indentation (default: 2 spaces). Can't be used with `-n`.
- `-fs`/`--file-size` | File Sizes: toggle visibility of individual file sizes.
- `-ds`/`--dir-size` | Directory Sizes: display cumulative sizes for folders.
- [`-b`/`--big-first` | `-s`/`--small-first`] | Smart Sorting: order tree entries by size (descending/ascending).

#### Filtering & Data Structures

- `-dt`/`--dict-tree` | Dictionary format: output the tree structure as a native Python dictionary. Use `-dt N`/`--dict-tree N` for indentation (default 2). Format: {root: {tree...}}
- Global File Filter: support for excluding/including files based on patterns or extensions.
- Add patterns to `-i` / `--ignore` option.

#### API Enhancements

- `FileTree.get_path(pattern)`: new method to programmatically retrieve the full path of a specific file or directory within the tree.
- Add `dict(FileTree)` method to convert the tree to a dictionary.
- Add `FileTree.get_tree()` method to convert the tree to a string.
- Add `FileTree.get_dict_tree()` method to convert the tree to a dictionary.

### 1.1.0

- Removed `-o` / `--output-file` option
- Added `FileTree` class for programmatic usage in Python scripts.

### 1.0.0

- Initial release

Every version is in the [CHANGELOG](https://github.com/davi-furtado/pyletree/blob/main/CHANGELOG.md).

## Contributing

Contributions are welcome! Whether you're reporting bugs, requesting features, or submitting code, please follow these guidelines:

### Getting Started

1. Fork the repository
2. Clone your fork: `git clone https://github.com/YOUR_USERNAME/pyletree.git`
3. Create a feature branch: `git checkout -b feat/your-feature`
4. Install development dependencies: `uv sync --all-groups`

### Before Submitting a PR

- Run the CLI locally to test your changes: `python -m pyletree . -dl 1`
- Test the Python API: `python -c "from pyletree import FileTree; print(FileTree('.'))"`
- Update README, docs, and docstrings if your changes affect the user-facing API
- Update CHANGELOG.md with your changes

### Code Standards

See [AGENTS.md](https://github.com/davi-furtado/pyletree/blob/main/AGENTS.md#key-patterns-and-conventions) for the CLI and API conventions. Public functions and methods need type hints and Google-style docstrings.

### Reporting Issues

Use the [Bug Report](https://github.com/davi-furtado/pyletree/issues/new?template=bug_report.yml) or [Feature Request](https://github.com/davi-furtado/pyletree/issues/new?template=feature_request.yml) templates on GitHub.

### Release Process

Version bumps in `pyproject.toml` trigger automatic:

1. Git tag creation (e.g., `v2.7.0`)
2. Package build (wheel + source dist)
3. PyPI publication

For repository maintainers: See [AGENTS.md](https://github.com/davi-furtado/pyletree/blob/main/AGENTS.md) for full architecture and contribution workflow.

## Authors

- [Davi Reis Furtado](https://github.com/davi-furtado)
- Leodanis Pozo Ramos: author of the original RP Tree

## License

_PyleTree_ is distributed under the MIT license. See [LICENSE](https://github.com/davi-furtado/pyletree/blob/main/LICENSE) for more information.
