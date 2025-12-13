import logging
from pathlib import Path
import pytest
from src.enums.file_mode import FileReadMode
from src.services.OSconsole import OSConsoleService


@pytest.fixture
def console():
    return OSConsoleService(logging.getLogger("osconsole-test"))


def test_cat_text_default_mode(fs, console):
    fs.create_file("file.txt", contents="content")
    result = console.cat("file.txt")
    assert result == "content"


def test_cat_bytes_mode(fs, console):
    fs.create_file("file.bin", contents="abc")
    result = console.cat("file.bin", mode=FileReadMode.bytes)
    assert isinstance(result, bytes)
    assert result == b"abc"


def test_cat_non_exists(fs, console):
    with pytest.raises(FileNotFoundError):
        console.cat("nonexistent.txt")


def test_cat_dir_instead_of_file(fs, console):
    fs.create_dir("folder")
    with pytest.raises(NotADirectoryError):
        console.cat("folder")
