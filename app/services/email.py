import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from flask import current_app

# Для диплома используем упрощённую версию (логирование вместо реальной отправки)
# При необходимости можно подключить реальный SMTP

def send_email(to_email, subject, body):
    """Отправка email (в дипломе - заглушка, логирует)"""
    print(f"📧 [EMAIL] To: {to_email}")
    print(f"   Subject: {subject}")
    print(f"   Body: {body}")
    print("-" * 50)
    return True

def send_order_status_email(user_email, order_id, status):
    """Уведомление о смене статуса заказа"""
    status_names = {
        'подтверждён': 'подтверждён',
        'отправлен': 'отправлен со склада',
        'получен': 'получен вами',
        'закрыт': 'закрыт'
    }
    status_text = status_names.get(status, status)
    
    subject = f"Статус заказа №{order_id} изменён"
    body = f"""
    Уважаемый клиент!
    
    Статус вашего заказа №{order_id} изменён на: {status_text}
    
    Спасибо, что выбираете АвтоВАЗ-Дилер!
    
    ---
    Это автоматическое сообщение, пожалуйста, не отвечайте на него.
    """
    send_email(user_email, subject, body)

def send_repair_status_email(user_email, repair_id, status):
    """Уведомление о смене статуса ремонта"""
    status_names = {
        'принят': 'принята в работу',
        'в работе': 'в процессе выполнения',
        'готов': 'готова к выдаче',
        'закрыт': 'закрыта'
    }
    status_text = status_names.get(status, status)
    
    subject = f"Статус ремонта №{repair_id} изменён"
    body = f"""
    Уважаемый клиент!
    
    Статус вашей заявки на ремонт №{repair_id} изменён на: {status_text}
    
    Спасибо, что выбираете АвтоВАЗ-Дилер!
    
    ---
    Это автоматическое сообщение, пожалуйста, не отвечайте на него.
    """
    send_email(user_email, subject, body)