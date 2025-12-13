import os
import pathlib
from unittest.mock import Mock

import pytest

from src.services import parse_func as m


@pytest.fixture
def logger():
    return Mock()


def test_parse_not_exists_ok(monkeypatch, logger):
    monkeypatch.setattr(
        pathlib.Path,
        "exists",
        lambda self, follow_symlinks=True: True,
    )
    path = pathlib.Path("/fake/path")

    m.parse_not_exists(path, logger)
    logger.error.assert_not_called()


def test_parse_not_exists_raises_and_logs(monkeypatch, logger):
    monkeypatch.setattr(
        pathlib.Path,
        "exists",
        lambda self, follow_symlinks=True: False,
    )
    path = pathlib.Path("/fake/path")

    with pytest.raises(FileNotFoundError) as excinfo:
        m.parse_not_exists(path, logger)

    assert excinfo.value.args[0] == path
    logger.error.assert_called_once_with(f"Не найден: {path}")


def test_parse_not_is_dir_ok(monkeypatch, logger):
    monkeypatch.setattr(
        pathlib.Path,
        "is_dir",
        lambda self, follow_symlinks=True: True,
    )
    path = pathlib.Path("/fake/dir")

    m.parse_not_is_dir(path, logger)
    logger.error.assert_not_called()


def test_parse_not_is_dir_raises_and_logs(monkeypatch, logger):
    monkeypatch.setattr(
        pathlib.Path,
        "is_dir",
        lambda self, follow_symlinks=True: False,
    )
    path = pathlib.Path("/fake/file")

    with pytest.raises(NotADirectoryError) as excinfo:
        m.parse_not_is_dir(path, logger)

    assert excinfo.value.args[0] == path
    logger.error.assert_called_once_with(f"Не директория: {path}")


def test_parse_is_dir_ok_when_not_dir(monkeypatch, logger):
    monkeypatch.setattr(
        pathlib.Path,
        "is_dir",
        lambda self, follow_symlinks=True: False,
    )
    path = pathlib.Path("/fake/file")

    m.parse_is_dir(path, logger)
    logger.error.assert_not_called()


def test_parse_is_dir_raises_and_logs_when_dir(monkeypatch, logger):
    monkeypatch.setattr(
        pathlib.Path,
        "is_dir",
        lambda self, follow_symlinks=True: True,
    )
    path = pathlib.Path("/fake/dir")

    with pytest.raises(NotADirectoryError) as excinfo:
        m.parse_is_dir(path, logger)

    assert excinfo.value.args[0] == path
    logger.error.assert_called_once_with(f"Не файл: {path}")


def test_parse_w_ok_ok(monkeypatch, logger):
    def fake_access(path, mode):
        assert mode == os.W_OK
        return True

    monkeypatch.setattr(os, "access", fake_access)
    path = pathlib.Path("/fake/file")

    m.parse_w_ok(path, logger)
    logger.error.assert_not_called()


def test_parse_w_ok_raises_and_logs(monkeypatch, logger):
    def fake_access(path, mode):
        assert mode == os.W_OK
        return False

    monkeypatch.setattr(os, "access", fake_access)
    path = pathlib.Path("/fake/file")

    with pytest.raises(PermissionError) as excinfo:
        m.parse_w_ok(path, logger)

    assert excinfo.value.args[0] == path
    logger.error.assert_called_once_with(f"Отказано в доступе для записи: {path}")


def test_parse_r_ok_ok(monkeypatch, logger):
    def fake_access(path, mode):
        assert mode == os.R_OK
        return True

    monkeypatch.setattr(os, "access", fake_access)
    path = pathlib.Path("/fake/file")

    m.parse_r_ok(path, logger)
    logger.error.assert_not_called()


def test_parse_r_ok_raises_and_logs(monkeypatch, logger):
    def fake_access(path, mode):
        assert mode == os.R_OK
        return False

    monkeypatch.setattr(os, "access", fake_access)
    path = pathlib.Path("/fake/file")

    with pytest.raises(PermissionError) as excinfo:
        m.parse_r_ok(path, logger)

    assert excinfo.value.args[0] == path
    logger.error.assert_called_once_with(f"Отказано в доступе для чтения: {path}")


def test_parse_x_ok_ok(monkeypatch, logger):
    def fake_access(path, mode):
        assert mode == os.X_OK
        return True

    monkeypatch.setattr(os, "access", fake_access)
    path = pathlib.Path("/fake/file")

    m.parse_x_ok(path, logger)
    logger.error.assert_not_called()


def test_parse_x_ok_raises_and_logs(monkeypatch, logger):
    def fake_access(path, mode):
        assert mode == os.X_OK
        return False

    monkeypatch.setattr(os, "access", fake_access)
    path = pathlib.Path("/fake/file")

    with pytest.raises(PermissionError) as excinfo:
        m.parse_x_ok(path, logger)

    assert excinfo.value.args[0] == path
    logger.error.assert_called_once_with(f"Отказано в доступе для выполнения: {path}")
