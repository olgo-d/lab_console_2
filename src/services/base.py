from abc import ABC, abstractmethod
from os import PathLike
from typing import Literal
from pathlib import Path
from src.enums.file_mode import FileReadMode


class OSConsoleServiceBase(ABC):
    @abstractmethod
    def ls(self,
        path: PathLike[str] | str, long_format: bool = False
    ) -> list[str]: ...

    @abstractmethod
    def cat(
        self,
        filename: PathLike | str,
        mode: Literal[FileReadMode.string, FileReadMode.bytes] = FileReadMode.string,
    ) -> str | bytes: ...

    @abstractmethod
    def cd(
        self,
        dirname: PathLike[str] | str
    ) -> Path: ...

    @abstractmethod
    def cp(
            self,
            copyname: PathLike[str] | str,
            dirname: PathLike[str] | str,
            recursion_flag: bool = False,
    ) -> None: ...

    @abstractmethod
    def rm(
            self,
            filename: PathLike[str] | str,
            recursion_flag: bool = False,
    ) -> None: ...

    @abstractmethod
    def mv(
            self,
            filename: PathLike[str] | str,
            newname_or_dirname: PathLike[str] | str,
    ) -> None: ...

    @abstractmethod
    def zip(
            self,
            folder: PathLike[str] | str,
            filename: PathLike[str] | str
    ) -> None: ...

    @abstractmethod
    def unzip(
            self,
            filename: PathLike[str] | str
    ) -> None: ...

    @abstractmethod
    def tar(
            self,
            folder: PathLike[str] | str,
            filename: PathLike[str] | str
    ) -> None: ...

    @abstractmethod
    def untar(
            self,
            filename: PathLike[str] | str
    ) -> None: ...

    @abstractmethod
    def grep(
            self,
            pattern: str,
            path: PathLike[str] | str,
            recursion_flag: bool,
            ignore_flag: bool
    ) -> list[list[str]]: ...
