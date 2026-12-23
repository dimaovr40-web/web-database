# 1. Web + Database

Flask вебсервіс працює разом із PostgreSQL. Ендпоінт `GET /users` повертає користувачів із бази даних.

## Структура

- `app/app.py` — Flask API та ініціалізація таблиці.
- `Dockerfile` — образ вебсервісу.
- `docker-compose.yml` — два сервіси, bridge-мережа, healthcheck і volume.
- `.env.example` — змінні конфігурації БД.

## Запуск

```bash
cp .env.example .env
docker compose up --build -d
```

У Windows PowerShell можна скопіювати файл командою `Copy-Item .env.example .env`.

Перевірка API:

```bash
curl http://localhost:5000/users
```

Перевірка стану та логів:

```bash
docker compose ps
docker compose logs -f web
docker compose logs db
```

Зупинка:

```bash
docker compose down
```

Дані PostgreSQL зберігаються у named volume `postgres_data`. Щоб видалити також дані БД, використайте `docker compose down -v`.

## Налаштування

Параметри БД передаються через environment-змінні. Перед реальною експлуатацією змініть пароль у `.env`.
