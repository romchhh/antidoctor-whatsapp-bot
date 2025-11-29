import time
from utils.database import (
    get_user, save_user, set_user_state, get_user_state,
    log_fb_event, save_payment, get_lesson_by_day
)
from utils.whatsapp import send_text_message, send_interactive_buttons, send_list_message
from config import COURSE_PRICE_BACK, COURSE_PRICE_NECK

def start_conversation(phone_number, funnel_type='long'):
    """Початок розмови - збір імені"""
    set_user_state(phone_number, 'waiting_name', {'funnel_type': funnel_type})
    save_user(phone_number, funnel_type=funnel_type)
    
    # FB Event: CompleteRegistration
    log_fb_event(phone_number, 'CompleteRegistration')
    
    send_text_message(phone_number, 
        "👋 Привіт!\n\n"
        "Радий тебе бачити тут ❤️\n\n"
        "Щоб підготувати персональне заняття, давай познайомимось 👇\n\n"
        "📍 Як тебе звати?"
    )

def handle_name_input(phone_number, name):
    """Обробка введення імені"""
    save_user(phone_number, name=name)
    state, data = get_user_state(phone_number)
    set_user_state(phone_number, 'waiting_email', {'name': name, 'funnel_type': data.get('funnel_type', 'long')})
    
    send_text_message(phone_number,
        f"Дякую, {name} 🌿\n\n"
        f"💌 Залиш, будь ласка, свою електронну пошту — надішлю безкоштовні матеріали та бонуси."
    )

def handle_email_input(phone_number, email):
    """Обробка введення email"""
    save_user(phone_number, email=email, status='lead')
    
    # FB Event: Contact
    log_fb_event(phone_number, 'Contact')
    
    user = get_user(phone_number)
    name = user[1] if user else "друже"
    funnel_type = user[15] if len(user) > 15 else 'long'
    has_back_access = user[12] if len(user) > 12 else 0
    has_neck_access = user[13] if len(user) > 13 else 0
    
    # Перевіряємо чи користувач має доступ до курсів (надано адміном)
    if has_back_access or has_neck_access:
        # Користувач має доступ - запускаємо перший урок відповідного курсу
        save_user(phone_number, status='active')
        
        if has_back_access and not has_neck_access:
            # Тільки доступ до спини
            save_user(phone_number, course_day_back=1, problem_area='back')
            send_course_day_lesson(phone_number, 'back', 1)
        elif has_neck_access and not has_back_access:
            # Тільки доступ до шиї
            save_user(phone_number, course_day_neck=1, problem_area='neck')
            send_course_day_lesson(phone_number, 'neck', 1)
        else:
            # Доступ до обох курсів - даємо вибрати
            send_text_message(phone_number, 
                f"✅ Вітаю, {name}!\n\n"
                f"У тебе є доступ до обох курсів. Обери, який хочеш пройти першим:"
            )
            show_course_menu(phone_number)
        return
    
    if funnel_type == 'short':
        # Коротка воронка - одразу надаємо доступ та запускаємо день 1
        problem_area = user[3] if user else 'back'
        if problem_area == 'back':
            save_user(phone_number, has_back_access=1, status='active', course_day_back=1)
            send_course_day_lesson(phone_number, 'back', 1)
        else:
            save_user(phone_number, has_neck_access=1, status='active', course_day_neck=1)
            send_course_day_lesson(phone_number, 'neck', 1)
    else:
        # Довга воронка - питаємо проблему
        set_user_state(phone_number, 'waiting_problem_choice')
        send_text_message(phone_number,
            f"Дякую, {name}! ❤️\n\n"
            f"Скажи, що турбує тебе найбільше зараз? 👇"
        )
        
        send_interactive_buttons(
            phone_number,
            "Оберіть проблемну зону:",
            [
                {"id": "problem_back", "title": "1️⃣ Спина"},
                {"id": "problem_neck", "title": "2️⃣ Шия / головні болі"}
            ]
        )

def handle_problem_choice(phone_number, problem_area):
    """Обробка вибору проблемної зони"""
    save_user(phone_number, problem_area=problem_area)
    user = get_user(phone_number)
    funnel_type = user[15] if len(user) > 15 else 'long'
    
    if funnel_type == 'long':
        send_free_lesson(phone_number)
    else:
        # Коротка воронка - одразу день 1
        start_course_day_1(phone_number, problem_area)

def send_free_lesson(phone_number):
    """Безкоштовне заняття (однаковий урок для всіх)"""
    set_user_state(phone_number, 'free_lesson_sent')
    
    # FB Event: ViewContent
    log_fb_event(phone_number, 'ViewContent')
    
    # Вибір курсу для безкоштовного уроку залежно від проблемної зони
    user = get_user(phone_number)
    problem_course = (user[3] if user and user[3] in ('back','neck') else 'back')
    # Безкоштовний урок курсу — день 0
    lesson = get_lesson_by_day(problem_course, 0)
    if lesson:
        title = lesson[3] or "Безкоштовне заняття"
        send_text_message(phone_number,
            f"🎁 {title}\n\n"
            f"Готове до перегляду!"
        )
    else:
        send_text_message(phone_number,
            f"🎁 Твоє безкоштовне заняття вже готове!\n\n"
            f"🔻 «Вступ + підготовчі розтяжки» 🔻"
        )
    
    send_interactive_buttons(
        phone_number,
        "☝️ Виконай вправи сьогодні й відчуй, як тіло звільняється від напруги.\n\n"
        "Це перший крок до здорових спини та шиї 💪",
        [
            {"id": "watch_free_lesson", "title": "🎥 Дивитись заняття"}
        ]
    )

def send_payment_offer_back(phone_number):
    """Пропозиція оплати курсу СПИНА"""
    set_user_state(phone_number, 'payment_offer_back')
    
    # FB Event: AddToCart
    log_fb_event(phone_number, 'AddToCart', {'value': COURSE_PRICE_BACK / 20.0, 'currency': 'USD'})
    
    send_text_message(phone_number,
        "Ти вже зробив перший крок — час закріпити результат! 🔥\n\n"
        "Познайомся з повною програмою «Здорова спина 2.0» 💪\n\n"
        "📌 21 день тренувань — лише ~25 хв на день, щоб повернути свободу рухів.\n\n"
        "🎯 Працюємо з причинами, не лише симптомами.\n\n"
        "🎁 Доступ назавжди + 21-денна гарантія повернення.\n\n"
        f"👉 Ціна: {COURSE_PRICE_BACK} MXN (замість 750 MXN)\n"
        f"💵 Сума до сплати: {COURSE_PRICE_BACK} MXN\n\n"
        "Натисни нижче, щоб продовжити 👇"
    )
    
    send_interactive_buttons(
        phone_number,
        "Обери опцію:",
        [
            {"id": "pay_course_back", "title": "💳 Оплатити курс"},
            {"id": "test_pay_back", "title": "🧪 Тест-оплата"},
            {"id": "later", "title": "⏰ Пізніше"}
        ]
    )

def send_payment_offer_neck(phone_number):
    """Пропозиція оплати курсу ШИЯ"""
    set_user_state(phone_number, 'payment_offer_neck')
    
    # FB Event: AddToCart
    log_fb_event(phone_number, 'AddToCart', {'value': COURSE_PRICE_NECK / 20.0, 'currency': 'USD'})
    
    send_text_message(phone_number,
        "Ти вже зробив перший крок — час закріпити результат! 🔥\n\n"
        "Познайомся з повною програмою «Шия без болю» 👇\n\n"
        "📌 Включає:\n"
        "– 14 днів тренувань для відновлення м’язів шиї\n"
        "– Поступове збільшення інтенсивності\n"
        "– Роботу з тригерними точками та самомасаж\n\n"
        "🎯 Після курсу отримаєш:\n"
        "✅ Повну рухливість шиї\n"
        "✅ Менше напруги та головного болю\n"
        "✅ Еластичніші та сильніші м’язи\n\n"
        "💪 Доступ назавжди + 14-денна гарантія повернення\n\n"
        f"👉 Ціна: {COURSE_PRICE_NECK} MXN (замість 750 MXN)\n"
        f"💵 Сума до сплати: {COURSE_PRICE_NECK} MXN"
    )
    
    send_interactive_buttons(
        phone_number,
        "Обери:",
        [
            {"id": "pay_course_neck", "title": "💳 Придбати курс"},
            {"id": "test_pay_neck", "title": "🧪 Тест-оплата"},
            {"id": "later", "title": "⏰ Пізніше"}
        ]
    )

def process_payment(phone_number, course):
    """Обробка успішної оплати"""
    amount_mxn = COURSE_PRICE_BACK if course == 'back' else COURSE_PRICE_NECK
    amount_usd = amount_mxn / 20.0  # Approximate conversion
    
    # Оновлення статусу користувача
    user = get_user(phone_number)
    current_back = user[12] if len(user) > 12 else 0
    current_neck = user[13] if len(user) > 13 else 0
    
    if course == 'back':
        save_user(phone_number, status='paid' if not current_neck else 'active', 
                  has_back_access=1, payment_amount=user[14] + amount_mxn if len(user) > 14 else amount_mxn)
    else:
        save_user(phone_number, status='paid' if not current_back else 'active', 
                  has_neck_access=1, payment_amount=user[14] + amount_mxn if len(user) > 14 else amount_mxn)
    
    # Логування платежу
    save_payment(phone_number, amount_usd, 'USD', 'completed', course)
    
    # FB Event: Purchase
    log_fb_event(phone_number, 'Purchase', {'value': amount_usd, 'currency': 'USD'})
    
    # Перевіряємо чи юзер купив обидва курси
    user = get_user(phone_number)
    has_both = user[12] and user[13] if len(user) > 13 else False
    
    if has_both:
        send_text_message(phone_number,
            f"✅ Оплата успішна!\n\n"
            f"Сума: {amount_mxn} MXN\n\n"
            "Вітаємо у програмі Антибіль 💫\n\n"
            "Тепер ти можеш обирати свій темп — просто натисни «Наступний урок», щоб продовжити."
        )
        show_course_menu(phone_number)
    else:
        send_text_message(phone_number,
            f"✅ Оплата успішна!\n\n"
            f"Сума: {amount_mxn} MXN\n\n"
            "Вітаємо у програмі Антибіль 💫\n\n"
            "Відтепер уроки відкриватимуться щодня о 20:00."
        )
        # Відправляємо день 1 курсу
        start_course_day_1(phone_number, course)

def start_course_day_1(phone_number, course):
    """День 1 курсу після оплати"""
    if course == 'back':
        save_user(phone_number, course_day_back=1, status='active')
        send_course_day_lesson(phone_number, 'back', 1)
    else:
        save_user(phone_number, course_day_neck=1, status='active')
        send_course_day_lesson(phone_number, 'neck', 1)

def send_course_day_lesson(phone_number, course, day):
    """Відправка уроку конкретного дня"""
    lesson = get_lesson_by_day(course, day)
    
    if not lesson:
        send_text_message(phone_number, "❌ Урок не знайдено")
        return
    
    title = lesson[3]
    video_url = lesson[4]
    content = lesson[5]
    
    message = f"🎥 {title}\n\n{content}"
    if video_url and video_url.strip():
        message += f"\n\n🔗 Відео: {video_url}"
    
    send_text_message(phone_number, message)
    
    # Для апселу - пропонуємо інший курс на день 4/5
    user = get_user(phone_number)
    has_back = user[12] if len(user) > 12 else 0
    has_neck = user[13] if len(user) > 13 else 0
    
    print(f"[DEBUG] Апсел перевірка: course={course}, day={day}, has_back={has_back}, has_neck={has_neck}")
    
    will_send_upsell = False
    if course == 'back' and day == 4 and not has_neck:
        # Апсел: курс шиї
        print(f"[DEBUG] Відправка апселу на курс ШИЯ для {phone_number}")
        will_send_upsell = True
    elif course == 'neck' and day == 5 and not has_back:
        # Апсел: курс спини
        print(f"[DEBUG] Відправка апселу на курс СПИНА для {phone_number}")
        will_send_upsell = True
    
    # Показуємо кнопки навігації (апсел покаже свої кнопки пізніше)
    if not will_send_upsell:
        time.sleep(2)
        
        # Перевіряємо чи юзер має обидва курси
        if has_back and has_neck:
            send_interactive_buttons(
                phone_number,
                "Що хочеш зробити?",
                [
                    {"id": "next_lesson_back" if course == 'back' else "next_lesson_neck", "title": "➡️ Наступний урок"},
                    {"id": "my_lessons", "title": "📚 Мої уроки"},
                    {"id": "menu", "title": "📋 Меню"}
                ]
            )
        else:
            # Один курс
            next_button_id = "next_lesson_back" if course == 'back' else "next_lesson_neck"
            buttons = [
                {"id": next_button_id, "title": "➡️ Наступний урок"},
                {"id": "my_lessons", "title": "📚 Мої уроки"}
            ]
            send_interactive_buttons(
                phone_number,
                "Що хочеш зробити?",
                buttons
            )
    
    # Відправляємо апсел після кнопок навігації (якщо потрібно)
    if will_send_upsell:
        time.sleep(5)
        if course == 'back' and day == 4 and not has_neck:
            send_upsell_neck(phone_number)
        elif course == 'neck' and day == 5 and not has_back:
            send_upsell_back(phone_number)

def send_upsell_back(phone_number):
    """Апсел для курсу СПИНА (після 5го дня ШИЇ)"""
    send_text_message(phone_number,
        "🎁 Бонус!\n\n"
        "Даруємо перший урок з курсу «Здорова спина» 💪\n\n"
        "Ця програма ідеально доповнює курс для шиї: пропрацюємо плечі, "
        "грудний відділ, поперек і верхню частину ніг.\n\n"
        "🔗 [Переглянути бонусний урок]"
    )
    time.sleep(3)
    send_text_message(phone_number,
        "🔥 Хочеш отримати повний курс «Здорова спина» зі знижкою 47%?\n\n"
        "11 років практики, понад 11 000 клієнтів — увесь досвід в одному курсі.\n\n"
        "✅ Прокидатись без болю\n"
        "✅ Рухатись без обмежень\n"
        "✅ Легкість у кожному русі"
    )
    send_interactive_buttons(
        phone_number,
        "Обери:",
        [
            {"id": "pay_course_back_upsell", "title": "💳 Приєднатись до курсу"},
            {"id": "no_thanks", "title": "❌ Ні, дякую"},
            {"id": "my_lessons", "title": "📚 Мої уроки"}
        ]
    )

def send_upsell_neck(phone_number):
    """Апсел для курсу ШИЯ (після 4го дня СПИНИ)"""
    send_text_message(phone_number,
        "🎁 Бонус!\n\n"
        "Ми підготували подарунок: безкоштовне заняття з курсу «Шия без болю».\n\n"
        "Воно допоможе зняти напругу в плечах та покращити кровообіг 💆‍♀️\n\n"
        "🔗 [Переглянути бонус]"
    )
    time.sleep(3)
    send_text_message(phone_number,
        "🔥 Хочеш отримати повну програму для шиї зі знижкою 47%?\n\n"
        "Понад 2400 людей відновили рухливість шиї всього за 14 днів."
    )
    send_interactive_buttons(
        phone_number,
        "Обери:",
        [
            {"id": "pay_course_neck_upsell", "title": "💳 Отримати курс"},
            {"id": "no_thanks", "title": "❌ Ні, дякую"},
            {"id": "my_lessons", "title": "📚 Мої уроки"}
        ]
    )

def show_course_menu(phone_number):
    """Меню для користувачів з двома курсами"""
    send_interactive_buttons(
        phone_number,
        "📚 Обери курс:",
        [
            {"id": "course_back", "title": "🔹 Курс: Спина"},
            {"id": "course_neck", "title": "🔸 Курс: Шия"}
        ]
    )

def show_my_lessons(phone_number):
    """Показати 'Мої уроки' - клавіатуру з доступними уроками"""
    user = get_user(phone_number)
    if not user:
        send_text_message(phone_number, "❌ Помилка: користувач не знайдено")
        return
    
    has_back = user[12] if len(user) > 12 else 0
    has_neck = user[13] if len(user) > 13 else 0
    day_back = user[10] if len(user) > 10 else 0
    day_neck = user[11] if len(user) > 11 else 0
    
    # Якщо користувач має обидва курси - спочатку вибір курсу
    if has_back and has_neck:
        send_interactive_buttons(
            phone_number,
            "📚 Мої уроки\n\nОбери курс:",
            [
                {"id": "my_lessons_back", "title": "🔹 Спина"},
                {"id": "my_lessons_neck", "title": "🔸 Шия"}
            ]
        )
    # Якщо тільки один курс - показуємо дні через List messages (до 10 уроків)
    elif has_back:
        # Показуємо всі дні до поточного включно (якщо день 0 - показуємо день 1)
        current_day = max(day_back, 1)
        max_day = min(current_day, 21)
        
        # Створюємо список уроків
        rows = []
        for day in range(1, max_day + 1):
            rows.append({
                "id": f"lesson_day_back_{day}",
                "title": f"День {day}"
            })
        
        # Розбиваємо на секції по 10 елементів (List messages підтримує до 10 рядків)
        sections = []
        for i in range(0, len(rows), 10):
            sections.append({
                "title": "Доступні уроки",
                "rows": rows[i:i+10]
            })
        
        send_list_message(
            phone_number,
            f"📚 Мої уроки — Курс: Спина\n\nОбери урок:",
            "Відкрити урок",
            sections
        )
    elif has_neck:
        # Показуємо всі дні до поточного включно (якщо день 0 - показуємо день 1)
        current_day = max(day_neck, 1)
        max_day = min(current_day, 14)
        
        # Створюємо список уроків
        rows = []
        for day in range(1, max_day + 1):
            rows.append({
                "id": f"lesson_day_neck_{day}",
                "title": f"День {day}"
            })
        
        # List messages підтримує до 10 рядків
        sections = []
        for i in range(0, len(rows), 10):
            sections.append({
                "title": "Доступні уроки",
                "rows": rows[i:i+10]
            })
        
        send_list_message(
            phone_number,
            f"📚 Мої уроки — Курс: Шия\n\nОбери урок:",
            "Відкрити урок",
            sections
        )
    else:
        # Немає курсів - показуємо кнопки купити
        send_interactive_buttons(
            phone_number,
            "📚 Мої уроки\n\nУ тебе поки немає доступних курсів. Обери курс для покупки:",
            [
                {"id": "pay_course_back", "title": "💳 Купити курс: Спина"},
                {"id": "pay_course_neck", "title": "💳 Купити курс: Шия"}
            ]
        )

def show_lessons_for_course(phone_number, course):
    """Показати уроки конкретного курсу через List messages"""
    user = get_user(phone_number)
    if not user:
        return
    
    if course == 'back':
        current_day = user[10] if len(user) > 10 else 0
        # Показуємо всі дні до поточного включно (якщо день 0 - показуємо день 1)
        current_day = max(current_day, 1)
        max_day = min(current_day, 21)
        course_name = "Спина"
        button_prefix = "lesson_day_back_"
    else:  # neck
        current_day = user[11] if len(user) > 11 else 0
        # Показуємо всі дні до поточного включно (якщо день 0 - показуємо день 1)
        current_day = max(current_day, 1)
        max_day = min(current_day, 14)
        course_name = "Шия"
        button_prefix = "lesson_day_neck_"
    
    # Створюємо список уроків
    rows = []
    for day in range(1, max_day + 1):
        rows.append({
            "id": f"{button_prefix}{day}",
            "title": f"День {day}"
        })
    
    # Розбиваємо на секції по 10 елементів
    sections = []
    for i in range(0, len(rows), 10):
        sections.append({
            "title": "Доступні уроки",
            "rows": rows[i:i+10]
        })
    
    send_list_message(
        phone_number,
        f"📚 Мої уроки — Курс: {course_name}\n\nОбери урок:",
        "Відкрити урок",
        sections
    )

def handle_button_click(phone_number, button_id):
    """Обробка натискання кнопок"""
    user = get_user(phone_number)
    
    if button_id == 'problem_back':
        handle_problem_choice(phone_number, 'back')
    
    elif button_id == 'problem_neck':
        handle_problem_choice(phone_number, 'neck')
    
    elif button_id == 'watch_free_lesson':
        # Відправляємо контент безкоштовного уроку з БД за проблемною зоною (день 0)
        user = get_user(phone_number)
        problem_course = (user[3] if user and user[3] in ('back','neck') else 'back')
        lesson = get_lesson_by_day(problem_course, 0)
        if lesson:
            title = lesson[3] or "Безкоштовне заняття"
            video_url = lesson[4] or ""
            content = lesson[5] or ""
            msg = f"🎥 {title}\n\n{content}"
            if video_url:
                msg += f"\n\n🔗 Посилання на відео: {video_url}"
            send_text_message(phone_number, msg)
        else:
            send_text_message(phone_number, 
                "🎥 Безкоштовне заняття:\n"
                "https://example.com/free-lesson\n\n"
                "Це твій перший крок до здоров’я! 💪"
            )
        # Затримка 10 секунд перед оффером
        time.sleep(10)
        problem = user[3] if user else 'back'
        if problem == 'back':
            send_payment_offer_back(phone_number)
        else:
            send_payment_offer_neck(phone_number)
    
    elif button_id in ['pay_course_back', 'pay_course_back_upsell']:
        # Генеруємо Stripe payment link
        send_text_message(phone_number, 
            f"💳 Для оплати використай це посилання (сума {COURSE_PRICE_BACK} MXN):\n"
            "https://buy.stripe.com/example-back\n\n"
            "Після оплати ти отримаєш миттєвий доступ до курсу.")
    
    elif button_id in ['pay_course_neck', 'pay_course_neck_upsell']:
        send_text_message(phone_number, 
            f"💳 Для оплати використай це посилання (сума {COURSE_PRICE_NECK} MXN):\n"
            "https://buy.stripe.com/example-neck\n\n"
            "Після оплати ти отримаєш миттєвий доступ до курсу.")
    
    elif button_id == 'test_pay_back':
        # Імітація успішної оплати курсу СПИНА
        process_payment(phone_number, 'back')
    
    elif button_id == 'test_pay_neck':
        # Імітація успішної оплати курсу ШИЯ
        process_payment(phone_number, 'neck')
    
    elif button_id == 'next_lesson_back':
        # Перевіряємо чи користувач має ім'я та пошту (обов'язково для користувачів з доступом)
        if not user or not user[1] or not user[2]:
            # Якщо немає імені або пошти, просимо їх ввести
            if not user or not user[1]:
                set_user_state(phone_number, 'waiting_name')
                send_text_message(phone_number, 
                    "👋 Привіт!\n\n"
                    "Я радий, що ти тут ❤️\n\n"
                    "Щоб підібрати для тебе персональне заняття, давай познайомимось 👇\n\n"
                    "📍 Як тебе звати?"
                )
            elif not user[2]:
                set_user_state(phone_number, 'waiting_email', {'name': user[1]})
                send_text_message(phone_number,
                    f"Дякую, {user[1]} 🌿\n\n"
                    f"💌 Залиш, будь ласка, свою електронну пошту — надішлю безкоштовні матеріали та бонуси."
                )
            return
        
        day_back = user[10] if len(user) > 10 else 0
        next_day = day_back + 1
        if next_day <= 21:
            save_user(phone_number, course_day_back=next_day)
            send_course_day_lesson(phone_number, 'back', next_day)
        else:
            send_text_message(phone_number, "🎉 Вітаємо! Ти завершив увесь курс «Спина»!")
    
    elif button_id == 'next_lesson_neck':
        # Перевіряємо чи користувач має ім'я та пошту (обов'язково для користувачів з доступом)
        if not user or not user[1] or not user[2]:
            # Якщо немає імені або пошти, просимо їх ввести
            if not user or not user[1]:
                set_user_state(phone_number, 'waiting_name')
                send_text_message(phone_number, 
                    "👋 Привіт!\n\n"
                    "Я радий, що ти тут ❤️\n\n"
                    "Щоб підібрати для тебе персональне заняття, давай познайомимось 👇\n\n"
                    "📍 Як тебе звати?"
                )
            elif not user[2]:
                set_user_state(phone_number, 'waiting_email', {'name': user[1]})
                send_text_message(phone_number,
                    f"Дякую, {user[1]} 🌿\n\n"
                    f"💌 Залиш, будь ласка, свою електронну пошту — надішлю безкоштовні матеріали та бонуси."
                )
            return
        
        day_neck = user[11] if len(user) > 11 else 0
        next_day = day_neck + 1
        if next_day <= 14:
            save_user(phone_number, course_day_neck=next_day)
            send_course_day_lesson(phone_number, 'neck', next_day)
        else:
            send_text_message(phone_number, "🎉 ¡Felicidades! Completaste todo el curso de Cuello!")
    
    elif button_id == 'course_back':
        day_back = user[10] if len(user) > 10 else 0
        send_text_message(phone_number, f"📚 Твій день у курсі «Спина»: {day_back}")
        send_interactive_buttons(phone_number, "Що робимо далі?", [
            {"id": "next_lesson_back", "title": "➡️ Наступний урок"},
            {"id": "menu", "title": "📋 Повернутись у меню"}
        ])
    
    elif button_id == 'course_neck':
        day_neck = user[11] if len(user) > 11 else 0
        send_text_message(phone_number, f"📚 Твій день у курсі «Шия»: {day_neck}")
        send_interactive_buttons(phone_number, "Що робимо далі?", [
            {"id": "next_lesson_neck", "title": "➡️ Наступний урок"},
            {"id": "menu", "title": "📋 Повернутись у меню"}
        ])
    
    elif button_id == 'menu':
        show_course_menu(phone_number)
    
    elif button_id == 'no_thanks':
        send_text_message(phone_number, "👍 Добре. Продовжуємо твій поточний курс.")
        time.sleep(1)
        user = get_user(phone_number)
        has_back = user[12] if user and len(user) > 12 else 0
        has_neck = user[13] if user and len(user) > 13 else 0
        
        buttons = [{"id": "my_lessons", "title": "📚 Мої уроки"}]
        if has_back and has_neck:
            buttons.append({"id": "menu", "title": "📋 Меню"})
        
        send_interactive_buttons(
            phone_number,
            "Що робимо далі?",
            buttons
        )
    
    elif button_id == 'later':
        send_text_message(phone_number, "⏰ Добре. Напиши, коли будеш готовий продовжити. 💪")
    
    elif button_id == 'my_lessons':
        show_my_lessons(phone_number)
    
    elif button_id == 'my_lessons_back':
        show_lessons_for_course(phone_number, 'back')
    
    elif button_id == 'my_lessons_neck':
        show_lessons_for_course(phone_number, 'neck')
    
    elif button_id.startswith('lesson_day_back_'):
        day = int(button_id.replace('lesson_day_back_', ''))
        send_course_day_lesson(phone_number, 'back', day)
    
    elif button_id.startswith('lesson_day_neck_'):
        day = int(button_id.replace('lesson_day_neck_', ''))
        send_course_day_lesson(phone_number, 'neck', day)

def show_main_menu(phone_number):
    """Показати головне меню"""
    user = get_user(phone_number)
    has_back = user[12] if user and len(user) > 12 else 0
    has_neck = user[13] if user and len(user) > 13 else 0
    
    # Якщо користувач має доступ, але не має імені або пошти - обов'язково просимо їх ввести
    if (has_back or has_neck) and (not user or not user[1] or not user[2]):
        if not user or not user[1]:
            set_user_state(phone_number, 'waiting_name')
            send_text_message(phone_number, 
                "👋 Привіт!\n\n"
                "Я радий, що ти тут ❤️\n\n"
                "Щоб підібрати для тебе персональне заняття, давай познайомимось 👇\n\n"
                "📍 Як тебе звати?"
            )
        elif not user[2]:
            set_user_state(phone_number, 'waiting_email', {'name': user[1]})
            send_text_message(phone_number,
                f"Дякую, {user[1]} 🌿\n\n"
                f"💌 Залиш, будь ласка, свою електронну пошту — надішлю безкоштовні матеріали та бонуси."
            )
        return
    
    # Головне меню з кнопкою "Мої уроки"
    buttons = [
        {"id": "my_lessons", "title": "📚 Мої уроки"}
    ]
    
    if has_back and has_neck:
        # Якщо обидва курси - також додаємо кнопку вибору курсу
        buttons.append({"id": "menu", "title": "📋 Вибрати курс"})
        send_interactive_buttons(
            phone_number,
            "👋 Раді бачити знову! Що робимо?",
            buttons
        )
    elif has_back or has_neck:
        # Додаємо кнопку купити інший курс
        if has_back and not has_neck:
            buttons.append({"id": "pay_course_neck", "title": "💳 Купити курс: Шия"})
        elif has_neck and not has_back:
            buttons.append({"id": "pay_course_back", "title": "💳 Купити курс: Спина"})
        
        send_interactive_buttons(
            phone_number,
            "👋 Раді бачити знову! Що робимо?",
            buttons
        )
    else:
        send_interactive_buttons(
            phone_number,
            "👋 Привіт! Схоже, поки що немає доступу до курсів.",
            [
                {"id": "my_lessons", "title": "📚 Мої уроки"}
            ]
        )
