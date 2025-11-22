import json
from pathlib import Path
from datetime import datetime
from typing import List, Dict, Any


class HistoryManager:
    def __init__(self, history_file: str = "command.history", max_entries: int = 1000):
        self.history_file = Path(history_file)
        self.max_entries = max_entries
        self.history: List[Dict[str, Any]] = self._load_history()

    def _load_history(self) -> List[Dict[str, Any]]:
        """Загружает историю из файла"""
        try:
            if self.history_file.exists():
                with open(self.history_file, 'r', encoding='utf-8') as f:
                    history = json.load(f)
                    # Обрезаем историю если она слишком большая
                    return history[-self.max_entries:]
        except (json.JSONDecodeError, OSError) as e:
            print(f"Ошибка загрузки истории: {e}")
        return []

    def _save_history(self):
        """Сохраняет историю в файл"""
        try:
            # Ограничиваем размер истории
            if len(self.history) > self.max_entries:
                self.history = self.history[-self.max_entries:]

            with open(self.history_file, 'w', encoding='utf-8') as f:
                json.dump(self.history, f, ensure_ascii=False, indent=2)
        except OSError as e:
            print(f"Ошибка сохранения истории: {e}")

    def add_command(self, command: str, args: List[str] = None):
        """Добавляет команду в историю"""

        entry = {
            'id': len(self.history) + 1,
            # 'args': args or [],
            'command': f"{command} {' '.join(args) if args else ''}".strip()
        }

        self.history.append(entry)
        self._save_history()

    def get_history(self, limit: int = None) -> List[Dict[str, Any]]:
        """Возвращает историю команд"""
        history = self.history
        if limit and limit > 0:
            history = history[-limit:]
        return history

    def clear_history(self):
        """Очищает историю"""
        self.history = []
        self._save_history()

    def get_last_commands(self, count: int) -> List[Dict[str, Any]]:
        """Возвращает последние N команд"""
        return self.history[-count:] if count > 0 else []


history_manager = HistoryManager()
