# Task 1

Скрипты для анализа XML-аннотаций CVAT.

## Зависимости

Python 3.10+. Внешние библиотеки не нужны.

## Запуск

Из папки `task1`:

```bash
python3 general_stats.py
python3 class_stats.py
python3 figure_type_stats.py
python3 modify_xml.py
```

Если XML-файлы лежат в другой папке:

```bash
python3 general_stats.py --input-dir ../task_train
python3 class_stats.py --input-dir ../task_train
python3 figure_type_stats.py --input-dir ../task_train
python3 modify_xml.py --input-dir ../task_train
```

## Файлы

- `general_stats.py` - общая статистика по изображениям и фигурам.
- `class_stats.py` - статистика фигур по классам.
- `figure_type_stats.py` - статистика фигур по типам.
- `modify_xml.py` - создает XML-копии с суффиксом `_modified`.

`modify_xml.py` не перезаписывает исходные XML.
