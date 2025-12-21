# Лабораторная работа №2 — мини-оболочка с файловыми командами
Автор: Демидова Ольга Александровна<br>
Учебная группа: М8О-106БВ-25

## Требования

* Python 3.13+
* Зависимости: requirements.txt

## Запуск

```bash
python -m src.main --help
````

Пример:

```bash
python -m src.main ls -l .
```

## Команды

Ниже — команды, которые определены в `src/main.py` и реализованы в `src/services/OSConsole.py`.<br>
*В квадратных скобках указан необязательный аргумент функции.*

### `ls [PATH] [-l]`

Показать содержимое каталога.

* `PATH` — путь к каталогу (по умолчанию текущая директория)
* `-l, --long` — длинный формат: права, количество ссылок, размер, дата изменения, имя

Примеры:

```bash
python -m src.main ls
python -m src.main ls -l .
```

### `cd DIR`

Сменить текущий каталог.

Пример:

```bash
python -m src.main cd ..
```

### `cat FILE [-b]`

Вывести содержимое файла.

* `-b, --bytes` — читать как байты и печатать в stdout как бинарные данные

Примеры:

```bash
python -m src.main cat README.md
python -m src.main cat image.bin -b
```

### `cp SRC DST [-r]`

Копирование каталогов через `shutil.copytree()`.

* `SRC` — исходный каталог
* `DST` — каталог назначения
* `-r` — включает режим `dirs_exist_ok=True`, содержимое будет копироваться в уже существующий каталог назначения

Пример:

```bash
python -m src.main cp ./src ./backup_src -r
```

### `rm PATH [-r]`

Удаление файла или каталога.

* При запуске команда спрашивает подтверждение `y/n`
* `-r` — рекурсивное удаление каталога (`shutil.rmtree`)

Примеры:

```bash
python -m src.main rm ./file.txt
python -m src.main rm ./folder -r
```

### `mv SRC DST`

Перемещение файла в каталог или переименование.

Пример:

```bash
python -m src.main mv ./file.txt ./renamed.txt
```

### Архивы

#### `zip DIR ARCH.zip`

Создать ZIP-архив из каталога.

```bash
python -m src.main zip ./data ./data.zip
```

#### `unzip ARCH.zip`

Распаковать ZIP-архив в текущий каталог.

```bash
python -m src.main unzip ./data.zip
```

#### `tar DIR ARCH.tar`

Создать TAR-архив из каталога.

```bash
python -m src.main tar ./data ./data.tar
```

#### `untar ARCH.tar`

Распаковать TAR-архив в текущий каталог.

```bash
python -m src.main untar ./data.tar
```

### `grep PATTERN PATH [-r] [-i]`

Поиск по содержимому файлов с использованием регулярных выражений.

* `PATTERN` — regex-шаблон
* `PATH` — файл или папка
* `-r` — рекурсивный обход подкаталогов
* `-i` — игнорировать регистр (поиск без учёта регистра)

Пример:

```bash
python -m src.main grep "foo" ./data -r
```

## История

### `history [N]`

Показать историю команд.

* Без аргументов выводит всю историю
* С числом `N` — последние `N` команд

История хранится в JSON-файле `command.history` в корне проекта.

Примеры:

```bash
python -m src.main history
python -m src.main history 10
```

## Логи

Логирование настроено через `logging` и пишет в файл `shell.log` (RotatingFileHandler) и дублирует в консоль с уровня "WARNING".

Формат строки лога:

```
YYYY-MM-DD HH:MM:SS [LEVEL] logger_name: message
```

## Тесты

В проекте есть набор тестов на `pytest` + `pyfakefs` (эмуляция файловой системы):

```bash
pytest -q
```

## Структура проекта

* `src/main.py` — CLI (Typer), объявления команд
* `src/services/OSConsole.py` — реализация операций
* `src/services/parse_func.py` — проверки существования и прав доступа
* `src/common/config.py` — конфигурация логирования
* `src/history/history_config.py` — менеджер истории (`.history`)
* `tests/` — тесты
