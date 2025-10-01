from typing import Dict, Generator

import numpy as np
import pandas as pd


def parse_excel(
    file_path: str,
    sheet_name: str = "Динамика запасов МТР за период",
) -> Generator[Dict, None, None]:
    """
    Парсинг Excel файла с фильтрацией через генератор.

    Читает указанный лист Excel файла, обрабатывает данные и возвращает записи
    через генератор. Заменяет NaN значения, переименовывает колонки и фильтрует
    записи с положительным количеством.

    Args:
        file_path (str): Путь к Excel файлу для парсинга
        sheet_name (str): Название листа для чтения (по умолчанию 'Динамика запасов МТР за период')

    Yields:
        Dict: Словарь с данными одной строки, содержащий ключи:
            - sklad: Склад
            - name_detail: Наименование детали
            - count: Количество
            - company: Компания
            - details: Детали

    Raises:
        Exception: При ошибках чтения или обработки файла

    Note:
        Функция ожидает определенную структуру Excel файла с конкретными колонками
    """
    try:
        # Читаем Excel файл
        df = pd.read_excel(file_path, sheet_name=sheet_name)

        # Заменяем NaN на 0
        df = df.replace({np.nan: 0})

        # Переименовываем колонки (добавляем недостающие, если колонок больше)
        current_columns = list(df.columns)
        new_columns = [
            "nul",
            "nul",
            "nul",
            "company",
            "nul",
            "sklad",
            "nul",
            "nul",
            "nul",
            "details",
            "nul",
            "name_detail",
            "nul",
            "nul",
            "nul",
            "nul",
            "nul",
            "nul",
            "count",
            "nul",
        ]

        # Берем только нужное количество колонок
        df.columns = new_columns[: len(current_columns)]

        # Преобразуем колонку 'count' в числовой формат и фильтруем
        df["count"] = pd.to_numeric(df["count"], errors="coerce").fillna(0)
        df = df[df["count"] > 0]

        # Генератор для итерации
        for _, row in df.iterrows():
            yield row.to_dict()

    except Exception as e:
        print(f"Ошибка при чтении файла {file_path}: {e}")
        raise


# Альтернативная версия с более надежной обработкой
def parse_excel_improved(
    file_path: str,
    sheet_name: str = "Динамика запасов МТР за период",
) -> Generator[Dict, None, None]:
    """
    Улучшенная версия парсера с проверкой структуры данных.

    Обеспечивает более надежное чтение Excel файлов с диагностикой и валидацией.
    Использует гибкое сопоставление колонок и проверяет наличие обязательных полей.

    Args:
        file_path (str): Путь к Excel файлу для парсинга
        sheet_name (str): Название листа для чтения (по умолчанию 'Динамика запасов МТР за период')

    Yields:
        Dict: Словарь с данными одной строки, содержащий ключи:
            - company: Компания
            - sklad: Склад
            - details: Детали
            - name_detail: Наименование детали
            - count: Количество

    Raises:
        Exception: При ошибках чтения или обработки файла
    """
    try:
        # Читаем Excel файл
        df = pd.read_excel(file_path, sheet_name=sheet_name)

        print(f"Прочитано строк: {len(df)}, колонок: {len(df.columns)}")
        print("Исходные колонки:", list(df.columns))

        # Заменяем NaN на 0
        df = df.replace({np.nan: 0})

        # Определяем маппинг колонок
        column_mapping = {
            3: "company",
            5: "sklad",
            9: "details",
            11: "name_detail",
            18: "count",
        }

        # Создаем новые названия колонок
        new_columns = []
        for i in range(len(df.columns)):
            if i in column_mapping:
                new_columns.append(column_mapping[i])
            else:
                new_columns.append(f"nul_{i}")

        df.columns = new_columns

        # Проверяем наличие нужных колонок
        required_columns = ["count"]
        for col in required_columns:
            if col not in df.columns:
                print(f"Предупреждение: колонка '{col}' не найдена")
                return

        # Преобразуем и фильтруем данные
        df["count"] = pd.to_numeric(df["count"], errors="coerce").fillna(0)
        df = df[df["count"] > 0]

        print(f"После фильтрации осталось строк: {len(df)}")

        # Генератор для итерации
        for _, row in df.iterrows():
            yield row.to_dict()

    except Exception as e:
        print(f"Ошибка при чтении файла {file_path}: {e}")
        raise
