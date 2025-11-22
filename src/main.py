import os

from src.common.config import LOGGING_CONFIG

import logging
import sys
from pathlib import Path

import typer
from typer import Typer, Context
from typing import Optional
from src.dependencies.container import Container
from src.enums.file_mode import FileReadMode
from src.services.OSconsole import OSConsoleService
from src.history.history_config import HistoryManager
app = Typer()


def get_container(ctx: Context) -> Container:
    container = ctx.obj
    if not isinstance(container, Container):
        raise RuntimeError("DI container is not initialized")
    return container


@app.callback()
def main(ctx: Context):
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
    List all files in a directory.
    :param ctx:   typer context object for imitating di container
    :param path:  path to directory to list
    :param long_format: use long listing format
    :return: content of directory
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
    mode: bool = typer.Option(False, "--bytes", "-b", help="Read as bytes"),
):
    """
    Cat a file
    :param ctx: typer context object for imitating di container
    :param filename: Filename to cat
    :param mode: Mode to read the file in
    :return:
    """
    try:
        container: Container = get_container(ctx)
        mode = FileReadMode.bytes if mode else FileReadMode.string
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
    Сhange directory
    :param ctx: typer context object for imitating di container
    :param dirname: directory to cd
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
        ..., exists=False, readable=False, help="печатает файл"
    ),
    dirname: Path = typer.Argument(
        ..., exists=False, readable=False, help="печатает файл"
    ),
    recursion_flag: bool = typer.Option(False, "-r", help=""),
) -> None:

    container: Container = get_container(ctx)
    data = container.console_service.cp(copyname, dirname, recursion_flag)

    typer.echo(data)

@app.command()
def rm(
    ctx: Context,
    filename: Path = typer.Argument(
        ..., exists=False, readable=False, help="печатает файл"
    ),
    recursion_flag: bool = typer.Option(False, "-r", help=""),
) -> None:

    container: Container = get_container(ctx)
    data = container.console_service.rm(filename, recursion_flag)

    typer.echo(data)

@app.command()
def mv(
    ctx: Context,
    filename: Path = typer.Argument(
        ..., exists=False, readable=False, help="печатает файл"
    ),
    newname_or_dirname: Path = typer.Argument(
        ..., exists=False, readable=False, help="печатает файл"
    ),
) -> None:

    container: Container = get_container(ctx)
    data = container.console_service.mv(filename, newname_or_dirname)

    typer.echo(data)

@app.command()
def zip(
    ctx: Context,
    folder: Path = typer.Argument(
        ..., exists=False, readable=False, help="печатает файл"
    ),
    filename: Path = typer.Argument(
        ..., exists=False, readable=False, help="печатает файл"
    ),
) -> None:

    container: Container = get_container(ctx)
    data = container.console_service.zip(folder, filename)

    typer.echo(data)

@app.command()
def unzip(
    ctx: Context,
    filename: Path = typer.Argument(
        ..., exists=False, readable=False, help="печатает файл"
    ),
) -> None:

    container: Container = get_container(ctx)
    data = container.console_service.unzip(filename)

    typer.echo(data)

@app.command()
def tar(
    ctx: Context,
    folder: Path = typer.Argument(
        ..., exists=False, readable=False, help="печатает файл"
    ),
    filename: Path = typer.Argument(
        ..., exists=False, readable=False, help="печатает файл"
    ),
) -> None:

    container: Container = get_container(ctx)
    data = container.console_service.tar(folder, filename)

    typer.echo(data)

@app.command()
def untar(
    ctx: Context,
    filename: Path = typer.Argument(
        ..., exists=False, readable=False, help="печатает файл"
    ),
) -> None:

    container: Container = get_container(ctx)
    data = container.console_service.untar(filename)

    typer.echo(data)

@app.command()
def grep(
    ctx: Context,
    pattern: str,
    path: Path = typer.Argument(
        ..., exists=False, readable=False, help="печатает файл"
    ),
    recursion_flag: bool = typer.Option(False, "-r", help=""),
    ignore_flag: bool = typer.Option(False, "-r", help="")
    ) -> list[list[str]]:

    container: Container = get_container(ctx)
    data = container.console_service.grep(pattern, path, recursion_flag, ignore_flag)

    typer.echo(data)


# Глобальный менеджер истории
history_manager = HistoryManager()


@app.command()
def history(
    count: Optional[int] = typer.Argument(
    None,
    help="Количество последних команд для показа"
    )
):
    """
    Вывод последних введённых команд с их номерами
    """
    all_commands = history_manager.get_history()

    if not all_commands:
        typer.echo("История команд пуста")

    # Если не указано количество, показываем все
    commands_to_show = all_commands if count is None else history_manager.get_last_commands(count)

    if not commands_to_show:
        typer.echo("Нет команд для отображения")

    for entry in commands_to_show:
        typer.echo(f"{entry['id']}  {entry['command']}")



if __name__ == "__main__":
    app()
