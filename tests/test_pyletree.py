import os

import pytest

from pyletree import FileTree


@pytest.fixture
def project(tmp_path):
    (tmp_path / "src" / "pkg").mkdir(parents=True)
    (tmp_path / "src" / "pkg" / "a.py").write_text("print('a')")
    (tmp_path / "src" / "pkg" / "b.txt").write_text("hello")
    (tmp_path / "docs").mkdir()
    (tmp_path / "docs" / "index.md").write_text("# hi")
    (tmp_path / "README.md").write_text("readme")
    (tmp_path / "Zeta.txt").write_text("z")
    (tmp_path / "alpha.txt").write_text("a")
    return tmp_path


def lines(tree):
    return list(tree)


def test_default_tree_structure(project):
    out = lines(FileTree(project))
    assert out[0] == f"{project.name}/"
    assert out[1] == "│"
    assert "├── docs/" in out
    assert any(line.endswith("a.py") for line in out)


def test_no_pipes_and_text_only_have_no_root_pipe(project):
    assert "│" not in lines(FileTree(project, no_pipes=True))[1:2]
    assert lines(FileTree(project, text_only=True))[1].startswith("  ")


def test_empty_directory_has_no_pipe(tmp_path):
    assert lines(FileTree(tmp_path)) == [f"{tmp_path.name}/"]


def test_sort_is_case_insensitive(tmp_path):
    for name in ("b", "C", "a"):
        (tmp_path / name).write_text("")
    names = [line.split()[-1] for line in lines(FileTree(tmp_path, no_pipes=True))[1:]]
    assert names == ["a", "b", "C"]


def test_attribute_changes_apply_on_next_render(project):
    tree = FileTree(project)
    assert "docs/" in str(tree)
    tree.ignore = ["docs"]
    assert "docs/" not in str(tree)
    tree.depth_level = 1
    assert "a.py" not in str(tree)


def test_ignore_keeps_order_for_negation(project):
    tree = FileTree(project, ignore=["*.txt", "!alpha.txt"])
    text = str(tree)
    assert "alpha.txt" in text
    assert "Zeta.txt" not in text


def test_filter_keeps_parents(project):
    text = str(FileTree(project, filter=["*.py"]))
    assert "a.py" in text and "pkg/" in text
    assert "docs" not in text and "b.txt" not in text


def test_filter_does_not_show_dirs_with_only_ignored_matches(project):
    text = str(FileTree(project, filter=["*.md"], ignore=["docs"]))
    assert "docs" not in text
    assert "README.md" in text


def test_gitignore_root_and_nested(project):
    (project / ".gitignore").write_text("*.txt\n", encoding="utf-8")
    (project / "docs" / ".gitignore").write_text("index.md\n", encoding="utf-8")
    text = str(FileTree(project, use_gitignore=True))
    assert "alpha.txt" not in text and "b.txt" not in text
    assert "index.md" not in text
    assert "README.md" in text


def test_gitignore_utf8(project):
    (project / ".gitignore").write_text("# café\n*.txt\n", encoding="utf-8")
    assert "alpha.txt" not in str(FileTree(project, use_gitignore=True))


def test_sizes_and_sort(project):
    (project / "big.bin").write_bytes(b"x" * 5000)
    tree = FileTree(project, file_size=True, sort_size="big", no_pipes=True)
    out = lines(tree)
    assert out[1].startswith("├── ") or out[1].startswith("└── ")
    assert "big.bin (4.9 KB)" in out[1] or "src/" in out[1]


def test_size_cache_refreshes_between_runs(project):
    tree = FileTree(project, dir_size=True)
    first = lines(tree)[0]
    (project / "new.bin").write_bytes(b"x" * 4096)
    assert lines(tree)[0] != first


def test_dict_tree(project):
    data = FileTree(project, depth_level=1).get_dict_tree()
    assert list(data) == [project.name]
    assert "README.md" in data[project.name]
    assert {"docs": []} in data[project.name]


def test_get_path(project):
    found = FileTree(project).get_path("*.py")
    assert [p.name for p in found] == ["a.py"]


@pytest.mark.parametrize(
    "kwargs",
    [
        {"dir_only": True, "files_only": True},
        {"dirs_first": True, "files_first": True},
        {"depth_level": -1},
        {"text_only_indent": -1},
        {"sort_size": "huge"},
    ],
)
def test_invalid_options_raise(project, kwargs):
    with pytest.raises(ValueError):
        FileTree(project, **kwargs)


def test_symlink_loop_does_not_recurse(project):
    try:
        os.symlink(project, project / "docs" / "loop", target_is_directory=True)
    except (OSError, NotImplementedError):
        pytest.skip("symlinks not available")
    tree = FileTree(project, filter=["*.nomatch"])
    assert str(tree)  # filter traversal terminates
    out = lines(FileTree(project))
    assert sum(line.endswith("loop/") for line in out) == 1
    assert FileTree(project).get_dict_tree()
    assert FileTree(project, dir_size=True).get_path("*")


def test_symlink_outside_root_with_filter(project, tmp_path_factory):
    outside = tmp_path_factory.mktemp("outside")
    (outside / "x.py").write_text("")
    try:
        os.symlink(outside, project / "link", target_is_directory=True)
    except (OSError, NotImplementedError):
        pytest.skip("symlinks not available")
    assert "x.py" in str(FileTree(project, filter=["*.py"]))


def test_cli_prints_tree_with_legacy_stdout_encoding(project):
    import subprocess
    import sys

    env = {**os.environ, "PYTHONIOENCODING": "cp1252"}
    result = subprocess.run(
        [sys.executable, "-m", "pyletree", str(project), "-dl", "1"],
        capture_output=True,
        env=env,
    )
    assert result.returncode == 0, result.stderr
    assert "│".encode() in result.stdout
