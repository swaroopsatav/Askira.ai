"""
Management command to apply data retention policies.

This command applies the data retention policies defined in compliance.data_retention
to various models in the system, ensuring GDPR compliance by removing or anonymizing
data that has exceeded its retention period.
"""

from django.core.management.base import BaseCommand
from django.utils import timezone
from django.conf import settings
import logging
from datetime import timedelta

from compliance.data_retention import DataRetentionManager, RETENTION_PERIODS
from compliance.models import DataExportRequest, DataDeletionRequest, DataProcessingConsent
from users.models import User
from activity_log.models import ActivityLog
from subscriptions.models import Payment
from progress.models import StudySession, StudyChallenge, Report, StudyTip
from gemini_chat.models import ChatSession, ChatMessage

logger = logging.getLogger(__name__)

class Command(BaseCommand):
    help = 'Apply data retention policies to clean up old data'

    def add_arguments(self, parser):
        parser.add_argument(
            '--dry-run',
            action='store_true',
            help='Run without making any changes (simulation mode)',
        )

    def handle(self, *args, **options):
        dry_run = options.get('dry_run', False)

        if dry_run:
            self.stdout.write(self.style.WARNING('Running in dry-run mode - no changes will be made'))

        # Apply retention policies to various models
        self.apply_retention_policies(dry_run)

        self.stdout.write(self.style.SUCCESS('Data retention policies applied successfully'))

    def apply_retention_policies(self, dry_run):
        """Apply retention policies to all relevant models"""

        # Track total records processed
        total_deleted = 0
        total_anonymized = 0

        # 1. Clean up data exports
        if not dry_run:
            count = DataRetentionManager.apply_retention_policy(
                DataExportRequest,
                'expiry_date',
                'data_exports'
            )
        else:
            cutoff_date = timezone.now() - timedelta(days=RETENTION_PERIODS['data_exports'])
            count = DataExportRequest.objects.filter(expiry_date__lt=cutoff_date).count()

        self.stdout.write(f"Would delete {count} expired data exports" if dry_run else f"Deleted {count} expired data exports")
        total_deleted += count

        # 2. Anonymize old deletion requests
        anonymize_fields = {
            'email': 'anonymized@example.com',
            'notes': 'Anonymized due to retention policy'
        }

        if not dry_run:
            count = DataRetentionManager.anonymize_data(
                DataDeletionRequest,
                anonymize_fields,
                'completion_date',
                'deletion_requests',
                {'status': 'completed'}
            )
        else:
            cutoff_date = timezone.now() - timedelta(days=RETENTION_PERIODS['deletion_requests'])
            count = DataDeletionRequest.objects.filter(
                completion_date__lt=cutoff_date,
                status='completed'
            ).count()

        self.stdout.write(f"Would anonymize {count} old deletion requests" if dry_run else f"Anonymized {count} old deletion requests")
        total_anonymized += count

        # 3. Clean up old activity logs
        if not dry_run:
            count = DataRetentionManager.apply_retention_policy(
                ActivityLog,
                'timestamp',
                'user_activity_logs'
            )
        else:
            cutoff_date = timezone.now() - timedelta(days=RETENTION_PERIODS['user_activity_logs'])
            count = ActivityLog.objects.filter(timestamp__lt=cutoff_date).count()

        self.stdout.write(f"Would delete {count} old activity logs" if dry_run else f"Deleted {count} old activity logs")
        total_deleted += count

        # 4. Anonymize old payment records (keep for financial records but remove PII)
        anonymize_fields = {
            'payment_method': 'anonymized',
            'stripe_payment_intent_id': None,
            'stripe_charge_id': None
        }

        if not dry_run:
            count = DataRetentionManager.anonymize_data(
                Payment,
                anonymize_fields,
                'created_at',
                'payment_records'
            )
        else:
            cutoff_date = timezone.now() - timedelta(days=RETENTION_PERIODS['payment_records'])
            count = Payment.objects.filter(created_at__lt=cutoff_date).count()

        self.stdout.write(f"Would anonymize {count} old payment records" if dry_run else f"Anonymized {count} old payment records")
        total_anonymized += count

        # 5. Clean up old study sessions
        if not dry_run:
            count = DataRetentionManager.apply_retention_policy(
                StudySession,
                'created_at',
                'study_sessions'
            )
        else:
            cutoff_date = timezone.now() - timedelta(days=RETENTION_PERIODS['study_sessions'])
            count = StudySession.objects.filter(created_at__lt=cutoff_date).count()

        self.stdout.write(f"Would delete {count} old study sessions" if dry_run else f"Deleted {count} old study sessions")
        total_deleted += count

        # 6. Clean up old study challenges
        if not dry_run:
            count = DataRetentionManager.apply_retention_policy(
                StudyChallenge,
                'created_at',
                'study_challenges'
            )
        else:
            cutoff_date = timezone.now() - timedelta(days=RETENTION_PERIODS['study_challenges'])
            count = StudyChallenge.objects.filter(created_at__lt=cutoff_date).count()

        self.stdout.write(f"Would delete {count} old study challenges" if dry_run else f"Deleted {count} old study challenges")
        total_deleted += count

        # 7. Clean up old study reports
        if not dry_run:
            count = DataRetentionManager.apply_retention_policy(
                Report,
                'created_at',
                'study_reports'
            )
        else:
            cutoff_date = timezone.now() - timedelta(days=RETENTION_PERIODS['study_reports'])
            count = Report.objects.filter(created_at__lt=cutoff_date).count()

        self.stdout.write(f"Would delete {count} old study reports" if dry_run else f"Deleted {count} old study reports")
        total_deleted += count

        # 8. Anonymize student notes in study sessions
        anonymize_fields = {
            'notes_encrypted': None,
        }

        if not dry_run:
            count = DataRetentionManager.anonymize_data(
                StudySession,
                anonymize_fields,
                'created_at',
                'student_notes'
            )
        else:
            cutoff_date = timezone.now() - timedelta(days=RETENTION_PERIODS['student_notes'])
            count = StudySession.objects.filter(created_at__lt=cutoff_date, notes_encrypted__isnull=False).count()

        self.stdout.write(f"Would anonymize {count} old student notes" if dry_run else f"Anonymized {count} old student notes")
        total_anonymized += count

        # 9. Clean up inactive student data
        # Find users who are students and have been inactive
        if not dry_run:
            cutoff_date = timezone.now() - timedelta(days=RETENTION_PERIODS['inactive_student_data'])
            inactive_students = User.objects.filter(
                role='student',
                last_login__lt=cutoff_date
            )

            # For each inactive student, delete their study data
            for student in inactive_students:
                session_count = StudySession.objects.filter(user=student).count()
                challenge_count = StudyChallenge.objects.filter(user=student).count()
                report_count = Report.objects.filter(user=student).count()
                chat_count = ChatSession.objects.filter(user=student).count()

                StudySession.objects.filter(user=student).delete()
                StudyChallenge.objects.filter(user=student).delete()
                Report.objects.filter(user=student).delete()
                ChatSession.objects.filter(user=student).delete()

                total_deleted += session_count + challenge_count + report_count + chat_count

                self.stdout.write(f"Deleted {session_count} sessions, {challenge_count} challenges, {report_count} reports, and {chat_count} chat sessions for inactive student {student.username}")
        else:
            cutoff_date = timezone.now() - timedelta(days=RETENTION_PERIODS['inactive_student_data'])
            inactive_students = User.objects.filter(
                role='student',
                last_login__lt=cutoff_date
            )

            inactive_count = inactive_students.count()
            session_count = StudySession.objects.filter(user__in=inactive_students).count()
            challenge_count = StudyChallenge.objects.filter(user__in=inactive_students).count()
            report_count = Report.objects.filter(user__in=inactive_students).count()
            chat_count = ChatSession.objects.filter(user__in=inactive_students).count()

            self.stdout.write(f"Would delete data for {inactive_count} inactive students: {session_count} sessions, {challenge_count} challenges, {report_count} reports, and {chat_count} chat sessions")
            total_deleted += session_count + challenge_count + report_count + chat_count

        # Summary
        self.stdout.write(self.style.SUCCESS(
            f"{'Would process' if dry_run else 'Processed'} a total of {total_deleted} records for deletion and {total_anonymized} records for anonymization"
        ))