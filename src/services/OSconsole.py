from datetime import datetime
from logging import Logger
import os
from pathlib import Path
from typing import Literal
from src.services.parse_func import parse_x_ok, parse_r_ok, parse_w_ok, parse_is_dir, parse_not_is_dir, parse_not_exists
import stat
import shutil
from src.enums.file_mode import FileReadMode
from src.services.base import OSConsoleServiceBase
import zipfile
import tarfile
import re
from src.history.history_config import history_manager



class OSConsoleService(OSConsoleServiceBase):
    def __init__(self, logger: Logger):
        self._logger = logger

    def ls(
        self,
        filename: (os.PathLike[str] | str | None) = None,
        long_format: bool = False
    ) -> list[str]:

        if filename is None:
            filename = Path.cwd()

        path = Path(filename)

        if long_format:
            history_manager.add_command('ls', [str(filename), '-l'])
        else:
            history_manager.add_command('ls', [str(filename)])

        parse_not_exists(path, self._logger)
        parse_r_ok(path, self._logger)
        parse_not_is_dir(path, self._logger)

        self._logger.info(f"Вывод содержимого директории {path}")
        try:

            if long_format:
                parse_x_ok(path, self._logger)
                entry_long = []
                for file in path.iterdir():
                    file_info = file.stat()
                    type_and_access = stat.filemode(file_info.st_mode)
                    kol_link = file_info.st_nlink
                    size = file_info.st_size
                    chdate = datetime.fromtimestamp(file_info.st_mtime).strftime("%b %d %H:%M")
                    entry_str = f"{type_and_access} {kol_link:>2} {size:>8} {chdate} {file.name}\n"
                    entry_long.append(entry_str)

                return entry_long
            else:
                return [entry.name + "\n" for entry in path.iterdir()]
        except OSError as e:
            self._logger.exception(f"Error reading {filename}: {e}")
            raise e


    def cat(
        self,
        filename: os.PathLike[str] | str,
        mode: Literal[FileReadMode.string, FileReadMode.bytes] = FileReadMode.string,
    ) -> str | bytes:

        if mode:
            history_manager.add_command('cat', [str(filename), mode])
        else:
            history_manager.add_command('cat', [str(filename)])

        path = Path(filename)

        parse_not_exists(path, self._logger)
        parse_is_dir(path, self._logger)
        parse_r_ok(path, self._logger)

        try:
            self._logger.info(f"Reading file {filename} in mode {mode}")
            match mode:
                case FileReadMode.string:
                    return path.read_text(encoding="utf-8")
                case FileReadMode.bytes:
                    return path.read_bytes()
        except OSError as e:
            self._logger.exception(f"Error reading {filename}: {e}")
            raise e



    def cd(
        self,
        dirname: os.PathLike[str] | str
    ) -> Path:

        history_manager.add_command('cd', [dirname])

        path = Path(dirname)

        parse_not_exists(path, self._logger)
        parse_not_is_dir(path, self._logger)
        parse_x_ok(path, self._logger)


        try:
            if dirname == '~':
                path = Path.home()

            os.chdir(path)
            self._logger.info(f"Текущая директория: {path}")
            return path


        except OSError as e:
            self._logger.exception(f"Ошибка при изменении текущей директории на {dirname}: {e}")
            raise e

    def cp(
        self,
        copyname: os.PathLike[str] | str,
        dirname: os.PathLike[str] | str,
        recursion_flag: bool = False,
    ) -> None:

        if recursion_flag:
            history_manager.add_command('cp', [str(copyname), str(dirname), recursion_flag])
        else:
            history_manager.add_command('cp', [str(copyname), str(dirname)])

        copy_path = Path(copyname)
        dir_path = Path(dirname)

        parse_not_exists(copy_path, self._logger)
        parse_r_ok(copy_path, self._logger)

        if not dir_path.exists():
            if copy_path.is_dir() and recursion_flag:
                parent = dir_path.parent
                parse_not_exists(parent, self._logger)
                parse_w_ok(parent, self._logger)
            else:
                self._logger.error(f"Целевая директория не найдена: {dir_path}")
                raise FileNotFoundError(dir_path)
        else:
            parse_w_ok(dir_path, self._logger)

        if copy_path.is_dir() and not recursion_flag:
            self._logger.error("Попытка копировать каталог без флага рекурсии")
            raise OSError("Нельзя копировать каталог без флага рекурсии")

        try:
            if copy_path.is_dir():
                parse_x_ok(copy_path, self._logger)
                shutil.copytree(copy_path, dir_path, dirs_exist_ok=True)
            else:
                if dir_path.is_dir():
                    target = dir_path / copy_path.name
                else:
                    target = dir_path

                parse_w_ok(target.parent, self._logger)

                shutil.copy2(copy_path, target)

        except OSError as e:
            self._logger.exception(f"Ошибка при копировании файла {copyname} в директорию {dirname}: {e}")
            raise e

    def rm(
        self,
        filename: os.PathLike[str] | str,
        recursion_flag: bool = False,
    ) -> None:

        if recursion_flag:
            history_manager.add_command('rm', [str(filename), recursion_flag])
        else:
            history_manager.add_command('rm', [str(filename)])

        path = Path(filename)

        if path.resolve() in [Path("/").resolve()] or str(path) == "..":
            self._logger.error("Попытка удалить корневой или родительский каталог")
            raise PermissionError("Нельзя удалять / или ..")

        parse_not_exists(path, self._logger)

        parse_w_ok(path.parent, self._logger)

        try:
            if input(f"Вы уверенны, что хотите удалить {filename}: y/n").lower() == "y":

                if recursion_flag:
                    parse_w_ok(path, self._logger)
                    parse_x_ok(path, self._logger)
                    shutil.rmtree(path)
                else:
                    if path.is_dir():
                        if path.iterdir():
                            os.rmdir(path)
                        else:
                            self._logger.error(f"Удаляемая директория {filename} непустая")
                            raise
                    else:
                        os.remove(path)

        except OSError as e:
            self._logger.exception(f"Ошибка при удалении: {e}")
            raise e

    def mv(
        self,
        filename: os.PathLike[str] | str,
        newname_or_dirname: os.PathLike[str] | str,
    ) -> None:

        history_manager.add_command('mv', [str(filename), str(newname_or_dirname)])

        path_file = Path(filename)

        parse_not_exists(path_file, self._logger)
        parse_x_ok(path_file.parent, self._logger)

        try:
            # перемещение файла
            if os.path.isdir(newname_or_dirname):
                path_dir = Path(newname_or_dirname)
                parse_not_exists(path_dir, self._logger)
                # проверка есть ли права на изменение директории для перемещения файла
                parse_w_ok(path_file, self._logger)
                shutil.move(path_file, path_dir)
                self._logger.info(f'Перемещение файла {filename} в директорию {newname_or_dirname}')

            # переименование файла
            else:
                self._logger.info(f'Переименовываем {filename} в {newname_or_dirname}')
                os.rename(path_file, newname_or_dirname)


        except OSError as e:
            self._logger.exception(f'Перемещение файла {filename} в директорию {newname_or_dirname}')
            raise e


    def zip(
        self,
        folder: os.PathLike[str] | str,
        filename: os.PathLike[str] | str
    ) -> None:

        history_manager.add_command('mv', [str(filename), str(filename)])

        folder = Path(folder)
        filename = Path(filename)

        parse_not_exists(folder, self._logger)
        parse_not_is_dir(folder, self._logger)
        parse_r_ok(folder, self._logger)

        try:
            with zipfile.ZipFile(filename, "w", zipfile.ZIP_DEFLATED) as zip_creat:
                for root, dirs, files in os.walk(folder):
                    for file in files:
                        file_path = Path(root, file)
                        zip_creat.write(file_path, file_path.relative_to(folder))
            self._logger.info(f"Создан ZIP архив {filename.name} в {filename.parent}")
        except OSError:
            self._logger.exception(f"Ошибка создания ZIP архива {filename} из {folder}")
            raise OSError(f"Ошибка создания ZIP архива {filename} из {folder}")


    def unzip(
        self,
        filename: os.PathLike[str] | str
    ) -> None:

        history_manager.add_command('unzip', [str(filename)])

        filename = Path(filename)

        parse_not_exists(filename, self._logger)
        parse_is_dir(filename, self._logger)
        parse_r_ok(filename, self._logger)

        try:
            with zipfile.ZipFile(filename, 'r') as zip_open:
                zip_open.extractall()
            self._logger.info(f"Архив ZIP {filename} распакован в {Path.cwd()}")


        except (OSError, zipfile.BadZipFile):

            self._logger.exception(
                f"Ошибка распаковки архива ZIP {filename} в текущий каталог."
            )

            raise OSError(
                f"Ошибка распаковки архива ZIP {filename} в текущий каталог."
            )


    def tar(
        self,
        folder: os.PathLike[str] | str,
        filename: os.PathLike[str] | str
    ) -> None:

        history_manager.add_command('tar', [str(folder), str(filename)])

        folder = Path(folder)
        filename = Path(filename)

        parse_not_exists(folder, self._logger)
        parse_not_is_dir(folder, self._logger)
        parse_r_ok(folder, self._logger)

        try:
            with tarfile.TarFile(filename, "w") as tar_creat:
                tar_creat.add(folder, arcname=folder.name)
            self._logger.info(f"Создан TAR.GZ архив {filename.name} в {filename.parent}")
        except OSError:
            self._logger.exception(f"Ошибка создания TAR.GZ архива {filename} из {folder}")
            raise OSError(f"Ошибка создания TAR.GZ архива {filename} из {folder}")


    def untar(
        self,
        filename: os.PathLike[str] | str
    ) -> None:

        history_manager.add_command('untar', [str(filename)])

        filename = Path(filename)

        parse_not_exists(filename, self._logger)
        parse_is_dir(filename, self._logger)
        parse_r_ok(filename, self._logger)

        try:
            with tarfile.TarFile(filename, 'r') as tar_open:
                tar_open.extractall()
            self._logger.info(f"Архив TAR.GZ {filename} распакован в {Path.cwd()}")

        except OSError:
            self._logger.exception(f"Ошибка распаковки архива TAR.GZ {filename} в текущий каталог.")
            raise OSError(f"Ошибка распаковки архива TAR.GZ {filename} в текущий каталог.")


    def grep(
            self,
            pattern: str,
            path: os.PathLike[str] | str,
            recursion_flag: bool,
            ignore_flag: bool
    ) -> list[list[str]]:

        flag = [str(pattern), str(path)]
        if recursion_flag:
            flag.append(recursion_flag)
        if ignore_flag:
            flag.append(ignore_flag)
        history_manager.add_command('grep', flag)

        try:
            if ignore_flag:
                search_pattern = re.compile(pattern, flags=re.IGNORECASE | re.UNICODE)
            else:
                search_pattern = re.compile(pattern, flags=re.UNICODE)
        except re.error:
            self._logger.error(f"Ошибка компиляции регулярного выражения {pattern}")
            raise OSError(f"Ошибка компиляции регулярного выражения {pattern}")

        path = Path(path)
        result: list[list[str]] = []

        parse_not_exists(path, self._logger)

        if path.is_file():
            files_to_process = [path]
        else:
            if recursion_flag:
                files_to_process = list(path.rglob('*'))
            else:
                files_to_process = list(path.glob('*'))
            files_to_process = [file_path for file_path in files_to_process if file_path.is_file()]

        for file_path in files_to_process:
            try:
                with open(file_path, "r", encoding="utf-8", errors="ignore") as file:
                    for line_number, line in enumerate(file, start=1):
                        for match in search_pattern.finditer(line):
                            found_text = line[match.start():match.end()]
                            if found_text:
                                result.append([str(file_path), str(line_number), found_text])
            except OSError:
                self._logger.error(f"Ошибка открытия {file_path}")
                raise OSError(f"Ошибка открытия {file_path}")

        return result
