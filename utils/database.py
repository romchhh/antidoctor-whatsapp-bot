import sqlite3
import json
from config import DB_NAME

# Database initialization
def init_db():
    conn = sqlite3.connect(DB_NAME)
    c = conn.cursor()
    
    # Users table
    c.execute('''CREATE TABLE IF NOT EXISTS users (
        phone TEXT PRIMARY KEY,
        name TEXT,
        email TEXT,
        problem_area TEXT,
        status TEXT DEFAULT 'lead',
        registration_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
        last_interaction TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
        utm_source TEXT,
        utm_medium TEXT,
        utm_campaign TEXT,
        course_day_back INTEGER DEFAULT 0,
        course_day_neck INTEGER DEFAULT 0,
        has_back_access BOOLEAN DEFAULT 0,
        has_neck_access BOOLEAN DEFAULT 0,
        payment_amount REAL DEFAULT 0,
        funnel_type TEXT DEFAULT 'long',
        tags TEXT
    )''')
    
    # Payments table
    c.execute('''CREATE TABLE IF NOT EXISTS payments (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        phone TEXT,
        amount REAL,
        currency TEXT DEFAULT 'USD',
        status TEXT,
        course TEXT,
        payment_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
        FOREIGN KEY (phone) REFERENCES users(phone)
    )''')
    
    # User states table
    c.execute('''CREATE TABLE IF NOT EXISTS user_states (
        phone TEXT PRIMARY KEY,
        state TEXT,
        data TEXT,
        FOREIGN KEY (phone) REFERENCES users(phone)
    )''')
    
    # Facebook events table
    c.execute('''CREATE TABLE IF NOT EXISTS fb_events (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        phone TEXT,
        event_name TEXT,
        event_data TEXT,
        sent BOOLEAN DEFAULT 0,
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
    )''')
    
    # Course lessons table
    c.execute('''CREATE TABLE IF NOT EXISTS lessons (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        course TEXT CHECK(course IN ('back','neck','free')) NOT NULL,
        day INTEGER NOT NULL,
        title TEXT,
        video_url TEXT,
        content TEXT,
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
        UNIQUE(course, day)
    )''')
    
    # Access grants history table
    c.execute('''CREATE TABLE IF NOT EXISTS access_grants (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        phone TEXT NOT NULL,
        course TEXT CHECK(course IN ('back','neck')) NOT NULL,
        granted_by TEXT DEFAULT 'admin',
        granted_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
        FOREIGN KEY (phone) REFERENCES users(phone)
    )''')
    
    # Bot messages table for editing through admin panel
    c.execute('''CREATE TABLE IF NOT EXISTS bot_messages (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        key TEXT UNIQUE NOT NULL,
        text_ua TEXT,
        text_es TEXT,
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
        updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
    )''')
    
    # Audit log table for change history
    c.execute('''CREATE TABLE IF NOT EXISTS audit_log (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        table_name TEXT NOT NULL,
        record_id TEXT,
        action TEXT NOT NULL,
        changed_by TEXT,
        old_values TEXT,
        new_values TEXT,
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
    )''')
    
    # Ensure lessons table schema is up to date
    ensure_lessons_schema(conn)
    ensure_users_schema(conn)
    
    # Create indexes for faster queries
    create_indexes(conn)
    
    conn.commit()
    # Seed default lessons if empty
    seed_default_lessons(conn)
    # Seed default messages if empty
    seed_default_messages(conn)
    conn.close()

# Database functions
def get_user(phone):
    conn = sqlite3.connect(DB_NAME)
    c = conn.cursor()
    c.execute('SELECT * FROM users WHERE phone = ?', (phone,))
    user = c.fetchone()
    conn.close()
    return user

def save_user(phone, **kwargs):
    conn = sqlite3.connect(DB_NAME)
    c = conn.cursor()
    
    user = get_user(phone)
    if user:
        # Update
        fields = ', '.join([f"{k} = ?" for k in kwargs.keys()])
        values = list(kwargs.values()) + [phone]
        c.execute(f'UPDATE users SET {fields}, last_interaction = CURRENT_TIMESTAMP WHERE phone = ?', values)
    else:
        # Create
        kwargs['phone'] = phone
        fields = ', '.join(kwargs.keys())
        placeholders = ', '.join(['?' for _ in kwargs])
        c.execute(f'INSERT INTO users ({fields}) VALUES ({placeholders})', list(kwargs.values()))
    
    conn.commit()
    conn.close()

def get_user_state(phone):
    conn = sqlite3.connect(DB_NAME)
    c = conn.cursor()
    c.execute('SELECT state, data FROM user_states WHERE phone = ?', (phone,))
    result = c.fetchone()
    conn.close()
    
    if result:
        return result[0], json.loads(result[1]) if result[1] else {}
    return None, {}

def set_user_state(phone, state, data=None):
    conn = sqlite3.connect(DB_NAME)
    c = conn.cursor()
    data_json = json.dumps(data) if data else '{}'
    c.execute('INSERT OR REPLACE INTO user_states (phone, state, data) VALUES (?, ?, ?)', 
              (phone, state, data_json))
    conn.commit()
    conn.close()

def log_fb_event(phone, event_name, event_data=None):
    """Log event for FB Pixel"""
    conn = sqlite3.connect(DB_NAME)
    c = conn.cursor()
    c.execute('INSERT INTO fb_events (phone, event_name, event_data) VALUES (?, ?, ?)',
              (phone, event_name, json.dumps(event_data) if event_data else '{}'))
    conn.commit()
    conn.close()

def save_payment(phone, amount, currency, status, course):
    """Save payment"""
    conn = sqlite3.connect(DB_NAME)
    c = conn.cursor()
    c.execute('INSERT INTO payments (phone, amount, currency, status, course) VALUES (?, ?, ?, ?, ?)',
              (phone, amount, currency, status, course))
    conn.commit()
    conn.close()

def update_user_admin(phone: str, *, tags: str = None, has_back_access: int = None, has_neck_access: int = None, 
                       course_day_back: int = None, course_day_neck: int = None, funnel_type: str = None):
    """Admin update of tags/access/progress."""
    conn = sqlite3.connect(DB_NAME)
    c = conn.cursor()
    fields = []
    values = []
    if tags is not None:
        fields.append('tags = ?')
        values.append(tags)
    if has_back_access is not None:
        fields.append('has_back_access = ?')
        values.append(int(bool(has_back_access)))
    if has_neck_access is not None:
        fields.append('has_neck_access = ?')
        values.append(int(bool(has_neck_access)))
    if course_day_back is not None:
        fields.append('course_day_back = ?')
        values.append(int(course_day_back))
    if course_day_neck is not None:
        fields.append('course_day_neck = ?')
        values.append(int(course_day_neck))
    if funnel_type is not None:
        fields.append('funnel_type = ?')
        values.append(funnel_type)
    if fields:
        values.append(phone)
        c.execute(f'UPDATE users SET {", ".join(fields)}, last_interaction = CURRENT_TIMESTAMP WHERE phone = ?', values)
        conn.commit()
    conn.close()
def get_all_users():
    """Get all users"""
    conn = sqlite3.connect(DB_NAME)
    c = conn.cursor()
    c.execute('SELECT * FROM users ORDER BY registration_date DESC')
    users = c.fetchall()
    conn.close()
    return users

def get_all_payments():
    """Get all payments"""
    conn = sqlite3.connect(DB_NAME)
    c = conn.cursor()
    c.execute('SELECT * FROM payments ORDER BY payment_date DESC')
    payments = c.fetchall()
    conn.close()
    return payments

# ----- COURSES / LESSONS -----
def get_lessons(course: str):
    conn = sqlite3.connect(DB_NAME)
    c = conn.cursor()
    c.execute('SELECT id, course, day, title, video_url, content, created_at FROM lessons WHERE course = ? ORDER BY day ASC', (course,))
    rows = c.fetchall()
    conn.close()
    return rows

def get_lesson_by_day(course: str, day: int):
    """Get specific lesson by course and day"""
    conn = sqlite3.connect(DB_NAME)
    c = conn.cursor()
    c.execute('SELECT id, course, day, title, video_url, content FROM lessons WHERE course = ? AND day = ?', (course, day))
    lesson = c.fetchone()
    conn.close()
    return lesson

def get_users_for_daily_lesson(course: str):
    """Get users who need to receive lesson today"""
    conn = sqlite3.connect(DB_NAME)
    c = conn.cursor()
    if course == 'back':
        # Users who have access to back course, don't have neck access (or have both, then take both courses)
        # and their back course day < 21
        c.execute('''SELECT phone, name, course_day_back, has_neck_access FROM users 
                     WHERE has_back_access = 1 AND course_day_back < 21 AND status != 'lead' ''')
    else:  # neck
        c.execute('''SELECT phone, name, course_day_neck, has_back_access FROM users 
                     WHERE has_neck_access = 1 AND course_day_neck < 14 AND status != 'lead' ''')
    users = c.fetchall()
    conn.close()
    return users

def add_lesson(course: str, day: int, title: str, video_url: str, content: str):
    conn = sqlite3.connect(DB_NAME)
    c = conn.cursor()
    c.execute('INSERT OR REPLACE INTO lessons (course, day, title, video_url, content) VALUES (?, ?, ?, ?, ?)',
              (course, day, title, video_url, content))
    conn.commit()
    conn.close()

def update_lesson(lesson_id: int, title: str, video_url: str, content: str, day: int = None):
    conn = sqlite3.connect(DB_NAME)
    c = conn.cursor()
    fields = []
    values = []
    if title is not None:
        fields.append('title = ?')
        values.append(title)
    if video_url is not None:
        # Update video_url (even if empty string - allows removing link)
        fields.append('video_url = ?')
        values.append(video_url)
    if content is not None:
        fields.append('content = ?')
        values.append(content)
    if day is not None:
        fields.append('day = ?')
        values.append(day)
    values.append(lesson_id)
    if not fields:
        conn.close()
        return
    c.execute(f'UPDATE lessons SET {", ".join(fields)} WHERE id = ?', values)
    conn.commit()
    conn.close()

def delete_lesson(lesson_id: int):
    conn = sqlite3.connect(DB_NAME)
    c = conn.cursor()
    c.execute('DELETE FROM lessons WHERE id = ?', (lesson_id,))
    conn.commit()
    conn.close()

def ensure_lessons_schema(conn: sqlite3.Connection):
    """Check lessons schema and update it if required columns are missing."""
    c = conn.cursor()
    try:
        c.execute('PRAGMA table_info(lessons)')
        cols = [row[1] for row in c.fetchall()]
        required = {'id','course','day','title','video_url','content','created_at'}
        needs_recreate = not required.issubset(set(cols))
        # Additionally check CHECK constraint on course field (should include 'free')
        if not needs_recreate:
            try:
                c.execute("SELECT sql FROM sqlite_master WHERE type='table' AND name='lessons'")
                row = c.fetchone()
                create_sql = row[0] if row else ''
                if "CHECK(course IN ('back','neck','free'))" not in (create_sql or ''):
                    needs_recreate = True
            except Exception:
                needs_recreate = True
        if needs_recreate:
            # Backup rename of old table
            c.execute('ALTER TABLE lessons RENAME TO lessons_old')
            # Create new table with correct schema
            c.execute('''CREATE TABLE IF NOT EXISTS lessons (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                course TEXT CHECK(course IN ('back','neck','free')) NOT NULL,
                day INTEGER NOT NULL,
                title TEXT,
                video_url TEXT,
                content TEXT,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                UNIQUE(course, day)
            )''')
            # Attempt to migrate data from old table if columns day/title/video_url/content existed
            try:
                c.execute('PRAGMA table_info(lessons_old)')
                old_cols = {row[1] for row in c.fetchall()}
                possible_cols = ['day','title','video_url','content']
                if 'day' in old_cols:
                    select_fields = ','.join([col for col in possible_cols if col in old_cols])
                    if select_fields:
                        if 'course' in old_cols:
                            c.execute(f'INSERT OR IGNORE INTO lessons (course, day, {select_fields}) SELECT course, day, {select_fields} FROM lessons_old')
                        else:
                            # If old course column didn't exist - assume 'back' course for compatibility
                            c.execute(f'INSERT OR IGNORE INTO lessons (course, day, {select_fields}) SELECT \"back\", day, {select_fields} FROM lessons_old')
            except Exception:
                pass
            finally:
                # Drop old table
                c.execute('DROP TABLE IF EXISTS lessons_old')
            conn.commit()
    except Exception:
        # If something went wrong, ensure main table exists correctly
        c.execute('DROP TABLE IF EXISTS lessons')
        c.execute('''CREATE TABLE lessons (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            course TEXT CHECK(course IN ('back','neck','free')) NOT NULL,
            day INTEGER NOT NULL,
            title TEXT,
            video_url TEXT,
            content TEXT,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            UNIQUE(course, day)
        )''')
        conn.commit()

def ensure_users_schema(conn: sqlite3.Connection):
    """Add missing columns to users: tags, course_day_back, course_day_neck."""
    c = conn.cursor()
    c.execute('PRAGMA table_info(users)')
    cols = [row[1] for row in c.fetchall()]
    if 'tags' not in cols:
        c.execute('ALTER TABLE users ADD COLUMN tags TEXT')
    if 'course_day_back' not in cols:
        c.execute('ALTER TABLE users ADD COLUMN course_day_back INTEGER DEFAULT 0')
    if 'course_day_neck' not in cols:
        c.execute('ALTER TABLE users ADD COLUMN course_day_neck INTEGER DEFAULT 0')
    # Migrate old course_day to course_day_back (if needed)
    if 'course_day' in cols and 'course_day_back' in cols:
        try:
            c.execute('UPDATE users SET course_day_back = course_day WHERE course_day_back = 0 AND course_day > 0')
        except:
            pass
    conn.commit()

def seed_default_lessons(conn: sqlite3.Connection):
    """Create default lessons if not yet added (courses: free, back, neck)."""
    c = conn.cursor()
    # Ensure free lessons exist even if other lessons already exist
    def upsert_if_missing(course: str, day: int, title: str, video_url: str, content: str):
        c.execute('SELECT 1 FROM lessons WHERE course = ? AND day = ?', (course, day))
        if c.fetchone() is None:
            c.execute(
                'INSERT INTO lessons (course, day, title, video_url, content) VALUES (?, ?, ?, ?, ?)',
                (course, day, title, video_url, content)
            )
            conn.commit()
    # ----- Безкоштовний універсальний урок -----
    upsert_if_missing(
        'free', 1,
        "Безкоштовне заняття — Вступ + підготовчі розтяжки",
        "https://example.com/free-lesson",
        "Виконай ці вправи сьогодні — це перший крок до здорових спини та шиї 💪"
    )
    # ----- Безкоштовні уроки по курсах (день 0) -----
    upsert_if_missing(
        'back', 0,
        "День 0 — Безкоштовне заняття (Спина)",
        "https://example.com/free-back",
        "Вступ і підготовчі розтяжки для спини. Це старт до здорової спини 💪"
    )
    upsert_if_missing(
        'neck', 0,
        "День 0 — Безкоштовне заняття (Шия)",
        "https://example.com/free-neck",
        "Вступ і базові розтяжки для шиї. Перший крок до свободи рухів 💆‍♀️"
    )
    
    # ----- Курс СПИНА (21 день) -----
    # Створюємо уроки тільки якщо їх ще немає
    for day in range(1, 22):
        c.execute('SELECT 1 FROM lessons WHERE course = ? AND day = ?', ('back', day))
        if c.fetchone() is None:
            title = f"День {day} — Урок №{day}"
            if day == 1:
                content = "Вітаємо на першому дні курсу! 💪\nСьогодні базові вправи для спини, поліпшуємо гнучкість і запускаємо тіло в роботу.\nВиконуй уважно та стеж за поставою."
            elif day == 2:
                content = "Ти чудово стартував! Продовжуємо роботу над гнучкістю спини.\n\n📦 Нагадування (до дня 10):\n1) Фітнес-резинка\n2) Пляшка води 0,5 л\n3) Палиця / швабра\nНа 19-й день — тенісний м'ячик 🎾"
            elif day == 3:
                content = "Рухайся далі — сьогодні працюємо над мобільністю хребта 💪"
            elif day == 4:
                content = "Ще один день — ще один крок до здорової спини.\n\n🎁 Бонус: безкоштовний урок з курсу «Шия без болю».\n🔥 Апсел: повна програма для шиї зі знижкою -47%."
            elif day == 5:
                content = "Половина першого тижня — класний результат! Фокус на легкості рухів."
            elif day == 6:
                content = "Ще трішки — і відчуєш свободу рухів 🙌 Закріплюємо результати."
            elif day == 7:
                content = "Тиждень позаду! 🔥 Оціни, як постава стала прямішою, а рухи — впевненішими."
            elif day == 8:
                content = "Новий тиждень — нова енергія 🌞 Зміцнюємо спину крок за кроком."
            elif day == 9:
                content = "Відчуваєш зміни? 😉 Працюємо на стійкість і силу спини."
            elif day == 10:
                content = "Десятий день — чудова відмітка 💥 Додаємо трохи інтенсивності."
            elif day == 11:
                content = "Працюємо над балансом і стабільністю рухів 🧍‍♂️"
            elif day == 12:
                content = "Рух — турбота про спину. Зміцнюємо після навантаження."
            elif day == 13:
                content = "Майже кінець блоку! Тренуємо силу спини та впевненість."
            elif day == 14:
                content = "Два тижні стабільності — це звичка 👏 Відчуй, як тіло стає сильнішим."
            elif day == 15:
                content = "Легші рухи — закріплюємо досягнення та контроль над тілом."
            elif day == 16:
                content = "Новий день програми 🌞 Регулярність = сила і стабільність."
            elif day == 17:
                content = "Це вже звичка. Йдемо до повної гнучкості та сили."
            elif day == 18:
                content = "Постава і контроль над тілом — робимо вправи максимально уважно."
            elif day == 19:
                content = "Ще два кроки до фінішу! Готуй тенісний м'ячик 🎾"
            elif day == 20:
                content = "Сильна спина, гнучке тіло, стабільний настрій 🌿"
            else:  # 21
                content = "Ти це зробив — 21 день! Закріпи результат і відчуй свободу рухів."
            c.execute(
                'INSERT INTO lessons (course, day, title, video_url, content) VALUES (?, ?, ?, ?, ?)',
                ('back', day, title, "", content)
            )
    
    # ----- Курс ШИЯ (14 днів) — створимо заглушки для редагування -----
    for day in range(1, 15):
        c.execute('SELECT 1 FROM lessons WHERE course = ? AND day = ?', ('neck', day))
        if c.fetchone() is None:
            title = f"День {day} — Клас №{day}"
            content = "Базові вправи для шиї, поступово збільшуємо амплітуду та додаємо самомасаж."
            c.execute(
                'INSERT INTO lessons (course, day, title, video_url, content) VALUES (?, ?, ?, ?, ?)',
                ('neck', day, title, "", content)
            )
    
    conn.commit()

# Функції для роботи з історією наданих доступів
def log_access_grant(phone, course, granted_by='admin'):
    """Записує факт надання доступу до курсу"""
    conn = sqlite3.connect(DB_NAME)
    c = conn.cursor()
    c.execute(
        'INSERT INTO access_grants (phone, course, granted_by) VALUES (?, ?, ?)',
        (phone, course, granted_by)
    )
    conn.commit()
    conn.close()

def get_all_access_grants():
    """Отримати всю історію наданих доступів"""
    conn = sqlite3.connect(DB_NAME)
    c = conn.cursor()
    c.execute('''
        SELECT ag.id, ag.phone, ag.course, ag.granted_by, ag.granted_at, u.name, u.email
        FROM access_grants ag
        LEFT JOIN users u ON ag.phone = u.phone
        ORDER BY ag.granted_at DESC
    ''')
    grants = c.fetchall()
    conn.close()
    return grants

def create_indexes(conn: sqlite3.Connection):
    """Створює індекси для швидших запитів"""
    c = conn.cursor()
    
    # Індекси для таблиці users
    c.execute('CREATE INDEX IF NOT EXISTS idx_users_phone ON users(phone)')
    c.execute('CREATE INDEX IF NOT EXISTS idx_users_status ON users(status)')
    c.execute('CREATE INDEX IF NOT EXISTS idx_users_email ON users(email)')
    
    # Індекси для таблиці lessons
    c.execute('CREATE INDEX IF NOT EXISTS idx_lessons_course_day ON lessons(course, day)')
    
    # Індекси для таблиці payments
    c.execute('CREATE INDEX IF NOT EXISTS idx_payments_phone ON payments(phone)')
    c.execute('CREATE INDEX IF NOT EXISTS idx_payments_phone_date ON payments(phone, payment_date)')
    c.execute('CREATE INDEX IF NOT EXISTS idx_payments_status ON payments(status)')
    
    # Індекси для таблиці fb_events
    c.execute('CREATE INDEX IF NOT EXISTS idx_fb_events_phone ON fb_events(phone)')
    c.execute('CREATE INDEX IF NOT EXISTS idx_fb_events_sent ON fb_events(sent)')
    
    # Індекси для таблиці access_grants
    c.execute('CREATE INDEX IF NOT EXISTS idx_access_grants_phone ON access_grants(phone)')
    
    conn.commit()

def seed_default_messages(conn: sqlite3.Connection):
    """Заповнює таблицю bot_messages дефолтними повідомленнями"""
    c = conn.cursor()
    
    default_messages = [
        ('welcome_message', 
         '👋 Привіт!\n\nРадий тебе бачити тут ❤️\n\nЩоб підготувати персональне заняття, давай познайомимось 👇\n\n📍 Як тебе звати?',
         '👋 ¡Hola!\n\nMe alegra verte aquí ❤️\n\nPara preparar una sesión personalizada, conozcámonos 👇\n\n📍 ¿Cómo te llamas?'),
        ('name_thanks',
         'Дякую, {name} 🌿\n\n💌 Залиш, будь ласка, свою електронну пошту — надішлю безкоштовні матеріали та бонуси.',
         'Gracias, {name} 🌿\n\n💌 Por favor, deja tu correo electrónico — te enviaré materiales gratuitos y bonificaciones.'),
        ('payment_offer_back',
         'Ти вже зробив перший крок — час закріпити результат! 🔥\n\nПознайомся з повною програмою «Здорова спина 2.0» 💪',
         'Ya diste el primer paso — ¡es hora de consolidar el resultado! 🔥\n\nConoce el programa completo «Espalda sana 2.0» 💪'),
        ('payment_offer_neck',
         'Ти вже зробив перший крок — час закріпити результат! 🔥\n\nПознайомся з повною програмою «Шия без болю» 👇',
         'Ya diste el primer paso — ¡es hora de consolidar el resultado! 🔥\n\nConoce el programa completo «Cuello sin dolor» 👇')
    ]
    
    for key, text_ua, text_es in default_messages:
        c.execute('''
            INSERT OR IGNORE INTO bot_messages (key, text_ua, text_es)
            VALUES (?, ?, ?)
        ''', (key, text_ua, text_es))
    
    conn.commit()

def get_bot_message(key: str, language: str = 'ua'):
    """Отримати повідомлення бота за ключем"""
    conn = sqlite3.connect(DB_NAME)
    c = conn.cursor()
    
    column = 'text_ua' if language == 'ua' else 'text_es'
    c.execute(f'SELECT {column} FROM bot_messages WHERE key = ?', (key,))
    result = c.fetchone()
    conn.close()
    
    return result[0] if result else None

def update_bot_message(key: str, text_ua: str = None, text_es: str = None):
    """Оновити повідомлення бота"""
    conn = sqlite3.connect(DB_NAME)
    c = conn.cursor()
    
    fields = []
    values = []
    
    if text_ua is not None:
        fields.append('text_ua = ?')
        values.append(text_ua)
    if text_es is not None:
        fields.append('text_es = ?')
        values.append(text_es)
    
    if fields:
        fields.append('updated_at = CURRENT_TIMESTAMP')
        values.append(key)
        c.execute(f'UPDATE bot_messages SET {", ".join(fields)} WHERE key = ?', values)
        conn.commit()
    
    conn.close()

def get_all_bot_messages():
    """Отримати всі повідомлення бота"""
    conn = sqlite3.connect(DB_NAME)
    c = conn.cursor()
    c.execute('SELECT id, key, text_ua, text_es, created_at, updated_at FROM bot_messages ORDER BY key')
    messages = c.fetchall()
    conn.close()
    return messages

def log_audit(table_name: str, record_id: str, action: str, changed_by: str = None, 
              old_values: dict = None, new_values: dict = None):
    """Логування змін в audit log"""
    conn = sqlite3.connect(DB_NAME)
    c = conn.cursor()
    
    c.execute('''
        INSERT INTO audit_log (table_name, record_id, action, changed_by, old_values, new_values)
        VALUES (?, ?, ?, ?, ?, ?)
    ''', (
        table_name,
        record_id,
        action,
        changed_by,
        json.dumps(old_values) if old_values else None,
        json.dumps(new_values) if new_values else None
    ))
    
    conn.commit()
    conn.close()

def get_audit_log(table_name: str = None, record_id: str = None, limit: int = 100):
    """Отримати audit log"""
    conn = sqlite3.connect(DB_NAME)
    c = conn.cursor()
    
    query = 'SELECT * FROM audit_log WHERE 1=1'
    params = []
    
    if table_name:
        query += ' AND table_name = ?'
        params.append(table_name)
    if record_id:
        query += ' AND record_id = ?'
        params.append(record_id)
    
    query += ' ORDER BY created_at DESC LIMIT ?'
    params.append(limit)
    
    c.execute(query, params)
    logs = c.fetchall()
    conn.close()
    return logs

