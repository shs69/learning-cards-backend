# Learning Cards PDF Backend

Backend для генерации учебных карточек из PDF-файлов с использованием LLM.

## 📋 Описание

Сервис позволяет:
- Загружать PDF-файлы с учебными материалами
- Автоматически генерировать карточки для обучения (вопрос-ответ) с помощью LLM
- Управлять коллекцией карточек (создание, просмотр, удаление)
- Регистрация и аутентификация пользователей через JWT

## 🛠 Технологии

- **FastAPI** — веб-фреймворк
- **SQLModel** — ORM (SQLAlchemy + Pydantic)
- **PostgreSQL** — база данных
- **PyMuPDF** — извлечение текста из PDF
- **HTTPX** — асинхронные HTTP-запросы к LLM
- **Alembic** — миграции БД
- **PyJWT** — JWT-токены
- **pwdlib** — хеширование паролей (Argon2)

## 🚀 Быстрый старт

### Требования

- Python 3.14+
- PostgreSQL
- [uv](https://docs.astral.sh/uv/) — менеджер пакетов
- Запущенный llama-server (или совместимый LLM API)

### Установка

```bash
# Клонируйте репозиторий
git clone <repository-url>
cd learning-cards-pdf-backend

# Установите зависимости
uv sync

# Скопируйте .env.example в .env
cp .env.example .env

# Отредактируйте .env с вашими настройками
```

### Настройка окружения (.env)

```env
# Безопасность
SECRET_KEY=your-secret-key-here
ACCESS_TOKEN_EXPIRE_MINUTES=15
REFRESH_TOKEN_EXPIRE_MINUTES=4320

# Окружение
ENVIRONMENT=local

# PostgreSQL
POSTGRES_SERVER=localhost
POSTGRES_PORT=5432
POSTGRES_USER=postgres
POSTGRES_PASSWORD=your-password
POSTGRES_DB=learning_cards

# CORS (опционально)
BACKEND_CORS_ORIGINS=["http://localhost:3000"]
```

### База данных

```bash
# Применить миграции
uv run alembic upgrade head

# Создать новую миграцию (после изменений моделей)
uv run alembic revision --autogenerate -m "Описание изменений"
```

### Запуск сервера

```bash
# Development (с авто-перезагрузкой)
uv run uvicorn app.main:app --reload

# Production
uv run uvicorn app.main:app --host 0.0.0.0 --port 8000
```

## 📡 API Endpoints

### Аутентификация (`/api/v1/auth`)

| Метод | Эндпоинт | Описание |
|-------|----------|----------|
| POST | `/register` | Регистрация нового пользователя |
| GET | `/login` | Авторизация (OAuth2 form) |
| POST | `/refresh` | Обновление access токена |
| DELETE | `/logout` | Выход из профиля |
| GET | `/me` | Проверка токена (текущий пользователь) |

### Карточки (`/api/v1/cards`)

| Метод | Эндпоинт | Описание |
|-------|----------|----------|
| GET | `/all` | Получить все карточки пользователя |
| POST | `/create` | Создать карточку из PDF (LLM в фоне) |
| GET | `/{card_id}` | Получить карточку по ID |
| PUT | `/{card_id}` | Обновить карточку |
| DELETE | `/{card_id}` | Удалить карточку |

## 📚 Примеры использования

### Регистрация и авторизация

```bash
# Регистрация
curl -X POST http://localhost:8000/api/v1/auth/register \
  -H "Content-Type: application/json" \
  -d '{"email": "user@example.com", "password": "securepass123", "full_name": "John Doe"}'

# Логин (получение токена)
curl -X GET "http://localhost:8000/api/v1/auth/login?username=user@example.com&password=securepass123"
```

### Создание карточки из PDF

```bash
# Загрузка PDF и генерация карточек
curl -X POST http://localhost:8000/api/v1/cards/create \
  -H "Authorization: Bearer YOUR_ACCESS_TOKEN" \
  -F "file=@/path/to/your/lecture.pdf"
```

### Получение всех карточек

```bash
curl -X GET http://localhost:8000/api/v1/cards/all \
  -H "Authorization: Bearer YOUR_ACCESS_TOKEN"
```

### Удаление карточки

```bash
curl -X DELETE "http://localhost:8000/api/v1/cards/{card_id}" \
  -H "Authorization: Bearer YOUR_ACCESS_TOKEN"
```

## 🏗 Архитектура

```
app/
├── api/              # API слой (endpoints, dependencies)
├── core/             # Ядро (config, security, middleware)
├── models/           # SQLModel модели (БД схемы)
├── repositories/     # Слой доступа к данным (CRUD)
├── services/         # Бизнес-логика (LLM, PDF, оркестрация)
└── main.py           # Точка входа
```

### Трёхслойная архитектура

1. **API Layer** (`api/v1/endpoints/`) — HTTP запросы, валидация, зависимости
2. **Service Layer** (`services/`) — бизнес-логика, вызов LLM, парсинг PDF
3. **Repository Layer** (`repositories/`) — прямой доступ к БД (CRUD операции)

## 🔧 LLM Integration

Сервис использует llama-server (OpenAI-compatible API) для генерации карточек.

```bash
# Запустите llama-server
./llama-server -m your-model.gguf --port 8080

# API endpoint: http://127.0.0.1:8080/v1/chat/completions
```

## 🧪 Разработка

```bash
# Запуск mypy (проверка типов)
uv run mypy app/

# Форматирование кода (Black)
uv run black app/

# Запуск тестов (когда будут добавлены)
uv run pytest
```

## 📝 Миграции

```bash
# Создать миграцию
uv run alembic revision --autogenerate -m "Описание"

# Применить все миграции
uv run alembic upgrade head

# Откатить последнюю миграцию
uv run alembic downgrade -1

# Проверить статус миграций
uv run alembic current
```

## ⚙️ Конфигурация

| Переменная | По умолчанию | Описание |
|------------|--------------|----------|
| `SECRET_KEY` | auto | Ключ для JWT |
| `ACCESS_TOKEN_EXPIRE_MINUTES` | 15 | Время жизни access токена |
| `REFRESH_TOKEN_EXPIRE_MINUTES` | 4320 | Время жизни refresh токена (3 дня) |
| `ENVIRONMENT` | local | local/staging/production |
| `POSTGRES_SERVER` | - | Хост PostgreSQL |
| `POSTGRES_PORT` | 5432 | Порт PostgreSQL |
| `POSTGRES_USER` | - | Пользователь PostgreSQL |
| `POSTGRES_PASSWORD` | - | Пароль PostgreSQL |
| `POSTGRES_DB` | - | Имя базы данных |

## 📄 Лицензия

MIT
