from celery import shared_task
from accounts.services import send_email


@shared_task
def send_email_task(subject, from_email, to_emails, template, context):
    send_email(subject, from_email, to_emails, template, context)
    return f"E-mail send to {to_emails}"