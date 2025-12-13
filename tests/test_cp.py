import logging
from pathlib import Path
import pytest

from src.services.OSconsole import OSConsoleService


@pytest.fixture
def console():
    return OSConsoleService(logging.getLogger("osconsole-test"))


def test_cp_recursive_into_exist_dir(fs, console):
    fs.create_dir("/src")
    fs.create_file("/src/a.txt", contents="1")
    fs.create_dir("/dst")
    console.cp("/src", "/dst", recursion_flag=True)
    assert Path("/dst/a.txt").is_file()


def test_cp_non_recursive_existing_dest_exception(fs, console):
    fs.create_dir("/src")
    fs.create_file("/src/a.txt")
    fs.create_dir("/dst")
    with pytest.raises(OSError):
        console.cp("/src", "/dst", recursion_flag=False)


def test_cp_src_non_exists(fs, console):
    fs.create_dir("/dst")
    with pytest.raises(FileNotFoundError):
        console.cp("/nonexistent", "/dst")


def test_cp_dst_nonexistent(fs, console):
    fs.create_dir("/src")
    with pytest.raises(FileNotFoundError):
        console.cp("/src", "/nonexistent")

def test_cp_file_into_dir(fs, console):
    fs.create_dir("/dst")
    fs.create_file("/src.txt", contents="hi")
    console.cp("/src.txt", "/dst")
    assert Path("/dst/src.txt").is_file()

def test_cp_recursive_creates_new_dir(fs, console):
    fs.create_dir("/src")
    fs.create_file("/src/a.txt")
    console.cp("/src", "/newdir", recursion_flag=True)
    assert Path("/newdir/a.txt").is_file()
