# ShopSupport — чат-бот поддержки (FastAPI)

Итоговый проект курса «Продвинутый Python».

## Установка и запуск
1. `python -m venv .venv` → активируйте (`source .venv/bin/activate` / `.venv\Scripts\activate`)
2. `pip install -r requirements.txt`
3. `alembic upgrade head` — создание базы
4. `uvicorn app.main:app --reload` — сервер на http://127.0.0.1:8000
5. Swagger UI: http://127.0.0.1:8000/docs

## Примеры запросов
### Регистрация
curl -X POST http://127.0.0.1:8000/auth/register -H "Content-Type: application/json" -d '{"email":"user@test.ru","password":"password123"}'
### Вход (получить JWT)
curl -X POST http://127.0.0.1:8000/auth/login -H "Content-Type: application/json" -d '{"email":"user@test.ru","password":"password123"}'
### Создать сессию
curl -X POST http://127.0.0.1:8000/chat/session -H "Authorization: Bearer <TOKEN>"
### Отправить сообщение
curl -X POST "http://127.0.0.1:8000/chat/message?session_id=1" -H "Authorization: Bearer <TOKEN>" -H "Content-Type: application/json" -d '{"text":"где мой заказ?"}'
### История
curl http://127.0.0.1:8000/chat/history/1 -H "Authorization: Bearer <TOKEN>"

## Тесты
pytest -v
