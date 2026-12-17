# Blog

Django-блог с публичным чтением и редактированием публикаций только автором.

## Возможности

- главная страница со всеми публикациями;
- новые публикации выводятся первыми;
- отдельная страница публикации;
- регистрация, вход и POST-выход;
- создание публикаций авторизованными пользователями;
- редактирование только собственных публикаций;
- административный интерфейс с поиском и фильтрами;
- автоматические тесты основных сценариев.

## Локальный запуск

```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
python manage.py migrate
python manage.py runserver
```

## Проверки

```bash
python manage.py check
python manage.py test
```

## Docker

```bash
cp .env.example .env
docker compose up -d --build
docker compose exec web python manage.py createsuperuser
```

Production domain: not assigned yet.
