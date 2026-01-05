# My FastAPI Project

Репозиторий содержит два микросервиса на FastAPI: ToDo-сервис для управления задачами и сервис сокращения URL.

## Описание сервисов

### ToDo-сервис

Сервис для управления задачами (todo_app) с полным CRUD функционалом:
- Создание задач с полями: title, description, completed
- Получение списка всех задач
- Получение задачи по ID
- Обновление задачи
- Удаление задачи

**Технологии:**
- FastAPI
- SQLite (база данных хранится в `/app/data/todo.db`)
- Pydantic для валидации данных

**Эндпоинты:**
- `POST /items` - создать задачу
- `GET /items` - получить список всех задач
- `GET /items/{item_id}` - получить задачу по ID
- `PUT /items/{item_id}` - обновить задачу
- `DELETE /items/{item_id}` - удалить задачу

### Сервис сокращения URL

Сервис для создания коротких ссылок (shorturl_app):
- Создание коротких ссылок из полных URL
- Редирект на полный URL по короткому ID
- Получение статистики по короткой ссылке

**Технологии:**
- FastAPI
- SQLite (база данных хранится в `/app/data/shorturl.db`)
- Генерация уникальных 8-символьных ID

**Эндпоинты:**
- `POST /shorten` - создать короткую ссылку
- `GET /{short_id}` - редирект на полный URL
- `GET /stats/{short_id}` - получить статистику по короткой ссылке

## Запуск локально

### ToDo-сервис

1. Перейдите в директорию сервиса:
```bash
cd todo_app
```

2. Установите зависимости:
```bash
pip install -r requirements.txt
```

3. Запустите сервер:
```bash
uvicorn main:app --host 0.0.0.0 --port 8000
```

Документация API будет доступна по адресу: http://localhost:8000/docs

### Сервис сокращения URL

1. Перейдите в директорию сервиса:
```bash
cd shorturl_app
```

2. Установите зависимости:
```bash
pip install -r requirements.txt
```

3. Запустите сервер:
```bash
uvicorn main:app --host 0.0.0.0 --port 8001
```

Документация API будет доступна по адресу: http://localhost:8001/docs

## Запуск через Docker

### Сборка образов

**ToDo-сервис:**
```bash
docker build -t todo-app ./todo_app
```

**Сервис сокращения URL:**
```bash
docker build -t shorturl-app ./shorturl_app
```

### Запуск контейнеров

**ToDo-сервис:**
```bash
docker run -d \
  --name todo-service \
  -p 8000:80 \
  -v todo-data:/app/data \
  todo-app
```

**Сервис сокращения URL:**
```bash
docker run -d \
  --name shorturl-service \
  -p 8001:80 \
  -v shorturl-data:/app/data \
  shorturl-app
```

### Остановка контейнеров

```bash
docker stop todo-service shorturl-service
```

### Удаление контейнеров

```bash
docker rm todo-service shorturl-service
```

## Публикация в Docker Hub

### Сборка образов

Для публикации образов в Docker Hub необходимо собрать их с тегами, включающими ваш username:

**ToDo-сервис:**
```bash
docker build -t <dockerhub_username>/todo-app:latest ./todo_app
```

**Сервис сокращения URL:**
```bash
docker build -t <dockerhub_username>/shorturl-app:latest ./shorturl_app
```

### Авторизация в Docker Hub

Перед публикацией необходимо войти в Docker Hub:

```bash
docker login
```

Введите ваш username и password от Docker Hub.

### Публикация образов

После успешной авторизации опубликуйте образы:

**ToDo-сервис:**
```bash
docker push <dockerhub_username>/todo-app:latest
```

**Сервис сокращения URL:**
```bash
docker push <dockerhub_username>/shorturl-app:latest
```

### Запуск контейнеров из Docker Hub

После публикации образы можно запускать на любой машине без локальной сборки:

**ToDo-сервис:**
```bash
docker run -d \
  --name todo-service \
  -p 8000:80 \
  -v todo-data:/app/data \
  <dockerhub_username>/todo-app:latest
```

**Сервис сокращения URL:**
```bash
docker run -d \
  --name shorturl-service \
  -p 8001:80 \
  -v shorturl-data:/app/data \
  <dockerhub_username>/shorturl-app:latest
```

## Доступ к сервисам

После запуска сервисы будут доступны по следующим адресам:

- **ToDo-сервис:**
  - API: http://localhost:8000
  - Документация: http://localhost:8000/docs

- **Сервис сокращения URL:**
  - API: http://localhost:8001
  - Документация: http://localhost:8001/docs

## Структура проекта

```
my-fastapi-project/
├── todo_app/
│   ├── main.py              # Код ToDo-сервиса
│   ├── requirements.txt     # Зависимости
│   └── Dockerfile           # Docker-образ
├── shorturl_app/
│   ├── main.py              # Код сервиса сокращения URL
│   ├── requirements.txt     # Зависимости
│   └── Dockerfile           # Docker-образ
└── README.md                # Документация
```

## Примечания

- Базы данных SQLite создаются автоматически при первом запуске сервисов
- При использовании Docker данные сохраняются в именованных томах (`todo-data` и `shorturl-data`)
- Для локального запуска убедитесь, что директории `/app/data` существуют или будут созданы автоматически

