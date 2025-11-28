# Каталог API — FastAPI, БД и Google Sheets

REST API для работы с каталогом товаров. Проект создан как pet-проект для портфолио: демонстрирует работу с FastAPI, асинхронной БД, интеграцией с Google Sheets и экспортом данных в JSON.

## Основные возможности

- Загрузка данных каталога из Google Sheets через gspread.
- CRUD-операции по товарам.
- Экспорт текущего состояния БД в JSON.
- Документация и тестирование через Swagger UI.

## Стек технологий

- Python 3.10+
- FastAPI
- SQLAlchemy (async)
- SQLite / PostgreSQL
- Pydantic
- Uvicorn
- Google Sheets API
- gspread

## Эндпоинты

| Метод  | URL                                      | Описание                                   |
| ------ | ---------------------------------------- | ------------------------------------------ |
| GET    | `/products/products`                     | Получение всего содержимого БД             |
| POST   | `/products/products`                     | Добавить новый продукт в базу              |
| GET    | `/products/products/{product_id}`        | Получение товара по ID                     |
| DELETE | `/products/products/{product_id}`        | Удалить конкретный элемент БД              |
| PUT    | `/products/products/{product_id}/changes`| Изменить конкретный элемент БД             |
| PUT    | `/products/products/export`              | Экспортировать БД в формате JSON           |

## Интеграция с Google Sheets

- Каталог ведётся в Google Таблицах.
- Сервисный аккаунт Google получает доступ к таблице.
- Через `gspread` данные считываются, конвертируются в JSON и загружаются в БД.
- Это позволяет:
  - редактировать каталог прямо в Google Sheets;
  - быстро обновлять тестовые/демо-данные для проекта.

(В репозитории можно добавить отдельный скрипт, например `load_from_sheets.py`, который:
1) авторизуется в Google API,
2) читает лист,
3) маппит строки в модели,
4) сохраняет их в БД.)

## Быстрый старт

1. Клонировать репозиторий и установить зависимости:
git clone <URL_репозитория>
cd catalog-api
pip install -r requirements.txt

2. Настроить доступ к Google Sheets:
- создать сервисный аккаунт в Google Cloud;
- скачать JSON с ключами;
- выдать этому аккаунту доступ к нужной таблице;
- прописать путь к credentials и ID таблицы в `.env` или settings.
- Более подробная и понятная инструкция по ссылке: https://habr.com/ru/articles/825404/?ysclid=mi69pc08dq525108574

3. (Опционально) Загрузить данные из Google Sheets в БД:
python load_from_sheets.py

4. Запустить приложение:
uvicorn main:app --reload

5. Открыть документацию:
- Swagger UI: http://127.0.0.1:8000/docs
- ReDoc: http://127.0.0.1:8000/redoc

## Примеры запросов
GET /products/products

POST /products/products
Content-Type: application/json

{
"brand": "Example",
"aroma": "Vanilla",
"weight": 100,
"price": 199.9,
"supplier": "Demo Supplier"
}
