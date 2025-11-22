import os
from pathlib import Path
import pytest


@pytest.fixture
def service(mocker):
    from src.services.OSconsole import OSConsoleService

    # Патчим В ТОЙ ТОЧКЕ, где они используются
    mocker.patch("src.services.OSconsole.parse_not_exists")
    mocker.patch("src.services.OSconsole.parse_r_ok")
    mocker.patch("src.services.OSconsole.parse_not_is_dir")
    mocker.patch("src.services.OSconsole.parse_x_ok")

    history_mock = mocker.patch("src.services.OSconsole.history_manager")
    history_mock.add_command = mocker.Mock()

    logger = mocker.Mock()
    return OSConsoleService(logger)


def test_ls_simple(mocker, tmp_path):
    mock_history = mocker.patch(
        "src.services.OSconsole.history_manager"
    )

    from src.services.OSconsole import OSConsoleService
    svc = OSConsoleService(mocker.Mock())

    (tmp_path / "a.txt").write_text("hello")
    (tmp_path / "b.bin").write_bytes(b"123")

    result = svc.ls(tmp_path, long_format=False)

    assert sorted(result) == ["a.txt\n", "b.bin\n"]

    mock_history.add_command.assert_called_once_with(
        "ls", [str(tmp_path)]
    )


def test_ls_long_format(service, mocker, tmp_path):
    history = mocker.patch("src.services.OSconsole.history_manager")

    f = tmp_path / "file.txt"
    f.write_text("12345")

    result = service.ls(tmp_path, long_format=True)

    assert len(result) == 1

    history.add_command.assert_called_with(
        "ls", [str(tmp_path), "-l"]
    )



def test_ls_not_directory(service, mocker, tmp_path):
    file = tmp_path / "notdir"
    file.write_text("123")

    # parse_not_is_dir должен бросить OSError
    mocker.patch("src.services.parse_func.parse_not_is_dir", side_effect=OSError("Not a directory"))

    with pytest.raises(OSError):
        service.ls(file)

def test_ls_not_exists(service, mocker, tmp_path):
    mocker.patch("src.services.OSconsole.parse_not_exists", side_effect=OSError("No such file"))

    with pytest.raises(OSError):
        service.ls(tmp_path / "missing_dir")

def test_ls_no_read_permission(service, mocker, tmp_path):
    d = tmp_path / "secret"
    d.mkdir()

    mocker.patch("src.services.OSconsole.parse_r_ok", side_effect=OSError("Permission denied"))

    with pytest.raises(OSError):
        service.ls(d)

