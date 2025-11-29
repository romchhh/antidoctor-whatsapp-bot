from apscheduler.schedulers.background import BackgroundScheduler
from apscheduler.triggers.cron import CronTrigger
from datetime import datetime
import pytz
from utils.database import get_users_for_daily_lesson, save_user, get_lesson_by_day
from utils.whatsapp import send_text_message, send_interactive_buttons
from config import DAILY_LESSON_HOUR, DAILY_LESSON_MINUTE

# Kyiv timezone
KYIV_TZ = pytz.timezone('Europe/Kiev')

def send_daily_lessons_back():
    """Відправка щоденних уроків для курсу СПИНА"""
    print(f"[{datetime.now(KYIV_TZ)}] Запуск відправки уроків для курсу СПИНА...")
    
    users = get_users_for_daily_lesson('back')
    
    for user in users:
        phone = user[0]
        name = user[1]
        current_day = user[2]
        has_neck_access = user[3]
        
        # Наступний день курсу
        next_day = current_day + 1
        
        if next_day > 21:
            # Курс завершено
            print(f"Користувач {phone} завершив курс СПИНА")
            continue
        
        # Отримуємо урок
        lesson = get_lesson_by_day('back', next_day)
        
        if not lesson:
            print(f"❌ Урок не знайдено для дня {next_day} курсу СПИНА")
            continue
        
        title = lesson[3]
        video_url = lesson[4]
        content = lesson[5]
        
        # Формуємо повідомлення
        message = f"🎥 {title}\n\n{content}"
        if video_url and video_url.strip():
            message += f"\n\n🔗 Відео: {video_url}"
        
        try:
            send_text_message(phone, message)
            
            # Оновлюємо день курсу
            save_user(phone, course_day_back=next_day)
            
            # Якщо користувач має обидва курси, показуємо меню вибору
            if has_neck_access:
                send_interactive_buttons(
                    phone,
                    "¿Qué deseas hacer?",
                    [
                        {"id": "next_lesson_back", "title": "➡️ Siguiente (Espalda)"},
                        {"id": "next_lesson_neck", "title": "➡️ Siguiente (Cuello)"},
                        {"id": "menu", "title": "📋 Menú"}
                    ]
                )
            
            print(f"✅ Урок {next_day} відправлено користувачу {phone}")
        except Exception as e:
            print(f"❌ Помилка відправки уроку користувачу {phone}: {str(e)}")

def send_daily_lessons_neck():
    """Відправка щоденних уроків для курсу ШИЯ"""
    print(f"[{datetime.now(KYIV_TZ)}] Запуск відправки уроків для курсу ШИЯ...")
    
    users = get_users_for_daily_lesson('neck')
    
    for user in users:
        phone = user[0]
        name = user[1]
        current_day = user[2]
        has_back_access = user[3]
        
        # Наступний день курсу
        next_day = current_day + 1
        
        if next_day > 14:
            # Курс завершено
            print(f"Користувач {phone} завершив курс ШИЯ")
            continue
        
        # Отримуємо урок
        lesson = get_lesson_by_day('neck', next_day)
        
        if not lesson:
            print(f"❌ Урок не знайдено для дня {next_day} курсу ШИЯ")
            continue
        
        title = lesson[3]
        video_url = lesson[4]
        content = lesson[5]
        
        # Формуємо повідомлення
        message = f"🎥 {title}\n\n{content}"
        if video_url and video_url.strip():
            message += f"\n\n🔗 Відео: {video_url}"
        
        try:
            send_text_message(phone, message)
            
            # Оновлюємо день курсу
            save_user(phone, course_day_neck=next_day)
            
            # Якщо користувач має обидва курси, показуємо меню вибору
            if has_back_access:
                send_interactive_buttons(
                    phone,
                    "¿Qué deseas hacer?",
                    [
                        {"id": "next_lesson_back", "title": "➡️ Siguiente (Espalda)"},
                        {"id": "next_lesson_neck", "title": "➡️ Siguiente (Cuello)"},
                        {"id": "menu", "title": "📋 Menú"}
                    ]
                )
            
            print(f"✅ Урок {next_day} відправлено користувачу {phone}")
        except Exception as e:
            print(f"❌ Помилка відправки уроку користувачу {phone}: {str(e)}")

def start_scheduler():
    """Запуск scheduler для щоденної розсилки"""
    scheduler = BackgroundScheduler(timezone=KYIV_TZ)
    
    # Щоденна розсилка о 20:00 за київським часом
    scheduler.add_job(
        send_daily_lessons_back,
        CronTrigger(hour=DAILY_LESSON_HOUR, minute=DAILY_LESSON_MINUTE, timezone=KYIV_TZ),
        id='daily_lessons_back',
        name='Щоденна розсилка уроків СПИНА',
        replace_existing=True
    )
    
    scheduler.add_job(
        send_daily_lessons_neck,
        CronTrigger(hour=DAILY_LESSON_HOUR, minute=DAILY_LESSON_MINUTE, timezone=KYIV_TZ),
        id='daily_lessons_neck',
        name='Щоденна розсилка уроків ШИЯ',
        replace_existing=True
    )
    
    scheduler.start()
    print(f"✅ Scheduler запущено. Щоденна розсилка о {DAILY_LESSON_HOUR}:{DAILY_LESSON_MINUTE:02d} (Kyiv time)")
    
    return scheduler

