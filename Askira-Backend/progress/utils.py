from django.core.mail import EmailMessage

def send_report_email(user, file_bytes, filename):
    email = EmailMessage(
        subject="Your Study Report",
        body="Please find attached your study report.",
        to=[user.email]
    )
    email.attach(filename, file_bytes, 'application/pdf')
    email.send()
