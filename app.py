from flask import Flask, request, jsonify, send_from_directory, send_file
from flask_cors import CORS
import sqlite3
import os
import sys

app = Flask(__name__)
CORS(app)

# Настройка для лучшей обработки ошибок
app.config['JSON_AS_ASCII'] = False
app.config['JSONIFY_PRETTYPRINT_REGULAR'] = True

DATABASE = 'driving_licenses.db'

def init_db():
    """Инициализация базы данных"""
    conn = sqlite3.connect(DATABASE)
    cursor = conn.cursor()
    
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS driving_licenses (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            full_name TEXT NOT NULL,
            birth_date TEXT NOT NULL,
            categories TEXT NOT NULL,
            issue_date TEXT,
            license_number TEXT
        )
    ''')
    
    # Добавляем тестовые данные, если таблица пустая
    cursor.execute('SELECT COUNT(*) FROM driving_licenses')
    if cursor.fetchone()[0] == 0:
        test_data = [
            ('Иванов Иван Иванович', '1990-05-15', 'B, C', '2015-06-20', '1234567890'),
            ('Петрова Мария Сергеевна', '1988-03-22', 'B', '2012-04-10', '0987654321'),
            ('Сидоров Петр Александрович', '1995-11-08', 'A, B, C, D', '2018-09-15', '5555555555'),
            ('Козлова Анна Владимировна', '1992-07-30', 'B', None, None),
            ('Морозов Дмитрий Игоревич', '1987-12-04', 'A, B', '2010-03-25', '1111111111')
        ]
        
        cursor.executemany('''
            INSERT INTO driving_licenses (full_name, birth_date, categories, issue_date, license_number)
            VALUES (?, ?, ?, ?, ?)
        ''', test_data)
    
    conn.commit()
    conn.close()

def get_db():
    """Получить соединение с базой данных"""
    conn = sqlite3.connect(DATABASE)
    conn.row_factory = sqlite3.Row
    return conn

@app.route('/')
def index():
    """Главная страница - возвращает index.html"""
    return send_file('index.html')

@app.route('/index.html')
def index_html():
    """Роут для index.html"""
    return send_file('index.html')

@app.route('/api/licenses', methods=['GET'])
def get_licenses():
    """GET - получить все водительские права"""
    try:
        # Добавляем логирование для диагностики
        print(f"[DEBUG] GET /api/licenses - начало обработки")
        
        conn = get_db()
        print(f"[DEBUG] Соединение с БД установлено")
        
        cursor = conn.cursor()
        print(f"[DEBUG] Курсор создан, выполняю запрос...")
        
        cursor.execute('SELECT * FROM driving_licenses ORDER BY id DESC')
        rows = cursor.fetchall()
        print(f"[DEBUG] Получено строк: {len(rows)}")
        
        conn.close()
        print(f"[DEBUG] Соединение закрыто")
        
        licenses = [dict(row) for row in rows]
        print(f"[DEBUG] Данные подготовлены, возвращаю ответ")
        
        return jsonify({'data': licenses})
    except Exception as e:
        print(f"[ERROR] Ошибка в get_licenses: {str(e)}")
        import traceback
        traceback.print_exc()
        return jsonify({'error': f'Ошибка сервера: {str(e)}'}), 500

@app.route('/api/licenses/<int:license_id>', methods=['GET'])
def get_license(license_id):
    """GET - получить одно водительское удостоверение по ID"""
    try:
        conn = get_db()
        cursor = conn.cursor()
        cursor.execute('SELECT * FROM driving_licenses WHERE id = ?', (license_id,))
        row = cursor.fetchone()
        conn.close()
        
        if not row:
            return jsonify({'error': 'Водительское удостоверение не найдено'}), 404
        
        return jsonify({'data': dict(row)})
    except Exception as e:
        return jsonify({'error': f'Ошибка сервера: {str(e)}'}), 500

@app.route('/api/licenses', methods=['POST'])
def create_license():
    """POST - создать новое водительское удостоверение"""
    try:
        data = request.get_json()
        
        if not data:
            return jsonify({'error': 'Отсутствует тело запроса'}), 400
        
        full_name = data.get('fullName')
        birth_date = data.get('birthDate')
        categories = data.get('categories')
        issue_date = data.get('issueDate')
        license_number = data.get('licenseNumber')
        
        if not full_name or not birth_date or not categories:
            return jsonify({'error': 'ФИО, дата рождения и категории обязательны'}), 400
        
        conn = get_db()
        cursor = conn.cursor()
        cursor.execute('''
            INSERT INTO driving_licenses (full_name, birth_date, categories, issue_date, license_number)
            VALUES (?, ?, ?, ?, ?)
        ''', (full_name, birth_date, categories, issue_date, license_number))
        
        conn.commit()
        license_id = cursor.lastrowid
        conn.close()
        
        return jsonify({'message': 'Водительское удостоверение создано', 'id': license_id}), 201
    except Exception as e:
        return jsonify({'error': f'Ошибка сервера: {str(e)}'}), 500

@app.route('/api/licenses/<int:license_id>', methods=['PUT'])
def update_license(license_id):
    """PUT - обновить водительское удостоверение"""
    try:
        data = request.get_json()
        
        if not data:
            return jsonify({'error': 'Отсутствует тело запроса'}), 400
        
        full_name = data.get('fullName')
        birth_date = data.get('birthDate')
        categories = data.get('categories')
        issue_date = data.get('issueDate')
        license_number = data.get('licenseNumber')
        
        if not full_name or not birth_date or not categories:
            return jsonify({'error': 'ФИО, дата рождения и категории обязательны'}), 400
        
        conn = get_db()
        cursor = conn.cursor()
        cursor.execute('''
            UPDATE driving_licenses 
            SET full_name = ?, birth_date = ?, categories = ?, issue_date = ?, license_number = ?
            WHERE id = ?
        ''', (full_name, birth_date, categories, issue_date, license_number, license_id))
        
        conn.commit()
        changes = cursor.rowcount
        conn.close()
        
        if changes == 0:
            return jsonify({'error': 'Водительское удостоверение не найдено'}), 404
        
        return jsonify({'message': 'Водительское удостоверение обновлено'})
    except Exception as e:
        return jsonify({'error': f'Ошибка сервера: {str(e)}'}), 500

@app.route('/api/licenses/<int:license_id>', methods=['DELETE'])
def delete_license(license_id):
    """DELETE - удалить водительское удостоверение"""
    try:
        conn = get_db()
        cursor = conn.cursor()
        cursor.execute('DELETE FROM driving_licenses WHERE id = ?', (license_id,))
        
        conn.commit()
        changes = cursor.rowcount
        conn.close()
        
        if changes == 0:
            return jsonify({'error': 'Водительское удостоверение не найдено'}), 404
        
        return jsonify({'message': 'Водительское удостоверение удалено'})
    except Exception as e:
        return jsonify({'error': f'Ошибка сервера: {str(e)}'}), 500

# Обработчик ошибок
@app.errorhandler(500)
def internal_error(error):
    return jsonify({'error': 'Внутренняя ошибка сервера'}), 500

@app.errorhandler(404)
def not_found(error):
    return jsonify({'error': 'Endpoint не найден'}), 404

if __name__ == '__main__':
    try:
        init_db()
        print('='*60)
        print('Сервер запущен на http://localhost:5000')
        print('API доступен по адресу http://localhost:5000/api/licenses')
        print('Веб-интерфейс доступен по адресу http://localhost:5000/')
        print('='*60)
        app.run(debug=True, port=5000, host='127.0.0.1')
    except Exception as e:
        print(f'Ошибка запуска сервера: {e}')

