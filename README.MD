Wallet API

Функционал
Изменение баланса кошелька
POST /api/v1/wallets/{wallet_uuid}/operation

Пример запроса:

JSON

{
  "operation_type": "DEPOSIT",
  "amount": 1000
}
или

JSON

{
  "operation_type": "WITHDRAW",
  "amount": 500
}
Пример ответа:

JSON

{
  "message": "Кошелек пополнен"
}
или

JSON

{
  "message": "Средства списаны"
}
Получение баланса кошелька
GET /api/v1/wallets/{wallet_uuid}

Пример ответа:

JSON

{
  "wallet_uuid": "550e8400-e29b-41d4-a716-446655440000",
  "balance": 500
}
Технологии
FastAPI
PostgreSQL
SQLAlchemy 2.0 Async
Alembic
Docker
Docker Compose
Pytest
HTTPX
Структура проекта
text

app/
├── core/          # настройки и подключение к БД
├── models/        # SQLAlchemy модели
├── repositories/  # слой работы с БД
├── routers/       # API endpoints
├── schemas/       # Pydantic схемы
├── services/      # бизнес-логика
└── main.py

alembic/           # миграции базы данных
tests/             # тесты
Запуск проекта
1. Клонировать репозиторий
Bash

git clone <ссылка_на_репозиторий>
cd wallet
2. Запустить проект
Bash

docker compose up --build
После запуска приложение будет доступно по адресам:

API: http://localhost:8000
Swagger UI: http://localhost:8000/docs
Миграции
Миграции базы данных применяются автоматически при старте контейнера приложения:

Bash

alembic upgrade head
Запуск тестов
1. Поднять тестовую базу данных
Bash

docker compose up -d test_db
2. Применить миграции к тестовой базе
PowerShell:

PowerShell

$env:DATABASE_URL="postgresql+asyncpg://wallet_user:wallet_pass@localhost:5433/wallet_test_db"
alembic upgrade head
Linux / macOS:

Bash

DATABASE_URL=postgresql+asyncpg://wallet_user:wallet_pass@localhost:5433/wallet_test_db alembic upgrade head
3. Запустить тесты
Bash

pytest -v
Особенности реализации
Конкурентная обработка запросов
Для корректной обработки параллельных запросов на изменение баланса одного и того же кошелька используются:

транзакции SQLAlchemy
блокировка строки через SELECT ... FOR UPDATE
безопасное создание кошелька через PostgreSQL INSERT ... ON CONFLICT DO NOTHING
Это позволяет корректно обрабатывать:

параллельные пополнения
параллельные списания
одновременное создание одного и того же кошелька
Валидация
amount должен быть больше 0
operation_type принимает только:
DEPOSIT
WITHDRAW
wallet_uuid валидируется как UUID
Примеры запросов
Пополнение кошелька
Bash

curl -X POST "http://localhost:8000/api/v1/wallets/550e8400-e29b-41d4-a716-446655440000/operation" \
-H "Content-Type: application/json" \
-d '{"operation_type":"DEPOSIT","amount":1000}'
Списание средств
Bash

curl -X POST "http://localhost:8000/api/v1/wallets/550e8400-e29b-41d4-a716-446655440000/operation" \
-H "Content-Type: application/json" \
-d '{"operation_type":"WITHDRAW","amount":500}'
Получение баланса
Bash

curl "http://localhost:8000/api/v1/wallets/550e8400-e29b-41d4-a716-446655440000"
Примечание
Для локального запуска и тестов используются разные настройки подключения к базе данных:

основная БД — внутри Docker Compose
тестовая БД — отдельный контейнер test_db