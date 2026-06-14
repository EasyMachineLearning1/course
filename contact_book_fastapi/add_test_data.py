import sqlite3

def add_test_data():
    conn = sqlite3.connect('contacts.db')
    cursor = conn.cursor()
    
    test_contacts = [
        # Рабочие контакты
        ('Анна Смирнова', '+7 (916) 123-45-67', 'anna.smirnova@company.ru', 'Работа'),
        ('Дмитрий Козлов', '+7 (495) 987-65-43', 'd.kozlov@corp.com', 'Работа'),
        ('Елена Воронова', '+7 (812) 555-12-34', 'e.voronova@firm.ru', 'Работа'),
        ('Сергей Морозов', '+7 (921) 777-88-99', 'morozov@business.ru', 'Работа'),
        
        # Личные контакты
        ('Татьяна Петрова', '+7 (903) 444-55-66', 'tania.p@mail.ru', 'Личное'),
        ('Андрей Соколов', '+7 (909) 222-33-44', 'andrey.sokolov@gmail.com', 'Личное'),
        ('Мария Лебедева', '+7 (911) 888-99-00', 'mashal@yandex.ru', 'Личное'),
        ('Илья Новиков', '+7 (964) 333-22-11', 'novikov.i@bk.ru', 'Личное'),
        ('Ольга Федорова', '+7 (905) 666-77-88', 'fedoro_o@inbox.ru', 'Личное'),
        
        # Друзья
        ('Максим Волков', '+7 (926) 111-22-33', 'volkov.max@icloud.com', 'Друзья'),
        ('Юлия Кузнецова', '+7 (977) 444-55-66', 'julia.k@hotmail.com', 'Друзья'),
        ('Алексей Попов', '+7 (985) 777-88-99', 'popov.a@outlook.com', 'Друзья'),
        ('Наталья Соловьева', '+7 (951) 222-33-44', 'soloveva_n@rambler.ru', 'Друзья'),
        ('Константин Орлов', '+7 (902) 555-66-77', 'orlov.k@list.ru', 'Друзья'),
    ]
    
    cursor.executemany('''
        INSERT INTO contacts (name, phone, email, category) 
        VALUES (?, ?, ?, ?)
    ''', test_contacts)
    
    conn.commit()
    conn.close()
    print(f"✅ Добавлено {len(test_contacts)} контактов!")

if __name__ == "__main__":
    add_test_data()