"""This module provides PyleTree main module."""

import sys
from collections import deque
from collections.abc import Iterator, KeysView, Sequence
from fnmatch import fnmatch
from pathlib import Path
from typing import (
    Any,
    Literal,
)

from pathspec import PathSpec

PIPE = "│"
ELBOW = "└──"
TEE = "├──"
PIPE_PREFIX = "│   "
SPACE_PREFIX = "    "


def _compile_patterns(patterns: Sequence[str]) -> PathSpec:
    """Compile gitignore-style patterns, supporting old and new pathspec."""
    try:
        return PathSpec.from_lines("gitignore", patterns)
    except (KeyError, LookupError, ValueError):
        return PathSpec.from_lines("gitwildmatch", patterns)


def _format_path(path: Path, backslashed_paths: bool = False) -> str:
    """Format a filesystem path with the requested separator style."""
    formatted_path = path.as_posix()
    return formatted_path.replace("/", "\\") if backslashed_paths else formatted_path


def _format_size(size_val: int | float | str) -> str:
    """
    Format a size value as a human-readable string.

    Accepts an integer, float, or already formatted string.
    Returns a readable unit string such as "1.2 KB" or "3 B".
    """
    if isinstance(size_val, str):
        return size_val
    size = float(size_val) if isinstance(size_val, int) else size_val
    for unit in ["B", "KB", "MB", "GB", "TB"]:
        if size < 1024.0:
            if unit == "B":
                return f"{int(size)} {unit}"
            return f"{size:.1f} {unit}".replace(".0 ", " ")
        size /= 1024.0
    return f"{size:.1f} PB"


class FileTree:
    """
    Generate a filesystem tree representation for a root directory.

    The tree supports filtering, ignoring patterns, sorting, and
    both textual and dictionary output.
    """

    def __init__(
        self,
        root_dir: Path | str = ".",
        *,
        dir_only: bool = False,
        files_only: bool = False,
        dirs_first: bool = False,
        files_first: bool = False,
        no_pipes: bool = False,
        ignore: Sequence[str] | None = None,
        use_gitignore: bool | str | Path | Sequence[str | Path] = False,
        depth_level: int | None = None,
        path_tree: bool = False,
        backslashed_paths: bool = False,
        text_only: bool = False,
        text_only_indent: int = 2,
        file_size: bool = False,
        dir_size: bool = False,
        sort_size: Literal["big", "small"] | None = None,
        filter: Sequence[str] | None = None,
        filter_patterns: Sequence[str] | None = None,
        reverse: bool = False,
    ) -> None:
        """
        Initialize a FileTree with directory traversal options.

        Parameters are the same as the CLI options and control how the
        directory tree is generated, filtered, sorted, and formatted.
        """
        if dir_only and files_only:
            raise ValueError("dir_only and files_only cannot be used together")
        if dirs_first and files_first:
            raise ValueError("dirs_first and files_first cannot be used together")
        if depth_level is not None and depth_level < 0:
            raise ValueError("depth_level must be >= 0")
        if text_only_indent < 0:
            raise ValueError("text_only_indent must be >= 0")
        if sort_size not in (None, "big", "small"):
            raise ValueError("sort_size must be 'big', 'small' or None")

        self.root_dir = Path(root_dir).resolve()
        self.dir_only = dir_only
        self.files_only = files_only
        self.dirs_first = dirs_first
        self.files_first = files_first
        self.no_pipes = no_pipes
        # Order matters for gitignore-style patterns (negations), so keep it.
        self.ignore: list[str] = list(dict.fromkeys(ignore or []))
        self.depth_level = depth_level
        self._tree_deque: deque[str] = deque()

        self.path_tree = path_tree
        self.backslashed_paths = backslashed_paths
        self.text_only = text_only
        self.text_only_indent = text_only_indent
        self.file_size = file_size
        self.dir_size = dir_size
        self.sort_size = sort_size
        self.reverse = reverse

        self.filter: Sequence[str] | None = (
            filter if filter is not None else filter_patterns
        )

        self._gitignore_list: list[tuple[Path, PathSpec]] = []
        # When True, .gitignore files found in subdirectories are honored too.
        self._nested_gitignore = use_gitignore is True

        self._spec_cache: dict[str, tuple[tuple[str, ...], PathSpec | None]] = {}
        self._reset_caches()

        if use_gitignore is not False:
            if use_gitignore is True:
                gis: Sequence[str | Path] = [self.root_dir]
            elif isinstance(use_gitignore, (str, Path)):
                gis = [use_gitignore]
            else:
                gis = use_gitignore

            for item in gis:
                item_path = Path(item).resolve()
                if item_path.is_file():
                    gitignore_file = item_path
                    gitignore_dir = item_path.parent
                else:
                    gitignore_file = item_path / ".gitignore"
                    gitignore_dir = item_path

                spec = self._read_gitignore(gitignore_file)
                if spec is not None:
                    self._gitignore_list.append((gitignore_dir, spec))

    def _reset_caches(self) -> None:
        """Drop caches derived from the filesystem so each run sees fresh data."""
        self._size_cache: dict[Path, int] = {}
        self._descendant_cache: dict[Path, bool] = {}
        self._nested_cache: dict[Path, PathSpec | None] = {}

    @staticmethod
    def _read_gitignore(gitignore_file: Path) -> PathSpec | None:
        """Parse a .gitignore file, returning None if it is missing/unreadable."""
        if not gitignore_file.is_file():
            return None
        try:
            patterns = gitignore_file.read_text(
                encoding="utf-8", errors="replace"
            ).splitlines()
            return _compile_patterns(patterns)
        except (OSError, ValueError) as e:
            print(
                f"Warning: Error parsing gitignore rule: {e}",
                file=sys.stderr,
            )
            return None

    def _get_spec(self, name: str, patterns: Sequence[str] | None) -> PathSpec | None:
        """Return a compiled spec, rebuilt if the public pattern list changed."""
        key = tuple(patterns or ())
        cached = self._spec_cache.get(name)
        if cached is not None and cached[0] == key:
            return cached[1]
        spec = _compile_patterns(key) if key else None
        self._spec_cache[name] = (key, spec)
        return spec

    def _is_loop(self, entry: Path) -> bool:
        """Return True for a symlink pointing at one of its own ancestors."""
        if not entry.is_symlink():
            return False
        try:
            target = entry.resolve()
            parent = entry.parent
            real_parent = parent.resolve()
        except (OSError, RuntimeError):
            return True
        return (
            target == parent
            or target in parent.parents
            or target == real_parent
            or target in real_parent.parents
        )

    def _can_descend(self, entry: Path) -> bool:
        """Return True if entry is a directory that is safe to traverse."""
        return entry.is_dir() and not self._is_loop(entry)

    def _get_size(self, path: Path) -> int:
        """
        Return the cached size for a path.

        Compute directories recursively. Files and symlinks return their
        file size. Directories return the cumulative size of their contents,
        excluding symlinked children.
        """
        cached = self._size_cache.get(path)
        if cached is not None:
            return cached
        size = 0
        try:
            if path.is_file() or path.is_symlink():
                size = path.stat().st_size
            elif path.is_dir():
                size = sum(
                    self._get_size(p) for p in path.iterdir() if not p.is_symlink()
                )
        except OSError:
            size = 0
        self._size_cache[path] = size
        return size

    @property
    def _tree(self) -> deque[str]:
        """Build and return the tree lines using the current settings."""
        return self._build_tree()

    def get_tree(self) -> str:
        """Return the generated tree as a single newline-separated string."""
        return str(self)

    def get_dict_tree(self) -> dict[str, Any]:
        """Return the generated tree as a nested dictionary."""
        self._reset_caches()
        root_name = (
            _format_path(self.root_dir, self.backslashed_paths)
            if self.path_tree
            else (self.root_dir.name or str(self.root_dir))
        )
        return {root_name: self._build_dict_tree(self.root_dir, 0)}

    def _build_dict_tree(
        self, directory: Path, depth: int
    ) -> dict[str, Any] | list[Any]:
        """Build the nested dictionary or list representation of a directory tree."""
        if self.depth_level is not None and depth >= self.depth_level:
            return [] if not self.file_size else {}
        entries = self._prepare_entries(directory)
        if not self.file_size:
            result_list: list[Any] = []
            for entry in entries:
                name = (
                    _format_path(entry, self.backslashed_paths)
                    if self.path_tree
                    else entry.name
                )
                if self._can_descend(entry):
                    result_list.append({name: self._build_dict_tree(entry, depth + 1)})
                else:
                    result_list.append({name: []} if entry.is_dir() else name)
            return result_list

        result_dict: dict[str, Any] = {}
        for entry in entries:
            name = (
                _format_path(entry, self.backslashed_paths)
                if self.path_tree
                else entry.name
            )
            if self._can_descend(entry):
                result_dict[name] = self._build_dict_tree(entry, depth + 1)
            else:
                result_dict[name] = (
                    {} if entry.is_dir() else _format_size(self._get_size(entry))
                )
        return result_dict

    def get_path(self, pattern: str) -> Sequence[Path]:
        """Return resolved paths matching the given pattern in the tree."""
        self._reset_caches()
        return self._find_paths(self.root_dir, pattern, 0)

    def _find_paths(self, directory: Path, pattern: str, depth: int) -> Sequence[Path]:
        """Recursively search the tree for entries that match the pattern."""
        if self.depth_level is not None and depth >= self.depth_level:
            return []
        entries = self._prepare_entries(directory)
        found = []
        for entry in entries:
            rel_str = entry.relative_to(self.root_dir).as_posix()
            if (
                entry.name == pattern
                or fnmatch(rel_str, pattern)
                or entry.match(pattern)
            ):
                found.append(entry.resolve())
            if self._can_descend(entry):
                found.extend(self._find_paths(entry, pattern, depth + 1))
        return found

    def keys(self) -> KeysView[str]:
        """Return the keys of the dictionary tree for dict() conversion."""
        return self.get_dict_tree().keys()

    def __getitem__(self, key: str) -> Any:
        """Return a key lookup from the dictionary tree representation."""
        return self.get_dict_tree()[key]

    def __iter__(self) -> Iterator[str]:
        """Iterate over the tree as a mapping of the dict tree."""
        # Iterate over the generated tree lines so `for line in tree:`
        # yields formatted tree lines for CLI printing.
        return iter(self._tree)

    def __str__(self) -> str:
        """Return the full tree as a newline-separated string."""
        return "\n".join(self._tree)

    def _get_path_separator(self) -> str:
        """Return the separator used for displayed directory paths."""
        return "\\" if self.backslashed_paths else "/"

    def _build_tree(self) -> deque[str]:
        """Build the deque of tree lines for the root directory."""
        self._reset_caches()
        self._tree_deque = deque()
        root_name = (
            _format_path(self.root_dir, self.backslashed_paths)
            if self.path_tree
            else (self.root_dir.name or str(self.root_dir))
        )
        path_separator = self._get_path_separator()
        root_display = f"{root_name}{path_separator}"
        if self.dir_size:
            root_display += f" ({_format_size(self._get_size(self.root_dir))})"

        self._tree_deque.append(root_display)
        self._tree_body(self.root_dir, prefix="", depth=0)

        if not self.no_pipes and not self.text_only and len(self._tree_deque) > 1:
            self._tree_deque.insert(1, PIPE)
        return self._tree_deque

    def _tree_body(
        self,
        directory: Path,
        prefix: str,
        depth: int,
    ) -> None:
        """Recursively append formatted tree lines below a directory."""
        if self.depth_level is not None and depth >= self.depth_level:
            return

        entries = self._prepare_entries(directory)
        if not entries:
            return

        last_index = len(entries) - 1

        for index, entry in enumerate(entries):
            is_last = index == last_index

            if self.text_only:
                connector = " " * self.text_only_indent
                full_prefix = prefix + connector
            else:
                connector = ELBOW if is_last else TEE
                full_prefix = f"{prefix}{connector} "

            entry_name = (
                _format_path(entry, self.backslashed_paths)
                if self.path_tree
                else entry.name
            )
            path_separator = self._get_path_separator()
            display_name = (
                f"{entry_name}{path_separator}" if entry.is_dir() else entry_name
            )

            if entry.is_dir() and self.dir_size:
                display_name += f" ({_format_size(self._get_size(entry))})"
            elif entry.is_file() and self.file_size:
                display_name += f" ({_format_size(self._get_size(entry))})"

            self._tree_deque.append(f"{full_prefix}{display_name}")

            if self._can_descend(entry):
                if self.text_only:
                    new_prefix = prefix + " " * self.text_only_indent
                else:
                    new_prefix = prefix + (SPACE_PREFIX if is_last else PIPE_PREFIX)
                self._tree_body(entry, new_prefix, depth + 1)

                if not self.no_pipes and not self.text_only and not is_last:
                    self._tree_deque.append(prefix + PIPE)

    def _prepare_entries(self, directory: Path) -> Sequence[Path]:
        """Prepare, sort, and filter directory entries before rendering."""
        try:
            entries = sorted(
                directory.iterdir(),
                key=lambda e: (e.name.lower(), e.name),
                reverse=self.reverse,
            )
        except OSError:
            return []

        entries = [e for e in entries if not self._is_ignored(e)]

        if self.dir_only:
            entries = [e for e in entries if e.is_dir()]
        elif self.files_only:
            entries = [e for e in entries if e.is_file()]

        if self.sort_size == "big":
            entries.sort(key=lambda e: self._get_size(e), reverse=True)
        elif self.sort_size == "small":
            entries.sort(key=lambda e: self._get_size(e), reverse=False)
        else:
            if self.dirs_first:
                entries.sort(key=lambda e: e.is_file())
            elif self.files_first:
                entries.sort(key=lambda e: e.is_dir())

        return entries

    def _applicable_gitignores(self, entry: Path) -> list[tuple[Path, PathSpec]]:
        """Return the (directory, spec) pairs whose rules apply to entry."""
        specs = list(self._gitignore_list)
        if not self._nested_gitignore:
            return specs

        chain: list[Path] = []
        current = entry.parent
        while current != self.root_dir and self.root_dir in current.parents:
            chain.append(current)
            current = current.parent
        for directory in reversed(chain):
            if directory not in self._nested_cache:
                self._nested_cache[directory] = self._read_gitignore(
                    directory / ".gitignore"
                )
            spec = self._nested_cache[directory]
            if spec is not None:
                specs.append((directory, spec))
        return specs

    @staticmethod
    def _matches(spec: PathSpec | None, path_str: str, is_dir: bool) -> bool:
        """Return True if spec matches the path (also as a directory)."""
        if spec is None:
            return False
        return spec.match_file(path_str) or (is_dir and spec.match_file(path_str + "/"))

    def _is_excluded(self, entry: Path, is_dir: bool) -> bool:
        """Return True when ignore patterns or .gitignore rules exclude entry."""
        rel_str = entry.relative_to(self.root_dir).as_posix()
        if self._matches(self._get_spec("ignore", self.ignore), rel_str, is_dir):
            return True

        for gitignore_dir, spec in self._applicable_gitignores(entry):
            try:
                rel_git_str = entry.relative_to(gitignore_dir).as_posix()
            except ValueError:
                continue
            if self._matches(spec, rel_git_str, is_dir):
                return True
        return False

    def _is_ignored(self, entry: Path) -> bool:
        """Return True when an entry is excluded by ignore or filter rules."""
        is_dir = entry.is_dir()
        if self._is_excluded(entry, is_dir):
            return True

        filter_spec = self._get_spec("filter", self.filter)
        if filter_spec is not None:
            rel_str = entry.relative_to(self.root_dir).as_posix()
            if self._matches(filter_spec, rel_str, is_dir):
                return False
            if not is_dir:
                return True
            return not self._has_filtered_descendant(entry)

        return False

    def _has_filtered_descendant(self, directory: Path) -> bool:
        """Return True if the directory contains any entry matching the filter."""
        cached = self._descendant_cache.get(directory)
        if cached is not None:
            return cached

        filter_spec = self._get_spec("filter", self.filter)
        result = False
        if filter_spec is not None and not self._is_loop(directory):
            # Mark as visited to stop any re-entrant traversal.
            self._descendant_cache[directory] = False
            try:
                for entry in directory.iterdir():
                    is_dir = entry.is_dir()
                    if self._is_excluded(entry, is_dir):
                        continue
                    rel = entry.relative_to(self.root_dir).as_posix()
                    if self._matches(filter_spec, rel, is_dir) or (
                        is_dir and self._has_filtered_descendant(entry)
                    ):
                        result = True
                        break
            except OSError:
                result = False

        self._descendant_cache[directory] = result
        return result
