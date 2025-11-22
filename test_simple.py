"""
Простой тест для диагностики проблемы 502
"""

import requests
import json
import os

# Отключаем прокси для локальных запросов
os.environ['NO_PROXY'] = 'localhost,127.0.0.1,0.0.0.0'
os.environ['no_proxy'] = 'localhost,127.0.0.1,0.0.0.0'

# Настройка сессии без прокси
session = requests.Session()
session.trust_env = False  # Игнорировать переменные окружения прокси

BASE_URL = "http://localhost:5000"

print("="*60)
print("ПРОСТОЙ ТЕСТ API")
print("="*60)

# Проверка прокси настроек
print("\nПроверка настроек прокси...")
print(f"   HTTP_PROXY: {os.environ.get('HTTP_PROXY', 'не установлен')}")
print(f"   HTTPS_PROXY: {os.environ.get('HTTPS_PROXY', 'не установлен')}")
print(f"   NO_PROXY: {os.environ.get('NO_PROXY', 'не установлен')}")

# Тест 1: Главная страница (обычный requests)
print("\n1. Тест главной страницы (/) с обычным requests...")
try:
    response = requests.get(f"{BASE_URL}/", timeout=5, proxies={'http': None, 'https': None})
    print(f"   Статус: {response.status_code}")
    print(f"   Content-Type: {response.headers.get('Content-Type', 'N/A')}")
    print(f"   Размер ответа: {len(response.text)} байт")
except Exception as e:
    print(f"   ОШИБКА: {e}")
    import traceback
    traceback.print_exc()

# Тест 1.1: Главная страница (без прокси)
print("\n1.1. Тест главной страницы (/) без прокси через session...")
try:
    response = session.get(f"{BASE_URL}/", timeout=5)
    print(f"   Статус: {response.status_code}")
    print(f"   Content-Type: {response.headers.get('Content-Type', 'N/A')}")
    print(f"   Размер ответа: {len(response.text)} байт")
except Exception as e:
    print(f"   ОШИБКА: {e}")

# Тест 2: API endpoint
print("\n2. Тест API endpoint (/api/licenses)...")
try:
    response = session.get(f"{BASE_URL}/api/licenses", timeout=5)
    print(f"   Статус: {response.status_code}")
    print(f"   Content-Type: {response.headers.get('Content-Type', 'N/A')}")
    print(f"   Размер ответа: {len(response.text)} байт")
    
    if response.status_code == 200:
        try:
            data = response.json()
            print(f"   JSON валиден: ✓")
            print(f"   Количество записей: {len(data.get('data', []))}")
        except:
            print(f"   JSON невалиден")
            print(f"   Первые 200 символов ответа:")
            print(f"   {response.text[:200]}")
    else:
        print(f"   Ответ сервера:")
        print(f"   {response.text[:500]}")
        print(f"\n   Все заголовки:")
        for key, value in response.headers.items():
            print(f"   {key}: {value}")
            
except requests.exceptions.ConnectionError as e:
    print(f"   ОШИБКА СОЕДИНЕНИЯ: {e}")
    print(f"   Убедитесь, что сервер запущен!")
except requests.exceptions.Timeout as e:
    print(f"   ТАЙМАУТ: {e}")
except Exception as e:
    print(f"   ОШИБКА: {type(e).__name__}: {e}")
    import traceback
    traceback.print_exc()

# Тест 3: Попробуем через 127.0.0.1
print("\n3. Тест через 127.0.0.1...")
try:
    response = session.get("http://127.0.0.1:5000/api/licenses", timeout=5)
    print(f"   Статус: {response.status_code}")
    if response.status_code == 200:
        print(f"   ✓ Работает через 127.0.0.1")
        try:
            data = response.json()
            print(f"   JSON валиден: ✓")
            print(f"   Количество записей: {len(data.get('data', []))}")
        except:
            print(f"   Ответ: {response.text[:200]}")
except Exception as e:
    print(f"   ОШИБКА: {e}")
    import traceback
    traceback.print_exc()

print("\n" + "="*60)
print("ТЕСТ ЗАВЕРШЕН")
print("="*60)

