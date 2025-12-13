import importlib
import logging
import sys

import pytest


def load_history_module_in_tmp(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)

    module_name = "src.history.history_config"
    sys.modules.pop(module_name, None)

    return importlib.import_module(module_name)


@pytest.fixture
def test_logger():
    logger = logging.getLogger("test.history")
    if not logger.handlers:
        logger.addHandler(logging.NullHandler())
    logger.propagate = False
    return logger


def test_add_and_get_history(tmp_path, monkeypatch, test_logger):
    mod = load_history_module_in_tmp(tmp_path, monkeypatch)
    HistoryManager = mod.HistoryManager

    hist_file = tmp_path / ".history"
    hm = HistoryManager(logger=test_logger, history_file=str(hist_file), max_entries=1000)

    hm.add_command("ls", ["."])
    hm.add_command("cp", ["a.txt", "b.txt", True])

    h = hm.get_history()
    assert len(h) == 2

    assert h[0]["id"] == 1
    assert h[0]["command"] == "ls ."

    assert h[1]["id"] == 2
    assert h[1]["command"] == "cp a.txt b.txt True"

    assert hist_file.exists()
    assert hist_file.read_text(encoding="utf-8").strip().startswith("[")


def test_get_history_limit(tmp_path, monkeypatch, test_logger):
    mod = load_history_module_in_tmp(tmp_path, monkeypatch)
    HistoryManager = mod.HistoryManager

    hm = HistoryManager(logger=test_logger, history_file=str(tmp_path / ".history"), max_entries=1000)

    for i in range(5):
        hm.add_command("cmd", [i])

    last2 = hm.get_history(limit=2)
    assert [e["id"] for e in last2] == [4, 5]
    assert [e["command"] for e in last2] == ["cmd 3", "cmd 4"]


def test_max_entries_truncation(tmp_path, monkeypatch, test_logger):
    mod = load_history_module_in_tmp(tmp_path, monkeypatch)
    HistoryManager = mod.HistoryManager

    hm = HistoryManager(logger=test_logger, history_file=str(tmp_path / ".history"), max_entries=3)

    hm.add_command("a")
    hm.add_command("b")
    hm.add_command("c")
    hm.add_command("d")
    hm.add_command("e")

    h = hm.get_history()
    assert len(h) == 3
    assert [e["command"] for e in h] == ["c", "d", "e"]
    assert [e["id"] for e in h] == [3, 4, 5]


def test_clear_history(tmp_path, monkeypatch, test_logger):
    mod = load_history_module_in_tmp(tmp_path, monkeypatch)
    HistoryManager = mod.HistoryManager

    hist_file = tmp_path / ".history"
    hm = HistoryManager(logger=test_logger, history_file=str(hist_file), max_entries=1000)

    hm.add_command("ls", ["."])
    hm.add_command("pwd")

    assert len(hm.get_history()) == 2

    hm.clear_history()
    assert hm.get_history() == []

    assert hist_file.exists()
    assert hist_file.read_text(encoding="utf-8").strip() == "[]"


def test_load_history_invalid_json(tmp_path, monkeypatch, test_logger):
    mod = load_history_module_in_tmp(tmp_path, monkeypatch)
    HistoryManager = mod.HistoryManager

    hist_file = tmp_path / ".history"
    hist_file.write_text("{not-json", encoding="utf-8")

    hm = HistoryManager(logger=test_logger, history_file=str(hist_file), max_entries=1000)
    assert hm.get_history() == []


def test_load_history_not_a_list(tmp_path, monkeypatch, test_logger):
    mod = load_history_module_in_tmp(tmp_path, monkeypatch)
    HistoryManager = mod.HistoryManager

    hist_file = tmp_path / ".history"
    hist_file.write_text('{"id": 1, "command": "ls"}', encoding="utf-8")

    hm = HistoryManager(logger=test_logger, history_file=str(hist_file), max_entries=1000)
    assert hm.get_history() == []
