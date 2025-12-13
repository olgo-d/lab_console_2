import logging
from pathlib import Path
import pytest
from src.services.OSconsole import OSConsoleService


@pytest.fixture
def console():
    return OSConsoleService(logging.getLogger("osconsole-test"))


def test_cd_changes_cwd(fs, console):
    fs.create_dir("/project")
    console.cd("/project")

    cwd = Path.cwd()
    assert cwd.name == "project"
    assert cwd.is_dir()


def test_cd_relative(fs, console):
    fs.create_dir("/base")
    fs.create_dir("/base/sub")
    console.cd("/base")
    before = Path.cwd()
    console.cd(".")
    assert Path.cwd() == before


def test_cd_subdir(fs, console):
    fs.create_dir("/root/subdir")
    console.cd("/root/subdir")

    cwd = Path.cwd()
    assert cwd.name == "subdir"
    assert cwd.parent.name == "root"


def test_cd_non_exists_exception(fs, console):
    with pytest.raises(FileNotFoundError):
        console.cd("/nonexistent")


def test_cd_on_file_exception(fs, console):
    fs.create_dir("/base")
    fs.create_file("/base/file.txt")
    with pytest.raises(NotADirectoryError):
        console.cd("/base/file.txt")
