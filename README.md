# Twitter Clone Backend

Итоговый проект курса **Python Advanced**: backend сервиса микроблогов с готовым frontend-интерфейсом.

## Описание проекта

Проект представляет собой backend сервиса микроблогов, реализованный в рамках итогового проекта курса Python Advanced.

Пользователи могут создавать твиты, удалять свои твиты, подписываться на других пользователей, отписываться, ставить лайки, убирать лайки, загружать изображения и получать ленту твитов пользователей, на которых они подписаны.

Регистрация и полноценная авторизация не реализуются по условиям технического задания. Пользователь определяется по HTTP-заголовку `api-key`.

## Стек технологий

- Python
- FastAPI
- PostgreSQL
- SQLAlchemy Async
- Asyncpg
- Docker
- Docker Compose
- Pytest
- HTTPX
- Ruff

## Возможности

- Авторизация пользователя по `api-key`.
- Получение профиля текущего пользователя.
- Получение профиля пользователя по ID.
- Подписка на пользователя.
- Отписка от пользователя.
- Создание твита.
- Удаление своего твита.
- Получение ленты твитов.
- Добавление лайка к твиту.
- Удаление лайка с твита.
- Загрузка медиафайлов.
- Прикрепление медиафайлов к твиту.
- Раздача frontend-интерфейса.
- Swagger-документация.
- Единый формат ошибок API.

## Структура проекта

```text
twitter-clone/
├── app/
│   ├── api/
│   │   ├── medias.py
│   │   ├── tweets.py
│   │   └── users.py
│   ├── models/
│   │   ├── follow.py
│   │   ├── like.py
│   │   ├── media.py
│   │   ├── tweet.py
│   │   └── user.py
│   ├── schemas/
│   │   └── tweet.py
│   ├── database.py
│   ├── dependencies.py
│   ├── exceptions.py
│   └── main.py
├── static/
├── tests/
├── docker-compose.yml
├── Dockerfile
├── requirements.txt
└── README.md
```

## Запуск проекта

Перед запуском должен быть установлен и запущен Docker Desktop.

В корне проекта выполните:

```bash
docker compose up --build
```

После запуска frontend будет доступен по адресу:

```text
http://127.0.0.1:8010
```

Swagger-документация API:

```text
http://127.0.0.1:8010/docs
```

Healthcheck:

```text
http://127.0.0.1:8010/health
```

## Демо-пользователи

При первом запуске приложения автоматически создаются два пользователя:

| Имя | api-key |
|---|---|
| Александр | test |
| Иван | ivan |

Ключ пользователя можно указать во frontend-форме справа сверху.

## Основные endpoint'ы

### Пользователи

```text
GET    /api/users/me
GET    /api/users/{id}
POST   /api/users/{id}/follow
DELETE /api/users/{id}/follow
```

### Твиты

```text
GET    /api/tweets
POST   /api/tweets
DELETE /api/tweets/{id}
POST   /api/tweets/{id}/likes
DELETE /api/tweets/{id}/likes
```

### Медиа

```text
POST   /api/medias
```

## Примеры запросов

### Получить профиль текущего пользователя

```bash
curl -H "api-key: test" http://127.0.0.1:8010/api/users/me
```

### Создать твит

```bash
curl -X POST \
  -H "api-key: test" \
  -H "Content-Type: application/json" \
  -d '{"tweet_data":"Привет, Twitter Clone!","tweet_media_ids":[]}' \
  http://127.0.0.1:8010/api/tweets
```

### Получить ленту твитов

```bash
curl -H "api-key: test" http://127.0.0.1:8010/api/tweets
```

### Подписаться на пользователя

```bash
curl -X POST \
  -H "api-key: test" \
  http://127.0.0.1:8010/api/users/2/follow
```

### Поставить лайк

```bash
curl -X POST \
  -H "api-key: test" \
  http://127.0.0.1:8010/api/tweets/1/likes
```

## Формат успешного ответа

```json
{
  "result": true
}
```

Пример ответа при создании твита:

```json
{
  "result": true,
  "tweet_id": 1
}
```

## Формат ошибки

```json
{
  "result": false,
  "error_type": "NotFound",
  "error_message": "User not found"
}
```

## Работа с медиа

Загрузка изображения выполняется через multipart/form-data:

```bash
curl -X POST \
  -H "api-key: test" \
  -F "file=@image.jpg" \
  http://127.0.0.1:8010/api/medias
```

Пример ответа:

```json
{
  "result": true,
  "media_id": 1
}
```

После этого `media_id` можно передать при создании твита:

```json
{
  "tweet_data": "Твит с картинкой",
  "tweet_media_ids": [1]
}
```

## Тестирование

Перед запуском тестов приложение должно быть запущено:

```bash
docker compose up --build
```

В отдельном терминале выполните:

```bash
pytest
```

Текущие тесты проверяют:

- получение текущего пользователя;
- получение пользователя по ID;
- ошибку при неверном `api-key`;
- создание твита;
- получение ленты твитов.

## Особенности реализации

- Приложение использует асинхронную работу с PostgreSQL через SQLAlchemy Async и asyncpg.
- Данные PostgreSQL сохраняются между перезапусками через Docker volume.
- Медиафайлы сохраняются в Docker volume `media_data`.
- Frontend раздаётся самим FastAPI-приложением.
- Порт приложения на хосте изменён на `8010`, чтобы не конфликтовать с Docker Desktop и другими приложениями.
- В приложении используется единый формат ошибок API.
- Swagger-документация доступна сразу после запуска приложения.

## Примечание по frontend

Frontend взят из материалов итогового проекта.

Часть пунктов меню интерфейса является декоративной и не требует отдельной backend-реализации по техническому заданию. Например:

- уведомления;
- сообщения;
- закладки;
- списки;
- тренды;
- обзор.

Обязательные по ТЗ функции реализованы на стороне backend.
