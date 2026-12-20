# Чат-бот поддержки: backend

Учебный проект: FastAPI, SQLAlchemy, SQLite, Alembic и JWT. Сервер хранит пользователей, их сессии и сообщения. Бот отвечает по ключевым словам. API документирован на /docs.

## Запуск в PowerShell

В папке проекта выполните:

```powershell
python -m venv .venv
.\.venv\Scripts\python -m pip install -r requirements.txt
$env:SECRET_KEY = "замените-это-на-свой-случайный-ключ-не-короче-32-символов"
.\.venv\Scripts\python -m alembic upgrade head
.\.venv\Scripts\python -m uvicorn app.main:app --reload
```

Откройте http://127.0.0.1:8000/ для веб-чата или http://127.0.0.1:8000/docs для документации API. SECRET_KEY нужно задать отдельно в каждой новой консоли; используйте случайное значение и не публикуйте его. Для другой БД можно задать DATABASE_URL.

## Пример работы

1. POST /auth/register с JSON {"username":"student", "password":"password123"}.
2. POST /auth/login с теми же данными вернёт access_token.
3. Нажмите Authorize и введите токен; затем POST /chat/session создаст сессию.
4. POST /chat/message с JSON {"session_id":1,"text":"Как работает доставка?"} вернёт ответ и сохранит оба сообщения.
5. GET /chat/history/1 вернёт историю собственной сессии. Чужие сессии недоступны.

Проверка: .\.venv\Scripts\python -m pytest -q. Тесты используют временную базу и не затрагивают рабочую.
