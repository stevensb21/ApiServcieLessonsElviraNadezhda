# API Service - Управление водительскими правами

Образовательный проект для обучения работе с HTTP методами: GET, POST, PUT, DELETE.

## Описание проекта

Система управления базой данных водительских прав с веб-интерфейсом. Проект демонстрирует:
- REST API на Python Flask
- CRUD операции (Create, Read, Update, Delete)
- Веб-интерфейс на Vue.js 3
- База данных SQLite

## Структура базы данных

Таблица `driving_licenses` содержит следующие поля:
- `id` - уникальный идентификатор (INTEGER PRIMARY KEY)
- `full_name` - ФИО владельца (TEXT, обязательное)
- `birth_date` - дата рождения (TEXT, обязательное)
- `categories` - категории водительских прав (TEXT, обязательное, например: "A, B, C")
- `issue_date` - дата выдачи прав (TEXT, опциональное)
- `license_number` - номер водительского удостоверения (TEXT, опциональное)

## API Endpoints

### GET /api/licenses
Получить список всех водительских прав.

**Ответ:**
```json
{
  "data": [
    {
      "id": 1,
      "full_name": "Иванов Иван Иванович",
      "birth_date": "1990-05-15",
      "categories": "B, C",
      "issue_date": "2015-06-20",
      "license_number": "1234567890"
    }
  ]
}
```

### GET /api/licenses/:id
Получить одно водительское удостоверение по ID.

**Пример:** `GET /api/licenses/1`

### POST /api/licenses
Создать новое водительское удостоверение.

**Тело запроса:**
```json
{
  "fullName": "Иванов Иван Иванович",
  "birthDate": "1990-05-15",
  "categories": "B, C",
  "issueDate": "2015-06-20",
  "licenseNumber": "1234567890"
}
```

**Ответ:** `201 Created`
```json
{
  "message": "Водительское удостоверение создано",
  "id": 6
}
```

### PUT /api/licenses/:id
Обновить существующее водительское удостоверение.

**Пример:** `PUT /api/licenses/1`

**Тело запроса:** (то же что и в POST)

### DELETE /api/licenses/:id
Удалить водительское удостоверение.

**Пример:** `DELETE /api/licenses/1`

**Ответ:**
```json
{
  "message": "Водительское удостоверение удалено"
}
```

## Установка и запуск

### Требования
- Python 3.7+
- pip

### Шаг 1: Установка зависимостей

```bash
pip install -r requirements.txt
```

### Шаг 2: Запуск сервера

```bash
python app.py
```

Сервер запустится на `http://localhost:5000`

База данных `driving_licenses.db` создастся автоматически с тестовыми данными.

### Шаг 3: Открыть веб-интерфейс

Откройте файл `index.html` в браузере или используйте локальный веб-сервер:

```bash
# Python 3
python -m http.server 8080

# Затем откройте http://localhost:8080/index.html
```

## Тестирование API

Проект включает автоматизированные тесты для проверки всех API endpoints.

### Запуск тестов

1. Убедитесь, что сервер запущен:
   ```bash
   python app.py
   ```

2. В отдельном терминале запустите тесты:
   ```bash
   python test_api.py
   ```

3. Тесты автоматически проверят все endpoints:
   - ✅ GET /api/licenses - получение всех записей
   - ✅ GET /api/licenses/:id - получение записи по ID
   - ✅ POST /api/licenses - создание новой записи
   - ✅ POST /api/licenses - валидация данных
   - ✅ PUT /api/licenses/:id - обновление записи
   - ✅ PUT /api/licenses/:id - обработка несуществующей записи
   - ✅ DELETE /api/licenses/:id - удаление записи
   - ✅ DELETE /api/licenses/:id - обработка несуществующей записи

### Простая диагностика

Для диагностики проблем с API используйте простой тестовый скрипт:

```bash
python test_simple.py
```

Он покажет детальную информацию о подключении к серверу и работе API.

### Примечания

- Тесты автоматически отключают прокси для локальных запросов
- При первом запуске Flask в debug режиме может потребоваться несколько секунд для инициализации
- Тесты используют повторные попытки подключения для надежности

## Использование для обучения

### Примеры curl запросов

**Получить все записи:**
```bash
curl http://localhost:5000/api/licenses
```

**Получить запись по ID:**
```bash
curl http://localhost:5000/api/licenses/1
```

**Создать новую запись (POST):**
```bash
curl -X POST http://localhost:5000/api/licenses \
  -H "Content-Type: application/json" \
  -d '{
    "fullName": "Новый Водитель",
    "birthDate": "1995-01-01",
    "categories": "B",
    "issueDate": "2020-05-01",
    "licenseNumber": "9999999999"
  }'
```

**Обновить запись (PUT):**
```bash
curl -X PUT http://localhost:5000/api/licenses/1 \
  -H "Content-Type: application/json" \
  -d '{
    "fullName": "Обновленное Имя",
    "birthDate": "1990-05-15",
    "categories": "A, B, C",
    "issueDate": "2015-06-20",
    "licenseNumber": "1234567890"
  }'
```

**Удалить запись (DELETE):**
```bash
curl -X DELETE http://localhost:5000/api/licenses/1
```

## Технологии

- **Backend:** Python Flask
- **Frontend:** Vue.js 3 (CDN)
- **База данных:** SQLite3
- **CORS:** flask-cors

## Структура проекта

```
APIService/
├── app.py                   # Flask приложение с API endpoints
├── requirements.txt         # Python зависимости
├── index.html              # Vue.js веб-интерфейс
├── test_api.py             # Автоматизированные тесты API
├── test_simple.py          # Простой диагностический тест
├── driving_licenses.db     # SQLite база данных (создается автоматически)
├── README.md               # Документация
├── API_DOCUMENTATION.md    # Подробная документация API
└── API_PYTHON_EXAMPLES.md  # Примеры использования API на Python
```

## Особенности для обучения

1. **Простой код** - легко понять структуру API
2. **Все HTTP методы** - GET, POST, PUT, DELETE
3. **Веб-интерфейс** - наглядная работа с API
4. **Тестовые данные** - база предзаполнена примерами
5. **Обработка ошибок** - демонстрация правильной обработки
6. **Автоматизированные тесты** - готовые тесты для проверки API
7. **Диагностические инструменты** - простые скрипты для проверки работы
8. **Подробная документация** - два файла документации с примерами

## Лицензия

Образовательный проект.

