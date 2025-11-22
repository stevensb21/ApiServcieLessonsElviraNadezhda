# API Примеры на Python - Управление водительскими правами

Данная документация содержит примеры работы с API для управления водительскими правами с использованием библиотеки `requests` на Python.

## Установка библиотеки requests

```bash
pip install requests
```

## Базовый URL

```python
BASE_URL = "http://localhost:5000/api/licenses"
```

---

## 1. GET - Получение всех записей

### Пример 1: Получить список всех водительских прав

```python
import requests

BASE_URL = "http://localhost:5000/api/licenses"

# GET запрос для получения всех записей
response = requests.get(BASE_URL)

# Проверка статуса ответа
if response.status_code == 200:
    data = response.json()
    licenses = data['data']
    
    print(f"Найдено записей: {len(licenses)}")
    
    # Вывод всех записей
    for license in licenses:
        print(f"ID: {license['id']}")
        print(f"ФИО: {license['full_name']}")
        print(f"Дата рождения: {license['birth_date']}")
        print(f"Категории: {license['categories']}")
        print(f"Дата выдачи: {license['issue_date'] or 'Не указана'}")
        print(f"Номер прав: {license['license_number'] or 'Не указан'}")
        print("-" * 40)
else:
    print(f"Ошибка: {response.status_code}")
    print(response.json())
```

### Пример 2: Получить список с обработкой ошибок

```python
import requests

def get_all_licenses():
    """Получить все водительские права"""
    BASE_URL = "http://localhost:5000/api/licenses"
    
    try:
        response = requests.get(BASE_URL, timeout=5)
        response.raise_for_status()  # Вызовет исключение при ошибке
        
        data = response.json()
        return data['data']
    
    except requests.exceptions.RequestException as e:
        print(f"Ошибка запроса: {e}")
        return None
    except KeyError:
        print("Неверный формат ответа")
        return None

# Использование
licenses = get_all_licenses()
if licenses:
    for license in licenses:
        print(license['full_name'])
```

---

## 2. GET - Получение одной записи по ID

### Пример 1: Получить конкретное удостоверение

```python
import requests

BASE_URL = "http://localhost:5000/api/licenses"

def get_license_by_id(license_id):
    """Получить водительское удостоверение по ID"""
    url = f"{BASE_URL}/{license_id}"
    
    response = requests.get(url)
    
    if response.status_code == 200:
        data = response.json()
        license = data['data']
        print(f"Найдено удостоверение:")
        print(f"ФИО: {license['full_name']}")
        print(f"Категории: {license['categories']}")
        return license
    elif response.status_code == 404:
        print("Удостоверение не найдено")
        return None
    else:
        print(f"Ошибка: {response.status_code}")
        return None

# Использование
license = get_license_by_id(1)
```

### Пример 2: С проверкой существования

```python
import requests

def check_license_exists(license_id):
    """Проверить существование удостоверения"""
    BASE_URL = "http://localhost:5000/api/licenses"
    url = f"{BASE_URL}/{license_id}"
    
    response = requests.get(url)
    
    if response.status_code == 200:
        return True
    elif response.status_code == 404:
        return False
    else:
        raise Exception(f"Ошибка сервера: {response.status_code}")

# Использование
if check_license_exists(1):
    print("Удостоверение существует")
else:
    print("Удостоверение не найдено")
```

---

## 3. POST - Создание новой записи

### Пример 1: Создать новое водительское удостоверение

```python
import requests

BASE_URL = "http://localhost:5000/api/licenses"

# Данные для создания
new_license = {
    "fullName": "Смирнов Александр Викторович",
    "birthDate": "1993-08-12",
    "categories": "A, B, C",
    "issueDate": "2017-03-15",
    "licenseNumber": "7777777777"
}

# POST запрос
response = requests.post(BASE_URL, json=new_license)

if response.status_code == 201:
    result = response.json()
    print(f"Успешно создано! ID: {result['id']}")
    print(f"Сообщение: {result['message']}")
else:
    error = response.json()
    print(f"Ошибка: {error['error']}")
```

### Пример 2: Создание с минимальными данными

```python
import requests

def create_license_minimal(full_name, birth_date, categories):
    """Создать удостоверение с минимальными данными"""
    BASE_URL = "http://localhost:5000/api/licenses"
    
    data = {
        "fullName": full_name,
        "birthDate": birth_date,
        "categories": categories
        # issueDate и licenseNumber не обязательны
    }
    
    response = requests.post(BASE_URL, json=data)
    
    if response.status_code == 201:
        result = response.json()
        return result['id']
    else:
        error = response.json()
        raise ValueError(f"Ошибка создания: {error['error']}")

# Использование
try:
    new_id = create_license_minimal(
        full_name="Петров Петр Петрович",
        birth_date="1995-06-20",
        categories="B"
    )
    print(f"Создано удостоверение с ID: {new_id}")
except ValueError as e:
    print(e)
```

### Пример 3: Создание с валидацией данных

```python
import requests
from datetime import datetime

def create_license_validated(full_name, birth_date, categories, issue_date=None, license_number=None):
    """Создать удостоверение с валидацией"""
    BASE_URL = "http://localhost:5000/api/licenses"
    
    # Валидация обязательных полей
    if not full_name or not full_name.strip():
        raise ValueError("ФИО не может быть пустым")
    
    if not birth_date:
        raise ValueError("Дата рождения обязательна")
    
    if not categories or not categories.strip():
        raise ValueError("Категории обязательны")
    
    # Проверка формата даты
    try:
        datetime.strptime(birth_date, "%Y-%m-%d")
    except ValueError:
        raise ValueError("Неверный формат даты рождения. Используйте YYYY-MM-DD")
    
    if issue_date:
        try:
            datetime.strptime(issue_date, "%Y-%m-%d")
        except ValueError:
            raise ValueError("Неверный формат даты выдачи. Используйте YYYY-MM-DD")
    
    # Подготовка данных
    data = {
        "fullName": full_name.strip(),
        "birthDate": birth_date,
        "categories": categories.strip(),
        "issueDate": issue_date,
        "licenseNumber": license_number
    }
    
    # Отправка запроса
    response = requests.post(BASE_URL, json=data)
    
    if response.status_code == 201:
        return response.json()['id']
    else:
        error = response.json()
        raise Exception(f"Ошибка API: {error['error']}")

# Использование
try:
    license_id = create_license_validated(
        full_name="Иванова Анна Сергеевна",
        birth_date="1998-04-10",
        categories="B",
        issue_date="2020-06-01",
        license_number="8888888888"
    )
    print(f"Успешно создано удостоверение с ID: {license_id}")
except (ValueError, Exception) as e:
    print(f"Ошибка: {e}")
```

---

## 4. PUT - Обновление записи

### Пример 1: Обновить существующее удостоверение

```python
import requests

BASE_URL = "http://localhost:5000/api/licenses"

def update_license(license_id, full_name, birth_date, categories, issue_date=None, license_number=None):
    """Обновить водительское удостоверение"""
    url = f"{BASE_URL}/{license_id}"
    
    data = {
        "fullName": full_name,
        "birthDate": birth_date,
        "categories": categories,
        "issueDate": issue_date,
        "licenseNumber": license_number
    }
    
    response = requests.put(url, json=data)
    
    if response.status_code == 200:
        result = response.json()
        print(result['message'])
        return True
    elif response.status_code == 404:
        print("Удостоверение не найдено")
        return False
    else:
        error = response.json()
        print(f"Ошибка: {error['error']}")
        return False

# Использование
update_license(
    license_id=1,
    full_name="Иванов Иван Иванович (обновлено)",
    birth_date="1990-05-15",
    categories="A, B, C, D",
    issue_date="2015-06-20",
    license_number="1234567890"
)
```

### Пример 2: Добавить категорию к существующим

```python
import requests

def add_category(license_id, new_category):
    """Добавить категорию к существующим"""
    BASE_URL = "http://localhost:5000/api/licenses"
    
    # Сначала получаем текущие данные
    response = requests.get(f"{BASE_URL}/{license_id}")
    
    if response.status_code != 200:
        print("Удостоверение не найдено")
        return False
    
    license = response.json()['data']
    current_categories = license['categories']
    
    # Проверяем, нет ли уже такой категории
    categories_list = [c.strip() for c in current_categories.split(',')]
    if new_category in categories_list:
        print(f"Категория {new_category} уже есть")
        return False
    
    # Добавляем новую категорию
    updated_categories = current_categories + f", {new_category}"
    
    # Обновляем запись
    data = {
        "fullName": license['full_name'],
        "birthDate": license['birth_date'],
        "categories": updated_categories,
        "issueDate": license['issue_date'],
        "licenseNumber": license['license_number']
    }
    
    update_response = requests.put(f"{BASE_URL}/{license_id}", json=data)
    
    if update_response.status_code == 200:
        print(f"Категория {new_category} успешно добавлена")
        return True
    else:
        print("Ошибка обновления")
        return False

# Использование
add_category(1, "E")
```

---

## 5. DELETE - Удаление записи

### Пример 1: Удалить удостоверение

```python
import requests

BASE_URL = "http://localhost:5000/api/licenses"

def delete_license(license_id):
    """Удалить водительское удостоверение"""
    url = f"{BASE_URL}/{license_id}"
    
    response = requests.delete(url)
    
    if response.status_code == 200:
        result = response.json()
        print(result['message'])
        return True
    elif response.status_code == 404:
        print("Удостоверение не найдено")
        return False
    else:
        print(f"Ошибка: {response.status_code}")
        return False

# Использование
delete_license(1)
```

### Пример 2: Удаление с подтверждением

```python
import requests

def delete_license_with_confirmation(license_id, confirm=True):
    """Удалить удостоверение с подтверждением"""
    BASE_URL = "http://localhost:5000/api/licenses"
    
    if not confirm:
        print("Удаление отменено")
        return False
    
    # Сначала проверяем существование
    check_response = requests.get(f"{BASE_URL}/{license_id}")
    
    if check_response.status_code == 404:
        print("Удостоверение не найдено")
        return False
    
    license = check_response.json()['data']
    print(f"Будет удалено удостоверение: {license['full_name']}")
    
    # Удаляем
    delete_response = requests.delete(f"{BASE_URL}/{license_id}")
    
    if delete_response.status_code == 200:
        result = delete_response.json()
        print(result['message'])
        return True
    else:
        print("Ошибка удаления")
        return False

# Использование
delete_license_with_confirmation(1, confirm=True)
```

---

## 6. Комплексные примеры

### Пример 1: CRUD операции в одном скрипте

```python
import requests

BASE_URL = "http://localhost:5000/api/licenses"

class DrivingLicenseAPI:
    """Класс для работы с API водительских прав"""
    
    def __init__(self, base_url):
        self.base_url = base_url
    
    def get_all(self):
        """Получить все удостоверения"""
        response = requests.get(self.base_url)
        if response.status_code == 200:
            return response.json()['data']
        return None
    
    def get_by_id(self, license_id):
        """Получить удостоверение по ID"""
        response = requests.get(f"{self.base_url}/{license_id}")
        if response.status_code == 200:
            return response.json()['data']
        return None
    
    def create(self, full_name, birth_date, categories, issue_date=None, license_number=None):
        """Создать новое удостоверение"""
        data = {
            "fullName": full_name,
            "birthDate": birth_date,
            "categories": categories,
            "issueDate": issue_date,
            "licenseNumber": license_number
        }
        response = requests.post(self.base_url, json=data)
        if response.status_code == 201:
            return response.json()['id']
        return None
    
    def update(self, license_id, full_name, birth_date, categories, issue_date=None, license_number=None):
        """Обновить удостоверение"""
        data = {
            "fullName": full_name,
            "birthDate": birth_date,
            "categories": categories,
            "issueDate": issue_date,
            "licenseNumber": license_number
        }
        response = requests.put(f"{self.base_url}/{license_id}", json=data)
        return response.status_code == 200
    
    def delete(self, license_id):
        """Удалить удостоверение"""
        response = requests.delete(f"{self.base_url}/{license_id}")
        return response.status_code == 200

# Использование класса
api = DrivingLicenseAPI(BASE_URL)

# Создать
new_id = api.create(
    full_name="Новиков Дмитрий",
    birth_date="1991-02-14",
    categories="B",
    issue_date="2016-05-10",
    license_number="6666666666"
)
print(f"Создано с ID: {new_id}")

# Получить все
all_licenses = api.get_all()
print(f"Всего записей: {len(all_licenses)}")

# Получить по ID
license = api.get_by_id(new_id)
print(f"Найдено: {license['full_name']}")

# Обновить
api.update(
    license_id=new_id,
    full_name="Новиков Дмитрий (обновлено)",
    birth_date="1991-02-14",
    categories="B, C"
)

# Удалить
api.delete(new_id)
```

### Пример 2: Поиск и фильтрация (на стороне клиента)

```python
import requests
from datetime import datetime

BASE_URL = "http://localhost:5000/api/licenses"

def search_by_name(name_part):
    """Поиск удостоверений по части имени"""
    response = requests.get(BASE_URL)
    
    if response.status_code != 200:
        return []
    
    all_licenses = response.json()['data']
    
    # Фильтрация на стороне клиента
    results = [
        license for license in all_licenses 
        if name_part.lower() in license['full_name'].lower()
    ]
    
    return results

def filter_by_category(category):
    """Фильтровать удостоверения по категории"""
    response = requests.get(BASE_URL)
    
    if response.status_code != 200:
        return []
    
    all_licenses = response.json()['data']
    
    # Фильтрация по категории
    results = []
    for license in all_licenses:
        categories = [c.strip() for c in license['categories'].split(',')]
        if category in categories:
            results.append(license)
    
    return results

# Использование
ivan_results = search_by_name("Иван")
print(f"Найдено записей с 'Иван': {len(ivan_results)}")

category_b_results = filter_by_category("B")
print(f"Найдено записей с категорией B: {len(category_b_results)}")
```

---

## Обработка ошибок

### Пример: Универсальная обработка ошибок

```python
import requests

def handle_api_request(method, url, **kwargs):
    """Универсальная функция для обработки API запросов"""
    try:
        response = requests.request(method, url, timeout=5, **kwargs)
        
        # Проверка статуса
        if response.status_code in [200, 201]:
            return {"success": True, "data": response.json()}
        elif response.status_code == 404:
            return {"success": False, "error": "Ресурс не найден"}
        elif response.status_code == 400:
            error_data = response.json()
            return {"success": False, "error": error_data.get('error', 'Ошибка запроса')}
        else:
            return {"success": False, "error": f"Ошибка сервера: {response.status_code}"}
    
    except requests.exceptions.Timeout:
        return {"success": False, "error": "Таймаут запроса"}
    except requests.exceptions.ConnectionError:
        return {"success": False, "error": "Ошибка соединения. Проверьте, запущен ли сервер"}
    except requests.exceptions.RequestException as e:
        return {"success": False, "error": f"Ошибка запроса: {str(e)}"}

# Использование
BASE_URL = "http://localhost:5000/api/licenses"

# GET запрос
result = handle_api_request("GET", BASE_URL)
if result["success"]:
    licenses = result["data"]["data"]
    print(f"Получено записей: {len(licenses)}")
else:
    print(f"Ошибка: {result['error']}")

# POST запрос
new_license = {
    "fullName": "Тестовый Водитель",
    "birthDate": "1990-01-01",
    "categories": "B"
}
result = handle_api_request("POST", BASE_URL, json=new_license)
if result["success"]:
    print(f"Создано с ID: {result['data']['id']}")
else:
    print(f"Ошибка: {result['error']}")
```

---

## Полный пример приложения

```python
import requests
import json

class DrivingLicenseManager:
    """Менеджер для работы с водительскими правами"""
    
    def __init__(self, base_url="http://localhost:5000/api/licenses"):
        self.base_url = base_url
    
    def list_all(self):
        """Вывести список всех удостоверений"""
        try:
            response = requests.get(self.base_url)
            response.raise_for_status()
            licenses = response.json()['data']
            
            if not licenses:
                print("База данных пуста")
                return
            
            print("\n" + "="*60)
            print("СПИСОК ВОДИТЕЛЬСКИХ УДОСТОВЕРЕНИЙ")
            print("="*60)
            
            for license in licenses:
                print(f"\nID: {license['id']}")
                print(f"ФИО: {license['full_name']}")
                print(f"Дата рождения: {license['birth_date']}")
                print(f"Категории: {license['categories']}")
                print(f"Дата выдачи: {license['issue_date'] or 'Не указана'}")
                print(f"Номер прав: {license['license_number'] or 'Не указан'}")
                print("-"*60)
        
        except requests.exceptions.RequestException as e:
            print(f"Ошибка получения данных: {e}")
    
    def create(self):
        """Интерактивное создание нового удостоверения"""
        print("\nСоздание нового водительского удостоверения")
        print("-"*60)
        
        full_name = input("ФИО: ")
        birth_date = input("Дата рождения (YYYY-MM-DD): ")
        categories = input("Категории (через запятую): ")
        issue_date = input("Дата выдачи (YYYY-MM-DD, опционально): ") or None
        license_number = input("Номер прав (опционально): ") or None
        
        data = {
            "fullName": full_name,
            "birthDate": birth_date,
            "categories": categories,
            "issueDate": issue_date,
            "licenseNumber": license_number
        }
        
        try:
            response = requests.post(self.base_url, json=data)
            response.raise_for_status()
            result = response.json()
            print(f"\n✓ Успешно создано! ID: {result['id']}")
        
        except requests.exceptions.HTTPError as e:
            error_data = response.json()
            print(f"\n✗ Ошибка: {error_data.get('error', 'Неизвестная ошибка')}")
        except requests.exceptions.RequestException as e:
            print(f"\n✗ Ошибка соединения: {e}")
    
    def update(self, license_id):
        """Обновить удостоверение"""
        # Сначала получаем текущие данные
        try:
            response = requests.get(f"{self.base_url}/{license_id}")
            response.raise_for_status()
            license = response.json()['data']
            
            print(f"\nОбновление удостоверения ID: {license_id}")
            print("-"*60)
            
            # Предлагаем текущие значения
            full_name = input(f"ФИО [{license['full_name']}]: ") or license['full_name']
            birth_date = input(f"Дата рождения [{license['birth_date']}]: ") or license['birth_date']
            categories = input(f"Категории [{license['categories']}]: ") or license['categories']
            issue_date = input(f"Дата выдачи [{license['issue_date'] or ''}]: ") or license['issue_date']
            license_number = input(f"Номер прав [{license['license_number'] or ''}]: ") or license['license_number']
            
            data = {
                "fullName": full_name,
                "birthDate": birth_date,
                "categories": categories,
                "issueDate": issue_date,
                "licenseNumber": license_number
            }
            
            response = requests.put(f"{self.base_url}/{license_id}", json=data)
            response.raise_for_status()
            print("\n✓ Успешно обновлено!")
        
        except requests.exceptions.HTTPError as e:
            if response.status_code == 404:
                print("\n✗ Удостоверение не найдено")
            else:
                error_data = response.json()
                print(f"\n✗ Ошибка: {error_data.get('error', 'Неизвестная ошибка')}")
        except requests.exceptions.RequestException as e:
            print(f"\n✗ Ошибка соединения: {e}")
    
    def delete(self, license_id):
        """Удалить удостоверение"""
        confirm = input(f"Вы уверены, что хотите удалить удостоверение ID {license_id}? (да/нет): ")
        
        if confirm.lower() != 'да':
            print("Отменено")
            return
        
        try:
            response = requests.delete(f"{self.base_url}/{license_id}")
            response.raise_for_status()
            print("\n✓ Успешно удалено!")
        
        except requests.exceptions.HTTPError as e:
            if response.status_code == 404:
                print("\n✗ Удостоверение не найдено")
            else:
                print(f"\n✗ Ошибка: {response.status_code}")
        except requests.exceptions.RequestException as e:
            print(f"\n✗ Ошибка соединения: {e}")

# Пример использования
if __name__ == "__main__":
    manager = DrivingLicenseManager()
    
    while True:
        print("\n" + "="*60)
        print("МЕНЕДЖЕР ВОДИТЕЛЬСКИХ ПРАВ")
        print("="*60)
        print("1. Показать все удостоверения")
        print("2. Создать новое удостоверение")
        print("3. Обновить удостоверение")
        print("4. Удалить удостоверение")
        print("0. Выход")
        
        choice = input("\nВыберите действие: ")
        
        if choice == "1":
            manager.list_all()
        elif choice == "2":
            manager.create()
        elif choice == "3":
            license_id = int(input("Введите ID удостоверения: "))
            manager.update(license_id)
        elif choice == "4":
            license_id = int(input("Введите ID удостоверения: "))
            manager.delete(license_id)
        elif choice == "0":
            print("До свидания!")
            break
        else:
            print("Неверный выбор")
```

---

---

## Автоматизированное тестирование

Проект включает готовый скрипт для автоматического тестирования всех API endpoints.

### Запуск тестов

```bash
# Убедитесь, что сервер запущен
python app.py

# В другом терминале запустите тесты
python test_api.py
```

### Что тестируется

Скрипт `test_api.py` автоматически проверяет:
- ✅ GET /api/licenses - получение всех записей
- ✅ GET /api/licenses/:id - получение записи по ID
- ✅ POST /api/licenses - создание новой записи
- ✅ POST /api/licenses - валидация обязательных полей
- ✅ PUT /api/licenses/:id - обновление записи
- ✅ PUT /api/licenses/:id - обработка несуществующей записи (404)
- ✅ DELETE /api/licenses/:id - удаление записи
- ✅ DELETE /api/licenses/:id - обработка несуществующей записи (404)

### Особенности тестов

- Автоматическое отключение прокси для локальных запросов
- Повторные попытки подключения при ошибках
- Цветной вывод результатов (зеленый/красный)
- Детальная информация об ошибках
- Итоговая сводка всех тестов

### Простая диагностика

Для быстрой диагностики проблем используйте:

```bash
python test_simple.py
```

Этот скрипт покажет:
- Настройки прокси
- Работу базового роута
- Работу API endpoint
- Попытки через разные URL (localhost и 127.0.0.1)

---

## Резюме

Данные примеры демонстрируют:
- ✅ Получение данных (GET)
- ✅ Создание записей (POST)
- ✅ Обновление записей (PUT)
- ✅ Удаление записей (DELETE)
- ✅ Обработку ошибок
- ✅ Валидацию данных
- ✅ Комплексные сценарии использования
- ✅ Автоматизированное тестирование

Все примеры готовы к использованию и могут быть адаптированы под ваши задачи.

