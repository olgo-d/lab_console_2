import json
import logging
from logging import Logger
from pathlib import Path
from typing import Any, Dict, List, Optional


class HistoryManager:
    def __init__(
        self,
        logger: Logger,
        history_file: str = ".history",
        max_entries: int = 1000,
    ):
        self._logger = logger
        self.history_file = Path(history_file)
        self.max_entries = max_entries
        self.history: List[Dict[str, Any]] = self._load_history()

    def _load_history(self) -> List[Dict[str, Any]]:
        if not self.history_file.exists():
            self._logger.info("Файл с историей не найден: %s", self.history_file)
            return []
        try:
            with self.history_file.open("r", encoding="utf-8") as f:
                data = json.load(f)
            if not isinstance(data, list):
                self._logger.warning("Некорректный формат файла истории (ожидался список): %s", self.history_file)
                return []
            return data[-self.max_entries:]
        except json.JSONDecodeError as e:
            self._logger.error("Не удалось разобрать JSON в файле истории (%s): %s", self.history_file, e)
            return []
        except OSError as e:
            self._logger.error("Не удалось прочитать файл истории (%s): %s", self.history_file, e)
            return []

    def _save_history(self) -> None:
        try:
            if len(self.history) > self.max_entries:
                self._logger.info(
                    "История слишком большая (%d записей), перед сохранением оставляем последние %d",
                    len(self.history),
                    self.max_entries,
                )
                self.history = self.history[-self.max_entries:]
            with self.history_file.open("w", encoding="utf-8") as f:
                json.dump(self.history, f, ensure_ascii=False, indent=2)
            self._logger.info("История сохранена: %s (%d записей)", self.history_file, len(self.history))
        except OSError as e:
            self._logger.error("Не удалось записать файл истории (%s): %s", self.history_file, e)

    def _next_id(self) -> int:
        if self.history and isinstance(self.history[-1].get("id"), int):
            return int(self.history[-1]["id"]) + 1
        return len(self.history) + 1

    def add_command(self, command: str, args: Optional[List[Any]] = None) -> None:
        args = args or []
        args_str = [str(a) for a in args]
        cmd = f"{command} {' '.join(args_str) if args_str else ''}".strip()

        self.history.append({"id": self._next_id(), "command": cmd})
        self._logger.info("Добавлена команда в историю: %s", cmd)
        self._save_history()

    def get_history(self, limit: Optional[int] = None) -> List[Dict[str, Any]]:
        if limit and limit > 0:
            return self.history[-limit:]
        return self.history

    def get_last_commands(self, count: int) -> List[Dict[str, Any]]:
        return self.history[-count:] if count > 0 else []

    def clear_history(self) -> None:
        self.history = []
        self._logger.info("История стерта")
        self._save_history()


history_manager = HistoryManager(logger=logging.getLogger("history"))
