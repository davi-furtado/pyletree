"""Top-level PyleTree package interface."""

from importlib.metadata import PackageNotFoundError, version

from .pyletree import FileTree

__all__ = ["__version__", "FileTree"]

try:
    __version__ = version("pyletree")
except PackageNotFoundError:
    __version__ = "0.0.0"
