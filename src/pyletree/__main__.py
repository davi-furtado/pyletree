"""Entry point for PyleTree CLI."""

import argparse
import sys
from json import dumps
from pathlib import Path

from .cli import parse_cmd_line_arguments
from .pyletree import FileTree


def _ensure_utf8_output() -> None:
    """
    Make stdout able to print box-drawing characters when redirected.

    On Windows, piped output defaults to a legacy code page (e.g. cp1252)
    that cannot encode the tree characters.
    """
    for stream in (sys.stdout, sys.stderr):
        try:
            if (stream.encoding or "").lower().replace("-", "") != "utf8":
                stream.reconfigure(encoding="utf-8")  # type: ignore[union-attr]
        except (AttributeError, ValueError, OSError):
            pass


def main() -> None:
    """
    Execute the pyletree CLI entry point.

    Parses command-line arguments, configures FileTree, and prints the
    selected output format.
    """
    _ensure_utf8_output()
    args: argparse.Namespace = parse_cmd_line_arguments()
    root_dir: Path = Path(args.root_dir).resolve()

    if not root_dir.exists():
        print(f"Error: directory not found: {root_dir}", file=sys.stderr)
        sys.exit(1)

    if not root_dir.is_dir():
        print(f"Error: path is not a directory: {root_dir}", file=sys.stderr)
        sys.exit(1)

    try:
        sort_size: str | None = (
            "big" if args.big_first else ("small" if args.small_first else None)
        )
        text_only: bool = args.text_only is not None
        text_only_indent: int = args.text_only if args.text_only is not None else 2

        git_mode: bool | list[str] = args.git
        use_gitignore: bool | list[str] = args.gitignore
        ignore_patterns: list[str] | None = args.ignore

        if git_mode is not False:
            use_gitignore = git_mode if git_mode else True
            if ignore_patterns is None:
                ignore_patterns = [".git"]
            elif ".git" not in ignore_patterns:
                ignore_patterns.append(".git")
        elif use_gitignore is not False:
            use_gitignore = use_gitignore if use_gitignore else True

        tree: FileTree = FileTree(
            root_dir=root_dir,
            dir_only=args.dir_only,
            files_only=args.files_only,
            dirs_first=args.dirs_first,
            files_first=args.files_first,
            no_pipes=args.no_pipes,
            ignore=ignore_patterns,
            use_gitignore=use_gitignore,
            depth_level=args.depth_level,
            path_tree=args.path_tree,
            backslashed_paths=args.backslash,
            text_only=text_only,
            text_only_indent=text_only_indent,
            file_size=args.file_size,
            dir_size=args.dir_size,
            sort_size=sort_size,
            filter=args.filter,
            reverse=args.reverse,
        )

        if args.dict_tree is not None:
            indent: int | None = args.dict_tree if args.dict_tree > 0 else None
            print(dumps(tree.get_dict_tree(), indent=indent))
        else:
            for line in tree:
                print(line)

    except KeyboardInterrupt:
        print("\nOperation cancelled.", file=sys.stderr)
        sys.exit(130)

    except Exception as e:
        print(f"Error: {e}", file=sys.stderr)
        sys.exit(1)


if __name__ == "__main__":
    main()
