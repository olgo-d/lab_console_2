import os
from pathlib import Path
import pytest
from src.services.OSconsole import OSConsoleService


@pytest.fixture
def service(mocker):
    """Service with mocked logger"""
    logger = mocker.Mock()
    return OSConsoleService(logger)


def test_cd_success(service, mocker, tmp_path):
    """Успешное выполнение cd"""

    mock_history = mocker.patch("src.services.OSconsole.history_manager")
    mocker.patch("src.services.OSconsole.parse_not_exists")
    mocker.patch("src.services.OSconsole.parse_not_is_dir")
    mocker.patch("src.services.OSconsole.parse_x_ok")

    mock_chdir = mocker.patch("src.services.OSconsole.os.chdir")

    new_dir = tmp_path
    result = service.cd(new_dir)

    assert result == new_dir
    mock_chdir.assert_called_once_with(new_dir)
    mock_history.add_command.assert_called_once_with("cd", [str(new_dir)])


def test_cd_home_directory(service, mocker):
    """cd '~' должен перейти в Path.home()"""

    mock_history = mocker.patch("src.services.OSconsole.history_manager")
    mocker.patch("src.services.OSconsole.parse_not_exists")
    mocker.patch("src.services.OSconsole.parse_not_is_dir")
    mocker.patch("src.services.OSconsole.parse_x_ok")

    mock_chdir = mocker.patch("src.services.OSconsole.os.chdir")

    result = service.cd("~")

    home = Path.home()
    mock_chdir.assert_called_once_with(home)
    mock_history.add_command.assert_called_once_with("cd", ["~"])

    assert result == home


def test_cd_not_exists(service, mocker, tmp_path):
    """cd должен бросать ошибку, если директории не существует"""

    mock_history = mocker.patch("src.services.OSconsole.history_manager")

    mocker.patch(
        "src.services.OSconsole.parse_not_exists",
        side_effect=OSError("No such file or directory"),
    )

    with pytest.raises(OSError):
        service.cd(tmp_path / "missing")

    mock_history.add_command.assert_not_called()


def test_cd_not_directory(service, mocker, tmp_path):
    """cd на файл — ошибка"""

    mock_history = mocker.patch("src.services.OSconsole.history_manager")

    mocker.patch("src.services.OSconsole.parse_not_exists")
    mocker.patch(
        "src.services.OSconsole.parse_not_is_dir",
        side_effect=OSError("Not a directory"),
    )

    f = tmp_path / "file.txt"
    f.write_text("test")

    with pytest.raises(OSError):
        service.cd(f)

    mock_history.add_command.assert_not_called()


def test_cd_permission_denied(service, mocker, tmp_path):
    """Ошибка execute-прав — история не должна записываться"""

    mock_history = mocker.patch("src.services.OSconsole.history_manager")

    mocker.patch("src.services.OSconsole.parse_not_exists")
    mocker.patch("src.services.OSconsole.parse_not_is_dir")
    mocker.patch(
        "src.services.OSconsole.parse_x_ok",
        side_effect=OSError("Permission denied"),
    )

    with pytest.raises(OSError):
        service.cd(tmp_path)

    mock_history.add_command.assert_not_called()
