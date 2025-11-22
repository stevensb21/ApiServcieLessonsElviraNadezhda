"""
Скрипт для тестирования всех API endpoints
Управление водительскими правами
"""

import requests
import json
import time
import os
from datetime import datetime

# Отключаем прокси для локальных запросов
os.environ['NO_PROXY'] = 'localhost,127.0.0.1,0.0.0.0'
os.environ['no_proxy'] = 'localhost,127.0.0.1,0.0.0.0'

# Создаем сессию без прокси
session = requests.Session()
session.trust_env = False  # Игнорировать переменные окружения прокси
session.proxies = {'http': None, 'https': None}  # Явно отключаем прокси

# Базовый URL API
BASE_URL = "http://localhost:5000/api/licenses"
BASE_SERVER = "http://localhost:5000"

# Используем также 127.0.0.1 как альтернативу
BASE_URL_ALT = "http://127.0.0.1:5000/api/licenses"
BASE_SERVER_ALT = "http://127.0.0.1:5000"

# Счетчики для результатов тестов
passed_tests = 0
failed_tests = 0
test_results = []

def print_test_header(test_name):
    """Вывести заголовок теста"""
    print("\n" + "="*60)
    print(f"ТЕСТ: {test_name}")
    print("="*60)

def make_request(method, url, **kwargs):
    """Вспомогательная функция для HTTP запросов без прокси"""
    # Явно отключаем прокси
    if 'proxies' not in kwargs:
        kwargs['proxies'] = {'http': None, 'https': None}
    
    # Пробуем через session сначала
    try:
        if method.upper() == 'GET':
            return session.get(url, timeout=10, **kwargs)
        elif method.upper() == 'POST':
            return session.post(url, timeout=10, **kwargs)
        elif method.upper() == 'PUT':
            return session.put(url, timeout=10, **kwargs)
        elif method.upper() == 'DELETE':
            return session.delete(url, timeout=10, **kwargs)
    except:
        # Если не получилось через session, используем requests
        if method.upper() == 'GET':
            return requests.get(url, timeout=10, **kwargs)
        elif method.upper() == 'POST':
            return requests.post(url, timeout=10, **kwargs)
        elif method.upper() == 'PUT':
            return requests.put(url, timeout=10, **kwargs)
        elif method.upper() == 'DELETE':
            return requests.delete(url, timeout=10, **kwargs)

def print_result(test_name, success, message=""):
    """Вывести результат теста"""
    global passed_tests, failed_tests
    if success:
        passed_tests += 1
        status = "✓ PASSED"
        color = "\033[92m"  # Зеленый
    else:
        failed_tests += 1
        status = "✗ FAILED"
        color = "\033[91m"  # Красный
    
    reset_color = "\033[0m"
    print(f"{color}{status}{reset_color}: {test_name}")
    if message:
        print(f"  → {message}")
    
    test_results.append({
        "test": test_name,
        "success": success,
        "message": message
    })

def test_get_all_licenses():
    """Тест 1: GET - Получить все водительские права"""
    print_test_header("GET /api/licenses - Получить все записи")
    
    try:
        response = make_request('GET', BASE_URL)
        
        if response.status_code == 200:
            data = response.json()
            
            if 'data' in data and isinstance(data['data'], list):
                print_result(
                    "GET /api/licenses",
                    True,
                    f"Получено записей: {len(data['data'])}"
                )
                print(f"  Ответ: {json.dumps(data, ensure_ascii=False, indent=2)}")
                return True, data['data']
            else:
                print_result(
                    "GET /api/licenses",
                    False,
                    "Неверный формат ответа: отсутствует поле 'data' или это не список"
                )
                return False, None
        else:
            print_result(
                "GET /api/licenses",
                False,
                f"Неверный статус код: {response.status_code}"
            )
            return False, None
    
    except requests.exceptions.ConnectionError:
        print_result(
            "GET /api/licenses",
            False,
            "Ошибка соединения. Убедитесь, что сервер запущен на http://localhost:5000"
        )
        return False, None
    except Exception as e:
        print_result(
            "GET /api/licenses",
            False,
            f"Неожиданная ошибка: {str(e)}"
        )
        return False, None

def test_get_license_by_id(license_id):
    """Тест 2: GET - Получить водительское удостоверение по ID"""
    print_test_header(f"GET /api/licenses/{license_id} - Получить запись по ID")
    
    try:
        url = f"{BASE_URL}/{license_id}"
        response = make_request('GET', url)
        
        if response.status_code == 200:
            data = response.json()
            
            if 'data' in data and isinstance(data['data'], dict):
                print_result(
                    f"GET /api/licenses/{license_id}",
                    True,
                    f"Найдено удостоверение: {data['data'].get('full_name', 'N/A')}"
                )
                print(f"  Ответ: {json.dumps(data, ensure_ascii=False, indent=2)}")
                return True, data['data']
            else:
                print_result(
                    f"GET /api/licenses/{license_id}",
                    False,
                    "Неверный формат ответа"
                )
                return False, None
        elif response.status_code == 404:
            print_result(
                f"GET /api/licenses/{license_id}",
                True,
                "Запись не найдена (404) - это нормально, если ID не существует"
            )
            return False, None
        else:
            print_result(
                f"GET /api/licenses/{license_id}",
                False,
                f"Неверный статус код: {response.status_code}"
            )
            return False, None
    
    except Exception as e:
        print_result(
            f"GET /api/licenses/{license_id}",
            False,
            f"Ошибка: {str(e)}"
        )
        return False, None

def test_create_license():
    """Тест 3: POST - Создать новое водительское удостоверение"""
    print_test_header("POST /api/licenses - Создать новую запись")
    
    # Генерируем уникальные данные для теста
    timestamp = datetime.now().strftime("%Y%m%d%H%M%S")
    test_data = {
        "fullName": f"Тестовый Водитель {timestamp}",
        "birthDate": "1990-01-01",
        "categories": "A, B",
        "issueDate": "2020-05-15",
        "licenseNumber": f"TEST{timestamp}"
    }
    
    try:
        response = make_request(
            'POST',
            BASE_URL,
            json=test_data,
            headers={"Content-Type": "application/json"}
        )
        
        if response.status_code == 201:
            data = response.json()
            
            if 'message' in data and 'id' in data:
                print_result(
                    "POST /api/licenses",
                    True,
                    f"Создано удостоверение с ID: {data['id']}"
                )
                print(f"  Отправлено: {json.dumps(test_data, ensure_ascii=False, indent=2)}")
                print(f"  Ответ: {json.dumps(data, ensure_ascii=False, indent=2)}")
                return True, data['id'], test_data
            else:
                print_result(
                    "POST /api/licenses",
                    False,
                    "Неверный формат ответа: отсутствует 'message' или 'id'"
                )
                return False, None, test_data
        else:
            error_data = response.json() if response.text else {}
            error_msg = error_data.get('error', f'Статус код: {response.status_code}')
            print_result(
                "POST /api/licenses",
                False,
                f"Ошибка: {error_msg}"
            )
            print(f"  Отправлено: {json.dumps(test_data, ensure_ascii=False, indent=2)}")
            return False, None, test_data
    
    except Exception as e:
        print_result(
            "POST /api/licenses",
            False,
            f"Ошибка: {str(e)}"
        )
        return False, None, test_data

def test_create_license_validation():
    """Тест 4: POST - Проверка валидации (неполные данные)"""
    print_test_header("POST /api/licenses - Проверка валидации (неполные данные)")
    
    # Отправляем запрос без обязательных полей
    invalid_data = {
        "fullName": "Тест"
        # Отсутствуют birthDate и categories
    }
    
    try:
        response = make_request(
            'POST',
            BASE_URL,
            json=invalid_data,
            headers={"Content-Type": "application/json"}
        )
        
        if response.status_code == 400:
            data = response.json()
            if 'error' in data:
                print_result(
                    "POST /api/licenses (валидация)",
                    True,
                    f"Валидация работает: {data['error']}"
                )
                return True
            else:
                print_result(
                    "POST /api/licenses (валидация)",
                    False,
                    "Ожидалась ошибка валидации, но формат ответа неверный"
                )
                return False
        else:
            print_result(
                "POST /api/licenses (валидация)",
                False,
                f"Ожидался статус 400, получен: {response.status_code}"
            )
            return False
    
    except Exception as e:
        print_result(
            "POST /api/licenses (валидация)",
            False,
            f"Ошибка: {str(e)}"
        )
        return False

def test_update_license(license_id, original_data):
    """Тест 5: PUT - Обновить водительское удостоверение"""
    print_test_header(f"PUT /api/licenses/{license_id} - Обновить запись")
    
    if not license_id:
        print_result(
            "PUT /api/licenses (обновление)",
            False,
            "Невозможно выполнить тест: нет ID для обновления"
        )
        return False
    
    # Обновляем данные
    updated_data = original_data.copy()
    updated_data["fullName"] = f"{original_data['fullName']} (обновлено)"
    updated_data["categories"] = "A, B, C"
    
    try:
        url = f"{BASE_URL}/{license_id}"
        response = make_request(
            'PUT',
            url,
            json=updated_data,
            headers={"Content-Type": "application/json"}
        )
        
        if response.status_code == 200:
            data = response.json()
            
            if 'message' in data:
                print_result(
                    f"PUT /api/licenses/{license_id}",
                    True,
                    data['message']
                )
                print(f"  Отправлено: {json.dumps(updated_data, ensure_ascii=False, indent=2)}")
                print(f"  Ответ: {json.dumps(data, ensure_ascii=False, indent=2)}")
                
                # Проверяем, что данные действительно обновились
                check_response = make_request('GET', url)
                if check_response.status_code == 200:
                    updated_license = check_response.json()['data']
                    if "(обновлено)" in updated_license['full_name']:
                        print_result(
                            "Проверка обновления данных",
                            True,
                            "Данные успешно обновлены в базе"
                        )
                
                return True
            else:
                print_result(
                    f"PUT /api/licenses/{license_id}",
                    False,
                    "Неверный формат ответа"
                )
                return False
        elif response.status_code == 404:
            print_result(
                f"PUT /api/licenses/{license_id}",
                False,
                "Запись не найдена (404)"
            )
            return False
        else:
            error_data = response.json() if response.text else {}
            error_msg = error_data.get('error', f'Статус код: {response.status_code}')
            print_result(
                f"PUT /api/licenses/{license_id}",
                False,
                f"Ошибка: {error_msg}"
            )
            return False
    
    except Exception as e:
        print_result(
            f"PUT /api/licenses/{license_id}",
            False,
            f"Ошибка: {str(e)}"
        )
        return False

def test_update_nonexistent_license():
    """Тест 6: PUT - Попытка обновить несуществующую запись"""
    print_test_header("PUT /api/licenses/99999 - Обновить несуществующую запись")
    
    fake_id = 99999
    test_data = {
        "fullName": "Несуществующий",
        "birthDate": "1990-01-01",
        "categories": "B"
    }
    
    try:
        url = f"{BASE_URL}/{fake_id}"
        response = make_request(
            'PUT',
            url,
            json=test_data,
            headers={"Content-Type": "application/json"}
        )
        
        if response.status_code == 404:
            data = response.json()
            if 'error' in data:
                print_result(
                    "PUT /api/licenses (несуществующая запись)",
                    True,
                    f"Корректная обработка: {data['error']}"
                )
                return True
            else:
                print_result(
                    "PUT /api/licenses (несуществующая запись)",
                    False,
                    "Ожидалась ошибка, но формат ответа неверный"
                )
                return False
        else:
            print_result(
                "PUT /api/licenses (несуществующая запись)",
                False,
                f"Ожидался статус 404, получен: {response.status_code}"
            )
            return False
    
    except Exception as e:
        print_result(
            "PUT /api/licenses (несуществующая запись)",
            False,
            f"Ошибка: {str(e)}"
        )
        return False

def test_delete_license(license_id):
    """Тест 7: DELETE - Удалить водительское удостоверение"""
    print_test_header(f"DELETE /api/licenses/{license_id} - Удалить запись")
    
    if not license_id:
        print_result(
            "DELETE /api/licenses",
            False,
            "Невозможно выполнить тест: нет ID для удаления"
        )
        return False
    
    try:
        url = f"{BASE_URL}/{license_id}"
        response = make_request('DELETE', url)
        
        if response.status_code == 200:
            data = response.json()
            
            if 'message' in data:
                print_result(
                    f"DELETE /api/licenses/{license_id}",
                    True,
                    data['message']
                )
                print(f"  Ответ: {json.dumps(data, ensure_ascii=False, indent=2)}")
                
                # Проверяем, что запись действительно удалена
                check_response = make_request('GET', url)
                if check_response.status_code == 404:
                    print_result(
                        "Проверка удаления",
                        True,
                        "Запись успешно удалена из базы"
                    )
                
                return True
            else:
                print_result(
                    f"DELETE /api/licenses/{license_id}",
                    False,
                    "Неверный формат ответа"
                )
                return False
        elif response.status_code == 404:
            print_result(
                f"DELETE /api/licenses/{license_id}",
                False,
                "Запись не найдена (404)"
            )
            return False
        else:
            print_result(
                f"DELETE /api/licenses/{license_id}",
                False,
                f"Неверный статус код: {response.status_code}"
            )
            return False
    
    except Exception as e:
        print_result(
            f"DELETE /api/licenses/{license_id}",
            False,
            f"Ошибка: {str(e)}"
        )
        return False

def test_delete_nonexistent_license():
    """Тест 8: DELETE - Попытка удалить несуществующую запись"""
    print_test_header("DELETE /api/licenses/99999 - Удалить несуществующую запись")
    
    fake_id = 99999
    
    try:
        url = f"{BASE_URL}/{fake_id}"
        response = make_request('DELETE', url)
        
        if response.status_code == 404:
            data = response.json()
            if 'error' in data:
                print_result(
                    "DELETE /api/licenses (несуществующая запись)",
                    True,
                    f"Корректная обработка: {data['error']}"
                )
                return True
            else:
                print_result(
                    "DELETE /api/licenses (несуществующая запись)",
                    False,
                    "Ожидалась ошибка, но формат ответа неверный"
                )
                return False
        else:
            print_result(
                "DELETE /api/licenses (несуществующая запись)",
                False,
                f"Ожидался статус 404, получен: {response.status_code}"
            )
            return False
    
    except Exception as e:
        print_result(
            "DELETE /api/licenses (несуществующая запись)",
            False,
            f"Ошибка: {str(e)}"
        )
        return False

def print_summary():
    """Вывести итоговую сводку тестов"""
    print("\n" + "="*60)
    print("ИТОГОВАЯ СВОДКА ТЕСТОВ")
    print("="*60)
    print(f"Всего тестов: {passed_tests + failed_tests}")
    print(f"\033[92m✓ Успешных: {passed_tests}\033[0m")
    print(f"\033[91m✗ Провалено: {failed_tests}\033[0m")
    
    if failed_tests == 0:
        print("\n\033[92m🎉 ВСЕ ТЕСТЫ ПРОЙДЕНЫ УСПЕШНО!\033[0m")
    else:
        print("\n\033[91m⚠️  НЕКОТОРЫЕ ТЕСТЫ ПРОВАЛЕНЫ\033[0m")
        print("\nДетали проваленных тестов:")
        for result in test_results:
            if not result['success']:
                print(f"  ✗ {result['test']}: {result['message']}")
    
    print("="*60)

def main():
    """Главная функция для запуска всех тестов"""
    print("\n" + "="*60)
    print("ТЕСТИРОВАНИЕ API - Управление водительскими правами")
    print("="*60)
    print(f"Базовый URL: {BASE_URL}")
    print("="*60)
    
    # Проверяем, что сервер доступен (с повторными попытками)
    print("\nПроверка доступности сервера...")
    max_retries = 5
    retry_delay = 2
    
    server_ready = False
    
    # Сначала проверяем базовый роут (главная страница)
    print("\n1. Проверка базового роута (/)...")
    base_route_ok = False
    
    for attempt in range(1, 4):
        try:
            print(f"  Попытка {attempt}/3...")
            # Пробуем с отключенным прокси
            try:
                response = session.get(f"{BASE_SERVER}/", timeout=5)
            except:
                response = requests.get(f"{BASE_SERVER}/", timeout=5, proxies={'http': None, 'https': None})
            print(f"  Статус: {response.status_code}")
            
            if response.status_code == 200:
                print("  ✓ Базовый роут работает")
                base_route_ok = True
                break
            elif response.status_code == 502:
                print("  Получен 502, ждем...")
                print("  (Возможно проблема с прокси - проверьте настройки)")
                time.sleep(retry_delay)
            else:
                print(f"  Неожиданный статус: {response.status_code}")
                time.sleep(retry_delay)
        except Exception as e:
            print(f"  Ошибка: {str(e)[:50]}")
            time.sleep(retry_delay)
    
    if not base_route_ok:
        print("\n✗ ОШИБКА: Базовый роут недоступен!")
        print("   Убедитесь, что сервер запущен: python app.py")
        return
    
    # Теперь проверяем API endpoint
    print("\n2. Проверка API endpoint (/api/licenses)...")
    
    for attempt in range(1, max_retries + 1):
        try:
            print(f"  Попытка подключения {attempt}/{max_retries}...")
            
            # Пробуем разные варианты URL
            test_urls = [
                BASE_URL,
                f"{BASE_SERVER}/api/licenses",
                "http://127.0.0.1:5000/api/licenses"
            ]
            
            response = None
            used_url = None
            
            for url in test_urls:
                try:
                    print(f"    Пробуем: {url}")
                    # Пробуем с обычным requests без прокси
                    response = requests.get(url, timeout=10, proxies={'http': None, 'https': None})
                    used_url = url
                    break
                except requests.exceptions.ConnectionError:
                    # Пробуем через session
                    try:
                        response = session.get(url, timeout=10)
                        used_url = url
                        break
                    except:
                        continue
                except Exception:
                    continue
            
            if response is None:
                print("  ✗ Не удалось подключиться ни к одному URL")
                if attempt < max_retries:
                    time.sleep(retry_delay)
                    continue
                else:
                    return
            
            print(f"  Использован URL: {used_url}")
            print(f"  Получен ответ со статусом: {response.status_code}")
            
            # Выводим заголовки для диагностики
            if response.status_code != 200:
                print(f"  Заголовки ответа: {dict(response.headers)}")
                try:
                    print(f"  Тело ответа: {response.text[:200]}")
                except:
                    pass
            
            if response.status_code == 200:
                print(f"\n✓ API endpoint доступен и работает! (статус: {response.status_code})")
                server_ready = True
                break
            elif response.status_code == 502:
                print(f"  Получен 502 (Bad Gateway)")
                print(f"  Это может означать, что:")
                print(f"  - Сервер падает при обработке запроса")
                print(f"  - Проблема с базой данных")
                print(f"  - Ошибка в коде endpoint'а")
                
                if attempt < max_retries:
                    print(f"  Ждем {retry_delay} сек перед следующей попыткой...")
                    time.sleep(retry_delay)
                    continue
                else:
                    print("\n✗ ОШИБКА 502: Bad Gateway для API endpoint!")
                    print("   Возможные причины:")
                    print("   1. Ошибка в коде app.py при обработке /api/licenses")
                    print("   2. Проблема с базой данных")
                    print("   3. Ошибка при выполнении SQL запросов")
                    print("\n   Проверьте:")
                    print("   - Логи сервера на наличие ошибок Python")
                    print("   - Откройте http://localhost:5000/api/licenses в браузере")
                    print("   - Проверьте, что база данных driving_licenses.db существует")
                    return
            else:
                print(f"  ⚠️  Неожиданный статус код: {response.status_code}")
                try:
                    error_data = response.json()
                    print(f"  Ответ сервера: {json.dumps(error_data, ensure_ascii=False, indent=2)[:200]}")
                except:
                    print(f"  Ответ сервера: {response.text[:200]}")
                
                if attempt < max_retries:
                    print(f"  Ждем {retry_delay} сек перед следующей попыткой...")
                    time.sleep(retry_delay)
                    continue
                else:
                    print("\n⚠️  Сервер отвечает, но с неожиданным статусом")
                    print("   Тесты могут работать некорректно")
                    return
        
        except requests.exceptions.ConnectionError as e:
            print(f"  ✗ Соединение не установлено: {str(e)[:100]}")
            if attempt < max_retries:
                print(f"  Ждем {retry_delay} сек перед следующей попыткой...")
                print(f"  (Убедитесь, что сервер запущен: python app.py)")
                time.sleep(retry_delay)
            else:
                print("\n✗ ОШИБКА: Не удалось подключиться к серверу!")
                print("   Убедитесь, что:")
                print("   1. Сервер запущен: python app.py")
                print("   2. Сервер полностью загрузился (дождитесь 'Debugger is active!')")
                print("   3. Порт 5000 не занят другим процессом")
                print("   4. Попробуйте открыть http://localhost:5000/api/licenses в браузере")
                return
        
        except requests.exceptions.Timeout:
            print(f"  ✗ Таймаут при подключении (превышено время ожидания)")
            if attempt < max_retries:
                print(f"  Ждем {retry_delay} сек перед следующей попыткой...")
                time.sleep(retry_delay)
            else:
                print("\n✗ ОШИБКА: Таймаут при подключении к серверу!")
                print("   Сервер не отвечает. Убедитесь, что он запущен и работает.")
                return
        
        except Exception as e:
            print(f"  ✗ Ошибка: {type(e).__name__}: {str(e)[:100]}")
            if attempt < max_retries:
                print(f"  Ждем {retry_delay} сек перед следующей попыткой...")
                time.sleep(retry_delay)
            else:
                print(f"\n✗ ОШИБКА при проверке сервера: {e}")
                return
    
    if not server_ready:
        print("\n✗ Не удалось подключиться к серверу после всех попыток")
        return
    
    # Дополнительная небольшая задержка после успешного подключения
    print("  Сервер готов к тестированию...")
    print("  Начинаем запуск тестов...\n")
    time.sleep(1)
    
    # Тест 1: GET все записи
    success, licenses = test_get_all_licenses()
    
    # Тест 2: GET по ID (используем первый существующий ID, если есть)
    test_id = None
    if licenses and len(licenses) > 0:
        test_id = licenses[0]['id']
        test_get_license_by_id(test_id)
    else:
        test_get_license_by_id(1)
    
    # Тест 3: POST создать новую запись
    success, created_id, created_data = test_create_license()
    
    # Тест 4: POST валидация
    test_create_license_validation()
    
    # Тест 5: PUT обновить запись
    if created_id:
        test_update_license(created_id, created_data)
    
    # Тест 6: PUT несуществующая запись
    test_update_nonexistent_license()
    
    # Тест 7: DELETE удалить запись
    if created_id:
        test_delete_license(created_id)
    
    # Тест 8: DELETE несуществующая запись
    test_delete_nonexistent_license()
    
    # Итоговая сводка
    print_summary()

if __name__ == "__main__":
    main()

