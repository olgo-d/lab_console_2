import os

from src.common.config import LOGGING_CONFIG

import logging
import logging.config
import sys
from pathlib import Path

import typer
from typer import Typer, Context
from typing import Optional, Literal
from src.dependencies.container import Container
from src.enums.file_mode import FileReadMode
from src.services.OSconsole import OSConsoleService
from src.history.history_config import history_manager
app = Typer(help="Набор консольных команд для работы с файловой системой.")


def get_container(ctx: Context) -> Container:
    container = ctx.obj
    if not isinstance(container, Container):
        raise RuntimeError("Контейнер DI не инициализирован.")
    return container


@app.callback()
def main(ctx: Context):
    if not logging.getLogger().handlers:
        logging.config.dictConfig(LOGGING_CONFIG)
    logger = logging.getLogger(__name__)
    ctx.obj = Container(
        console_service=OSConsoleService(logger=logger),
    )


@app.command()
def ls(
    ctx: Context,
    path: Path = typer.Argument(
        os.getcwd(), exists=False, readable=False, help="выводит содержимое директории"
    ),
    long_format: bool = typer.Option(
        False, "--long", "-l", help="выводит содержимое директории с полной информацией"
    ),
) -> None:
    """
    Вывести список всех файлов в каталоге.
    :param ctx: Объект контекста типа для имитации контейнера di
    :param path: путь к каталогу для отображения списка
    :param long_format: использовать формат длинного списка
    :return: содержимое каталога
    """
    try:
        container: Container = get_container(ctx)
        content = container.console_service.ls(path, long_format)
        sys.stdout.writelines(content)
    except OSError as e:
        typer.echo(e)


@app.command()
def cat(
    ctx: Context,
    filename: Path = typer.Argument(
        ..., exists=False, readable=False, help="печатает файл"
    ),
    read_mode: bool = typer.Option(False, "--bytes", "-b", help="Чтение в формате bytes"),
):
    """
    Cat a file
    :param ctx: Объект контекста типа для имитации контейнера di
    :param filename: Имя файла для cat
    :param read_mode: Режим чтения файла в (bytes/string)
    :return: содержимое файла
    """
    try:
        container: Container = get_container(ctx)
        mode: Literal[FileReadMode.string, FileReadMode.bytes] = (
            FileReadMode.bytes if read_mode else FileReadMode.string
        )
        data = container.console_service.cat(
            filename,
            mode=mode,
        )
        if isinstance(data, bytes):
            sys.stdout.buffer.write(data)
        else:
            sys.stdout.write(data)
    except OSError as e:
        typer.echo(e)

@app.command()
def cd(
    ctx: Context,
    dirname: Path = typer.Argument(
        ..., exists=False, readable=False, help="осуществляет переход в новую директорию"
    ),
):
    """
    Сменить каталог
    :param ctx: Объект контекста типа для имитации контейнера di
    :param dirname: каталог на cd
    :return: None
    """
    try:
        container: Container = get_container(ctx)
        data = container.console_service.cd(dirname)

        typer.echo(data)

    except OSError as e:
        typer.echo(e)

@app.command()
def cp(
    ctx: Context,
    copyname: Path = typer.Argument(
        ..., exists=False, readable=False, help="Копирование файла из источника в назначение."
    ),
    dirname: Path = typer.Argument(
        ..., exists=False, readable=False, help="Куда копировать"
    ),
    recursion_flag: bool = typer.Option(False, "-r", help="рекурсивное копирование каталога"),
) -> None:
    """
    Копирование файла из источника в назначение
    :param ctx: Объект контекста типа для имитации контейнера di
    :param copyname: копируемый файл
    :param dirname: каталог для копирования
    :param recursion_flag: рекурсивное копирование каталога
    :return: None
    """

    container: Container = get_container(ctx)
    data = container.console_service.cp(copyname, dirname, recursion_flag)

    typer.echo(data)

@app.command()
def rm(
    ctx: Context,
    filename: Path = typer.Argument(
        ..., exists=False, readable=False, help="Удаление указанного файла."
    ),
    recursion_flag: bool = typer.Option(False, "-r", help="рекурсивное удаление каталога"),
) -> None:
    """
    Удаление указанного файла/каталога.
    :param ctx: Объект контекста типа для имитации контейнера di
    :param filename: файл/каталог для удаления
    :param recursion_flag: рекурсивное копирование каталога
    :return: None
    """

    container: Container = get_container(ctx)
    data = container.console_service.rm(filename, recursion_flag)

    typer.echo(data)

@app.command()
def mv(
    ctx: Context,
    filename: Path = typer.Argument(
        ..., exists=False, readable=False, help="Перемещение или переименование файла/каталога."
    ),
    newname_or_dirname: Path = typer.Argument(
        ..., exists=False, readable=False, help="новое имя файла/имя каталога для перемещения"
    ),
) -> None:
    """
    Перемещение или переименование файла/каталога.
    :param ctx: Объект контекста типа для имитации контейнера di
    :param filename: файл для обработки
    :param newname_or_dirname: новое имя файла/имя каталога для перемещения
    :return: None
    """

    container: Container = get_container(ctx)
    data = container.console_service.mv(filename, newname_or_dirname)

    typer.echo(data)

@app.command()
def zip(
    ctx: Context,
    folder: Path = typer.Argument(
        ..., exists=False, readable=False, help="создание архива формата ZIP из каталога"
    ),
    filename: Path = typer.Argument(
        ..., exists=False, readable=False,
    ),
) -> None:
    """
    создание архива формата ZIP из каталога.
    :param ctx: Объект контекста типа для имитации контейнера di
    :param folder: архивируемый файл
    :param filename: имя каталога для архивации
    :return: None
    """

    container: Container = get_container(ctx)
    data = container.console_service.zip(folder, filename)

    typer.echo(data)

@app.command()
def unzip(
    ctx: Context,
    filename: Path = typer.Argument(
        ..., exists=False, readable=False, help="распаковка архива ZIP в текущий каталог."
    ),
) -> None:
    """
    распаковка архива ZIP в текущий каталог.
    :param ctx: Объект контекста типа для имитации контейнера di
    :param filename: файл для распаковки
    :return: None
    """

    container: Container = get_container(ctx)
    data = container.console_service.unzip(filename)

    typer.echo(data)

@app.command()
def tar(
    ctx: Context,
    folder: Path = typer.Argument(
        ..., exists=False, readable=False, help="создание архива формата TAR.GZ."
    ),
    filename: Path = typer.Argument(
        ..., exists=False, readable=False,
    ),
) -> None:
    """
    создание архива формата TAR.GZ.
    :param ctx: Объект контекста типа для имитации контейнера di
    :param folder: архивируемый файл
    :param filename: имя каталога для архивации
    :return: None
    """

    container: Container = get_container(ctx)
    data = container.console_service.tar(folder, filename)

    typer.echo(data)

@app.command()
def untar(
    ctx: Context,
    filename: Path = typer.Argument(
        ..., exists=False, readable=False, help="распаковка архива TAR.GZ."
    ),
) -> None:
    """
    распаковка архива TAR.GZ.
    :param ctx: Объект контекста типа для имитации контейнера di
    :param filename: файл для распаковки
    :return: None
    """

    container: Container = get_container(ctx)
    data = container.console_service.untar(filename)

    typer.echo(data)

@app.command()
def grep(
    ctx: Context,
    pattern: str,
    path: Path = typer.Argument(
        ..., exists=False, readable=False, help="поиск строк, соответствующих шаблону pattern в файлах."
    ),
    recursion_flag: bool = typer.Option(False, "-r", help="рекурсивный поиск в подкаталогах."),
    ignore_flag: bool = typer.Option(False, "-r", help="поиск без учёта регистра.")
    ) -> None:
    """
    поиск строк, соответствующих шаблону pattern в файлах.
    :param ctx: Объект контекста типа для имитации контейнера di
    :param pattern: шаблон для поиска
    :param path: файл, в котором происходит поиск
    :param recursion_flag: рекурсивный поиск в подкаталогах.
    :param ignore_flag: поиск без учёта регистра.
    :return: список совпадений
    """

    container: Container = get_container(ctx)
    data = container.console_service.grep(pattern, path, recursion_flag, ignore_flag)

    typer.echo(data)


@app.command()
def history(
    count: Optional[int] = typer.Argument(
    None,
    help="вывод последних № введённых команд с их номерами"
    )
):
    """
    вывод последних № введённых команд с их номерами
    :param count: Количество последних команд для показа
    :return: список команд
    """
    all_commands = history_manager.get_history()

    if not all_commands:
        typer.echo("История команд пуста")

    commands_to_show = all_commands if count is None else history_manager.get_last_commands(count)

    if not commands_to_show:
        typer.echo("Нет команд для отображения")

    for entry in commands_to_show:
        typer.echo(f"{entry['id']}  {entry['command']}")



if __name__ == "__main__":
    app()
