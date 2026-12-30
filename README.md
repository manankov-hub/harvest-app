# Harvest — Определение производственной себестоимости продукции растениеводства

Разработчик: Ирина Владимировна

## Структура проекта
- main.py — точка входа, графический интерфейс (PyQt5)
- logic.py — логика расчётов
- database.py — работа с базой данных (SQLAlchemy)
- harvest.db — база данных SQLite
- tests/ — автотесты (pytest)

## Установка зависимостей
pip install -r requirements.txt

## Запуск приложения
python main.py

## Запуск тестов
python -m pytest tests/ -v
