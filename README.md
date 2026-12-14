# Backend для клуба

Регистрация клиентов, продажа абонементов и отметка посещений.
Python 3.14, FastAPI, Pydantic, SQLAlchemy, SQLite.

## Запуск

```bash
python -m venv .venv
.venv\Scripts\activate`
pip install -r requirements.txt
uvicorn app.main:app --reload
```

Сваггер: http://127.0.0.1:8000/docs

База `club.db` и тарифы создаются при первом запуске.

## Примеры запросов

Зарегистрировать клиента: `POST /clients`

```json
{
  "name": "Иван Петров",
  "phone": "+79991234567"
}
```

Продать абонемент «8 занятий»: `POST /clients/{client_id}/memberships`, `client_id` = `1`

```json
{
  "plan_id": 2
}
```

Отметить посещение: `POST /clients/{client_id}/visits`, `client_id` = `1`, тело не нужно.

Посмотреть историю посещений: `GET /clients/{client_id}/visits`, `client_id` = `1`.

Найти по телефону: `GET /clients`, `phone` = `+79991234567`.


## Тесты

```bash
python -m pytest
```

Каждый тест работает со своей пустой временной базой, поэтому `club.db` не меняется, а тесты не зависят друг от друга.

| Тест | Что проверяет |
|---|---|
| `test_duplicate_phone_returns_409` | Клиент с тем же телефоном - 409|
| `test_visits_are_spent_and_then_rejected` | На абонементах с ограничением занятий каждое посещение списывает одно занятие. Девятое посещение возвращает 400 "Нет активного абонемента". |
| `test_unlimited_visits_are_not_spent` | У безлимита занятия не списываются, но все 10 посещений попадают в историю. |
| `test_second_active_membership_returns_409` | Пока есть активный абонемент, второй купить нельзя - 409. |
| `test_membership_expires` | В последний день срока посещение проходит, на следующий день возвращает 400. |