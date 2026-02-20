# Система аутентификации и авторизации

Backend-приложение с собственной системой аутентификации (JWT) и авторизации (RBAC - Role-Based Access Control).

## Технологии

- Python 3.10+
- Django 5.x
- Django REST Framework
- PostgreSQL
- JWT (PyJWT)
- bcrypt

## Установка и запуск

### 1. Клонирование и настройка окружения

```bash
# Создание виртуального окружения
python -m venv venv
source venv/bin/activate  # Linux/macOS
# или
venv\Scripts\activate  # Windows

# Установка зависимостей
pip install -r requirements.txt
```

### 2. Настройка базы данных

Создайте базу данных PostgreSQL:

```sql
CREATE DATABASE auth_system;
```

Скопируйте `.env.example` в `.env` и настройте параметры подключения:

```bash
cp .env.example .env
```

### 3. Миграции и начальные данные

```bash
# Применение миграций
python manage.py makemigrations
python manage.py migrate

# Загрузка фикстур (роли, бизнес-элементы, правила доступа)
python manage.py loaddata fixtures/initial_data.json

# Создание тестовых пользователей
python manage.py seed_users
```

### 4. Запуск сервера

```bash
python manage.py runserver
```

## Схема системы разграничения прав доступа

### Концепция RBAC (Role-Based Access Control)

Система использует ролевую модель доступа, где права определяются через связь:
**Пользователь → Роль → Правила доступа → Бизнес-элемент**

### Структура базы данных

```
┌─────────────┐     ┌─────────────────┐     ┌──────────────────┐
│    users    │     │ access_roles_   │     │ business_        │
│             │     │     rules       │     │   elements       │
├─────────────┤     ├─────────────────┤     ├──────────────────┤
│ id          │     │ id              │     │ id               │
│ email       │     │ role_id ────────┼──┐  │ code             │
│ password    │     │ element_id ─────┼──┼──│ name             │
│ first_name  │     │ read_permission │  │  │ description      │
│ last_name   │     │ read_all_perm   │  │  └──────────────────┘
│ patronymic  │     │ create_perm     │  │
│ role_id ────┼──┐  │ update_perm     │  │  ┌─────────────┐
│ is_active   │  │  │ update_all_perm │  └──│   roles     │
│ created_at  │  │  │ delete_perm     │     ├─────────────┤
│ updated_at  │  │  │ delete_all_perm │     │ id          │
└─────────────┘  │  └─────────────────┘     │ name        │
                 │                          │ description │
                 └──────────────────────────└─────────────┘
```

### Типы разрешений

| Разрешение | Описание |
|------------|----------|
| `read_permission` | Чтение своих объектов (где owner_id = user.id) |
| `read_all_permission` | Чтение всех объектов |
| `create_permission` | Создание новых объектов |
| `update_permission` | Редактирование своих объектов |
| `update_all_permission` | Редактирование всех объектов |
| `delete_permission` | Удаление своих объектов |
| `delete_all_permission` | Удаление всех объектов |

### Предустановленные роли

| Роль | Описание | Права |
|------|----------|-------|
| `admin` | Администратор | Полный доступ ко всем ресурсам |
| `manager` | Менеджер | Управление товарами, заказами; чтение пользователей |
| `user` | Пользователь | Работа со своими объектами |
| `guest` | Гость | Только чтение публичных данных (товары, магазины) |

### Бизнес-элементы

- `users` - Пользователи системы
- `products` - Товары
- `orders` - Заказы
- `shops` - Магазины
- `access_rules` - Правила доступа

## API Endpoints

### Аутентификация

| Метод | URL | Описание |
|-------|-----|----------|
| POST | `/api/auth/register/` | Регистрация пользователя |
| POST | `/api/auth/login/` | Вход в систему |
| POST | `/api/auth/logout/` | Выход из системы |
| POST | `/api/auth/refresh/` | Обновление access токена |

### Профиль пользователя

| Метод | URL | Описание |
|-------|-----|----------|
| GET | `/api/users/me/` | Получение профиля |
| PUT | `/api/users/me/` | Обновление профиля |
| DELETE | `/api/users/me/` | Мягкое удаление аккаунта |

### Администрирование (только admin)

| Метод | URL | Описание |
|-------|-----|----------|
| GET/POST | `/api/admin/roles/` | Список/создание ролей |
| GET/PUT/DELETE | `/api/admin/roles/{id}/` | Управление ролью |
| GET | `/api/admin/elements/` | Список бизнес-элементов |
| GET/POST | `/api/admin/rules/` | Список/создание правил |
| GET/PUT/DELETE | `/api/admin/rules/{id}/` | Управление правилом |
| GET | `/api/admin/users/` | Список пользователей |

### Mock бизнес-объекты

| Метод | URL | Описание |
|-------|-----|----------|
| GET/POST | `/api/products/` | Товары |
| GET/PUT/DELETE | `/api/products/{id}/` | Управление товаром |
| GET/POST | `/api/orders/` | Заказы |
| GET/PUT/DELETE | `/api/orders/{id}/` | Управление заказом |
| GET/POST | `/api/shops/` | Магазины |
| GET/PUT/DELETE | `/api/shops/{id}/` | Управление магазином |

## Примеры использования

### Регистрация

```bash
curl -X POST http://localhost:8000/api/auth/register/ \
  -H "Content-Type: application/json" \
  -d '{
    "email": "newuser@example.com",
    "password": "password123",
    "password_confirm": "password123",
    "first_name": "Иван",
    "last_name": "Иванов",
    "patronymic": "Иванович"
  }'
```

### Вход в систему

```bash
curl -X POST http://localhost:8000/api/auth/login/ \
  -H "Content-Type: application/json" \
  -d '{
    "email": "admin@example.com",
    "password": "admin123"
  }'
```

Ответ:
```json
{
  "user": {
    "id": 1,
    "email": "admin@example.com",
    "first_name": "Админ",
    "last_name": "Админов",
    "role_name": "admin"
  },
  "tokens": {
    "access_token": "eyJ...",
    "refresh_token": "eyJ..."
  }
}
```

### Авторизованный запрос

```bash
curl -X GET http://localhost:8000/api/products/ \
  -H "Authorization: Bearer <access_token>"
```

### Обновление токена

```bash
curl -X POST http://localhost:8000/api/auth/refresh/ \
  -H "Content-Type: application/json" \
  -d '{
    "refresh_token": "<refresh_token>"
  }'
```

## Коды ответов

| Код | Описание |
|-----|----------|
| 200 | Успешный запрос |
| 201 | Ресурс создан |
| 400 | Ошибка валидации |
| 401 | Не авторизован (пользователь не определен) |
| 403 | Доступ запрещен (нет прав на ресурс) |
| 404 | Ресурс не найден |

## Тестовые пользователи

| Email | Пароль | Роль |
|-------|--------|------|
| admin@example.com | admin123 | admin |
| manager@example.com | manager123 | manager |
| user@example.com | user123 | user |
| guest@example.com | guest123 | guest |

## Особенности реализации

### Аутентификация (JWT)

- Access token: срок жизни 60 минут
- Refresh token: срок жизни 7 дней
- Токен передается в заголовке: `Authorization: Bearer <token>`
- Пароли хешируются с помощью bcrypt

### Мягкое удаление

При удалении аккаунта (`DELETE /api/users/me/`):
- Поле `is_active` устанавливается в `False`
- Пользователь автоматически разлогинивается
- Повторный вход невозможен
- Данные сохраняются в БД

### Middleware

`JWTAuthenticationMiddleware` - обрабатывает каждый запрос:
1. Извлекает токен из заголовка Authorization
2. Валидирует токен
3. Загружает пользователя из БД
4. Устанавливает `request.user`

### Система прав

`RBACPermission` - проверяет права доступа:
1. Определяет действие по HTTP методу (GET→read, POST→create, etc.)
2. Находит правило для роли пользователя и бизнес-элемента
3. Проверяет соответствующее разрешение
4. Для объектных разрешений учитывает владельца (owner_id)
