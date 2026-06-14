import aiosqlite
from typing import List, Optional, Dict, Any

DATABASE_URL = "contacts.db"

async def get_db():
    """Получение соединения с БД"""
    db = await aiosqlite.connect(DATABASE_URL)
    db.row_factory = aiosqlite.Row
    return db

async def init_db():
    """Инициализация базы данных: создание таблицы"""
    db = await get_db()
    await db.execute('''
        CREATE TABLE IF NOT EXISTS contacts (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            phone TEXT,
            email TEXT,
            category TEXT DEFAULT 'Личное'
        )
    ''')
    
    # Добавляем пару тестовых записей, если таблица пустая
    cursor = await db.execute('SELECT COUNT(*) as count FROM contacts')
    row = await cursor.fetchone()
    count = row['count'] if row else 0
    
    if count == 0:
        test_contacts = [
            ('Иван Петров', '+7 (123) 456-78-90', 'ivan@example.com', 'Работа'),
            ('Мария Сидорова', '+7 (987) 654-32-10', 'maria@example.com', 'Личное'),
            ('Алексей Иванов', '+7 (555) 123-45-67', 'alexey@example.com', 'Друзья')
        ]
        await db.executemany(
            'INSERT INTO contacts (name, phone, email, category) VALUES (?, ?, ?, ?)',
            test_contacts
        )
    
    await db.commit()
    await db.close()

async def get_all_contacts():
    db = await get_db()
    cursor = await db.execute('SELECT * FROM contacts ORDER BY name')
    rows = await cursor.fetchall()
    await db.close()
    return [dict(row) for row in rows]

async def get_contact_by_id(contact_id: int) -> Optional[Dict[str, Any]]:
    """Получить контакт по ID"""
    db = await get_db()
    cursor = await db.execute('SELECT * FROM contacts WHERE id = ?', (contact_id,))
    contact = await cursor.fetchone()
    await db.close()
    return dict(contact) if contact else None

async def create_contact(name: str, phone: str, email: str, category: str) -> int:
    """Создать новый контакт"""
    db = await get_db()
    cursor = await db.execute(
        'INSERT INTO contacts (name, phone, email, category) VALUES (?, ?, ?, ?)',
        (name, phone, email, category)
    )
    await db.commit()
    contact_id = cursor.lastrowid
    await db.close()
    return contact_id

async def update_contact(contact_id: int, name: str, phone: str, email: str, category: str):
    """Обновить контакт"""
    db = await get_db()
    await db.execute(
        'UPDATE contacts SET name = ?, phone = ?, email = ?, category = ? WHERE id = ?',
        (name, phone, email, category, contact_id)
    )
    await db.commit()
    await db.close()

async def delete_contact(contact_id: int):
    """Удалить контакт"""
    db = await get_db()
    await db.execute('DELETE FROM contacts WHERE id = ?', (contact_id,))
    await db.commit()
    await db.close()

async def check_db():
    """Проверка работоспособности БД и вывод информации"""
    try:
        db = await get_db()
        cursor = await db.execute("SELECT name FROM sqlite_master WHERE type='table' AND name='contacts'")
        table_exists = await cursor.fetchone()
        
        if table_exists:
            cursor = await db.execute("SELECT COUNT(*) as count FROM contacts")
            count = await cursor.fetchone()
            print(f"✅ База данных работает! Таблица 'contacts' существует. Записей: {count['count']}")
        else:
            print("❌ Таблица 'contacts' не найдена")
            
        await db.close()
        return True
    except Exception as e:
        print(f"❌ Ошибка при проверке БД: {e}")
        return False
    
async def search_contacts(query: str) -> List[Dict[str, Any]]:
    """Поиск контактов по имени, телефону или email"""
    db = await get_db()
    search_pattern = f"%{query}%"
    cursor = await db.execute(
        """SELECT * FROM contacts 
           WHERE name LIKE ? OR phone LIKE ? OR email LIKE ? 
           ORDER BY name""",
        (search_pattern, search_pattern, search_pattern)
    )
    rows = await cursor.fetchall()
    await db.close()
    return [dict(row) for row in rows]