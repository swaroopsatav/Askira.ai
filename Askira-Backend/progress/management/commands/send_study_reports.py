# progress/management/commands/send_study_reports.py

from django.core.management.base import BaseCommand
from django.contrib.auth.models import User
from django.utils import timezone
from progress.models import StudySession, ChallengeCompletion, UserChallenge, ChallengeProgress
from django.core.mail import EmailMessage
from django.template.loader import render_to_string
from xhtml2pdf import pisa
import io

class Command(BaseCommand):
    help = 'Send study reports to users via email (daily or weekly)'

    def add_arguments(self, parser):
        parser.add_argument('--frequency', type=str, choices=['daily', 'weekly'], default='daily', help='Report frequency')

    def handle(self, *args, **options):
        frequency = options['frequency']
        today = timezone.now().date()

        if frequency == 'daily':
            start_date = today
        else:
            start_date = today - timezone.timedelta(days=7)

        users = User.objects.filter(is_active=True)

        for user in users:
            sessions = StudySession.objects.filter(user=user, date__gte=start_date)
            challenges = ChallengeCompletion.objects.filter(user=user, completed_on__gte=start_date)

            user_challenges = UserChallenge.objects.filter(user=user, completed=False)
            active_challenge_data = []

            for uc in user_challenges:
                progress_entries = ChallengeProgress.objects.filter(user_challenge=uc)
                total_days = uc.challenge.total_days
                completed_days = progress_entries.filter(completed=True).count()
                percent_complete = int((completed_days / total_days) * 100) if total_days else 0

                today_entry = progress_entries.filter(date=today).first()
                today_status = "✔ Completed" if today_entry and today_entry.completed else "✘ Not Completed"

                active_challenge_data.append({
                    'name': uc.challenge.name,
                    'total_days': total_days,
                    'completed_days': completed_days,
                    'percent_complete': percent_complete,
                    'today_status': today_status,
                    'start_date': uc.start_date,
                    'end_date': uc.end_date,
                })

            if not sessions.exists() and not challenges.exists() and not active_challenge_data:
                self.stdout.write(f"Skipping {user.username} - No data")
                continue

            html = render_to_string('progress/report_template.html', {
                'user': user,
                'sessions': sessions,
                'challenges': challenges,
                'active_challenges': active_challenge_data,
                'report_type': frequency,
                'report_date': today,
            })

            buffer = io.BytesIO()
            pisa.CreatePDF(io.StringIO(html), dest=buffer)
            buffer.seek(0)

            email = EmailMessage(
                subject=f"Your {frequency.capitalize()} Study Report",
                body=f"Hello {user.username},\n\nPlease find attached your {frequency} study report.",
                to=[user.email]
            )
            email.attach(f'study_report_{frequency}.pdf', buffer.read(), 'application/pdf')
            email.send()

            self.stdout.write(self.style.SUCCESS(f"Report sent to {user.email}"))
