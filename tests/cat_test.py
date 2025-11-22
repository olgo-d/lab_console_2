import pytest
from pathlib import Path
from src.services.OSconsole import OSConsoleService, FileReadMode


@pytest.fixture
def service(mocker):
    """Возвращает OSConsoleService с замоканным logger."""
    return OSConsoleService(mocker.Mock())


def test_cat_string_mode(service, mocker, tmp_path):
    mock_history = mocker.patch("src.services.OSconsole.history_manager")

    file = tmp_path / "file.txt"
    file.write_text("hello world")

    result = service.cat(file, mode=FileReadMode.string)

    assert result == "hello world"

    mock_history.add_command.assert_called_once_with(
        "cat",
        [str(file), FileReadMode.string]
    )


def test_cat_bytes_mode(service, mocker, tmp_path):
    mock_history = mocker.patch("src.services.OSconsole.history_manager")

    file = tmp_path / "file.bin"
    file.write_bytes(b"\x01\x02\x03")

    result = service.cat(file, mode=FileReadMode.bytes)

    assert result == b"\x01\x02\x03"

    mock_history.add_command.assert_called_once_with(
        "cat",
        [str(file), FileReadMode.bytes]
    )


def test_cat_file_not_exists(service, mocker, tmp_path):
    mock_history = mocker.patch("src.services.OSconsole.history_manager")

    missing = tmp_path / "nope.txt"

    with pytest.raises(OSError):
        service.cat(missing, mode=FileReadMode.string)

    # история не должна вызываться
    mock_history.add_command.assert_not_called()


def test_cat_permission_denied(service, mocker, tmp_path):
    mock_history = mocker.patch("src.services.OSconsole.history_manager")

    # мок parse_r_ok чтобы бросал ошибку
    mocker.patch(
        "src.services.OSconsole.parse_r_ok",
        side_effect=OSError("Permission denied")
    )

    file = tmp_path / "file.txt"
    file.write_text("secret")

    with pytest.raises(OSError):
        service.cat(file, FileReadMode.string)

    mock_history.add_command.assert_not_called()
