from celery import shared_task
from flask_mail import Message
from extensions import mail

@shared_task
def send_email_task(to_email, subject, body):
    try:
        msg = Message(subject=subject, recipients=[to_email])
        msg.body = body
        mail.send(msg)
    except Exception as e:
        print(f"Failed to send email to {to_email}: {str(e)}")