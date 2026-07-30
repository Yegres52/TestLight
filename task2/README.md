# Task 2

Скрипты для работы с COCO-датасетом.

## Зависимости

Python 3.10+. Внешние библиотеки не нужны.

## Запуск

Из папки `task2`:

```bash
python3 restructure_dataset.py
python3 validate_dataset.py
python3 convert_to_yolo.py
```

## Файлы

- `restructure_dataset.py` - раскладывает изображения по папкам классов и создает `restructured_dataset/annotations/updated_annotations.json`.
- `validate_dataset.py` - проверяет обновленный датасет и сохраняет `restructured_dataset/dataset_report.json`.
- `convert_to_yolo.py` - создает YOLO-версию датасета в папке `yolo_dataset`.

По умолчанию исходный датасет берется из `../task_train/task_train_coco 1.0`.
