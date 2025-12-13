from logging import Logger
import pathlib
import os



def parse_not_exists(path: pathlib.Path, logger: Logger) -> None:
    if not path.exists():
        logger.error(f"Не найден: {path}")
        raise FileNotFoundError(path)

# проверка, что path директория
def parse_not_is_dir(path: pathlib.Path, logger: Logger) -> None:
    if not path.is_dir():
        logger.error(f"Не директория: {path}")
        raise NotADirectoryError(path)

# проверка, что path файл
def parse_is_dir(path: pathlib.Path, logger: Logger) -> None:
    if path.is_dir():
        logger.error(f"Не файл: {path}")
        raise NotADirectoryError(path)


def parse_w_ok(path: pathlib.Path, logger: Logger) -> None:
    if not os.access(path, os.W_OK):
        logger.error(f"Отказано в доступе для записи: {path}")
        raise PermissionError(path)


def parse_r_ok(path: pathlib.Path, logger: Logger)-> None:
    if not os.access(path, os.R_OK):
        logger.error(f"Отказано в доступе для чтения: {path}")
        raise PermissionError(path)


def parse_x_ok(path: pathlib.Path, logger: Logger)-> None:
    if not os.access(path, os.X_OK):
        logger.error(f"Отказано в доступе для выполнения: {path}")
        raise PermissionError(path)
