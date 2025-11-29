import stripe
from config import STRIPE_SECRET_KEY, STRIPE_PUBLISHABLE_KEY, COURSE_PRICE_BACK, COURSE_PRICE_NECK
from utils.database import save_payment, save_user, get_user
from bot_handlers import process_payment

# Ініціалізація Stripe
stripe.api_key = STRIPE_SECRET_KEY

def create_payment_link_back(phone_number):
    """Створити payment link для курсу СПИНА"""
    try:
        # Створюємо Checkout Session
        session = stripe.checkout.Session.create(
            payment_method_types=['card'],
            line_items=[{
                'price_data': {
                    'currency': 'mxn',
                    'product_data': {
                        'name': 'Curso Espalda Sana 2.0',
                        'description': '21 días de entrenamiento para una espalda sana',
                    },
                    'unit_amount': int(COURSE_PRICE_BACK * 100),  # Stripe використовує центи
                },
                'quantity': 1,
            }],
            mode='payment',
            success_url='https://yourwebsite.com/success?session_id={CHECKOUT_SESSION_ID}',
            cancel_url='https://yourwebsite.com/cancel',
            client_reference_id=phone_number,
            metadata={
                'phone': phone_number,
                'course': 'back'
            }
        )
        
        return session.url
    except Exception as e:
        print(f"❌ Помилка створення payment link: {str(e)}")
        return None

def create_payment_link_neck(phone_number):
    """Створити payment link для курсу ШИЯ"""
    try:
        session = stripe.checkout.Session.create(
            payment_method_types=['card'],
            line_items=[{
                'price_data': {
                    'currency': 'mxn',
                    'product_data': {
                        'name': 'Curso Cuello sin dolor',
                        'description': '14 días de entrenamiento para un cuello sin dolor',
                    },
                    'unit_amount': int(COURSE_PRICE_NECK * 100),
                },
                'quantity': 1,
            }],
            mode='payment',
            success_url='https://yourwebsite.com/success?session_id={CHECKOUT_SESSION_ID}',
            cancel_url='https://yourwebsite.com/cancel',
            client_reference_id=phone_number,
            metadata={
                'phone': phone_number,
                'course': 'neck'
            }
        )
        
        return session.url
    except Exception as e:
        print(f"❌ Помилка створення payment link: {str(e)}")
        return None

def handle_stripe_webhook(payload, sig_header):
    """Обробка Stripe webhook"""
    from config import STRIPE_WEBHOOK_SECRET
    
    try:
        event = stripe.Webhook.construct_event(
            payload, sig_header, STRIPE_WEBHOOK_SECRET
        )
    except ValueError as e:
        # Invalid payload
        print(f"❌ Invalid payload: {str(e)}")
        return False
    except stripe.error.SignatureVerificationError as e:
        # Invalid signature
        print(f"❌ Invalid signature: {str(e)}")
        return False
    
    # Обробка події checkout.session.completed
    if event['type'] == 'checkout.session.completed':
        session = event['data']['object']
        
        # Отримуємо дані про платіж
        phone = session.get('client_reference_id') or session.get('metadata', {}).get('phone')
        course = session.get('metadata', {}).get('course')
        amount = session.get('amount_total', 0) / 100  # Конвертуємо з центів
        currency = session.get('currency', 'mxn').upper()
        
        if phone and course:
            print(f"✅ Оплата успішна: {phone}, курс: {course}, сума: {amount} {currency}")
            
            # Обробляємо платіж
            process_payment(phone, course)
            
            return True
        else:
            print(f"❌ Недостатньо даних у webhook: phone={phone}, course={course}")
            return False
    
    return True

def create_payment_intent(phone_number, course, amount_mxn):
    """Створити PaymentIntent (альтернативний метод)"""
    try:
        intent = stripe.PaymentIntent.create(
            amount=int(amount_mxn * 100),
            currency='mxn',
            metadata={
                'phone': phone_number,
                'course': course
            }
        )
        return intent
    except Exception as e:
        print(f"❌ Помилка створення PaymentIntent: {str(e)}")
        return None

