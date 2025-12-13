import copy
import logging.config
import re

import pytest
from typer.testing import CliRunner

from src.common import config as logging_config_module
from src.main import app


runner = CliRunner()


@pytest.fixture
def log_file(tmp_path):
    cfg = copy.deepcopy(logging_config_module.LOGGING_CONFIG)

    log_path = tmp_path / "shell.log"
    cfg["handlers"]["file"]["filename"] = str(log_path)

    logging.config.dictConfig(cfg)
    return log_path


def test_logging_contains_ls_and_error(log_file):
    result_ls = runner.invoke(app, ["ls", "."])
    assert result_ls.exit_code == 0

    result_cat = runner.invoke(app, ["cat", "no_such_file.txt"])
    assert result_cat.exit_code != 0 or "no_such_file" in (result_cat.output or "").lower()

    assert log_file.exists(), "Лог-файл не был создан"
    content = log_file.read_text(encoding="utf-8")

    has_info_ls = (
        re.search(r"\]\s+INFO:\s+.*\bls\b", content, flags=re.IGNORECASE) is not None
        or ("[") in content and ("] INFO:" in content)
        and ("вывод содержимого директори" in content.lower() or "directory" in content.lower())
    )
    assert has_info_ls, "В логах не найдена INFO-строка для ls (команда или сообщение про директорию)"

    assert re.search(r"\]\s+ERROR:\s+", content), "В логах не найдена строка уровня ERROR"
