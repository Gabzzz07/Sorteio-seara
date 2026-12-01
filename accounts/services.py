from django.core.mail import EmailMessage
from django.template.loader import render_to_string

def send_email(subject, from_email, to_emails, template, context):
    message = render_to_string(template, context)
    
    email = EmailMessage(
        subject,
        message,
        from_email,
        to_emails,
    )
    
    email.content_subtype = 'html'
    email.send(fail_silently=False)AS