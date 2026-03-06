"""
Management command to purge expired data according to the data retention policy.

This command identifies and purges data that has exceeded its retention period
as defined in the data retention policy.
"""

import logging
from datetime import timedelta
from django.core.management.base import BaseCommand
from django.utils import timezone
from django.db.models import Q
from django.conf import settings
from django.contrib.auth import get_user_model
from compliance.models import DataProcessingConsent, DataDeletionRequest, DataExportRequest
from activity_log.models import ActivityLog
from chats.models import ChatMessage
from forum.models import ForumPost, ForumComment
from progress.models import UserProgress

# Set up logging
logger = logging.getLogger(__name__)

User = get_user_model()

class Command(BaseCommand):
    help = 'Purges data that has exceeded its retention period'

    def add_arguments(self, parser):
        parser.add_argument(
            '--dry-run',
            action='store_true',
            help='Perform a dry run without actually deleting data',
        )

    def handle(self, *args, **options):
        dry_run = options['dry_run']
        
        if dry_run:
            self.stdout.write(self.style.WARNING('Performing dry run - no data will be deleted'))
        
        # Get current time for comparison
        now = timezone.now()
        
        # Track statistics
        stats = {
            'user_accounts': 0,
            'chat_messages': 0,
            'forum_posts': 0,
            'forum_comments': 0,
            'user_progress': 0,
            'activity_logs': 0,
            'consents': 0,
            'deletion_requests': 0,
            'export_requests': 0,
        }
        
        # Log start of purge operation
        logger.info('Starting data purge operation')
        self.stdout.write(self.style.SUCCESS('Starting data purge operation'))
        
        # Purge closed user accounts (after 7 years)
        self._purge_user_accounts(now, stats, dry_run)
        
        # Purge chat messages (after 2 years)
        self._purge_chat_messages(now, stats, dry_run)
        
        # Purge forum content (posts after 5 years, comments after 3 years)
        self._purge_forum_content(now, stats, dry_run)
        
        # Purge user progress data (after 3 years of inactivity)
        self._purge_user_progress(now, stats, dry_run)
        
        # Purge activity logs (after 2 years)
        self._purge_activity_logs(now, stats, dry_run)
        
        # Purge compliance data
        self._purge_compliance_data(now, stats, dry_run)
        
        # Log completion of purge operation
        logger.info('Data purge operation completed', extra={'stats': stats})
        
        # Output statistics
        self.stdout.write(self.style.SUCCESS('Data purge operation completed'))
        self.stdout.write('Purged data:')
        for category, count in stats.items():
            self.stdout.write(f'  {category}: {count}')
    
    def _purge_user_accounts(self, now, stats, dry_run):
        """Purge user accounts that have been inactive for the retention period"""
        # Find accounts that have been closed for more than 7 years
        retention_period = now - timedelta(days=365 * 7)
        
        # Find inactive accounts where is_active=False and updated_at < retention_period
        expired_accounts = User.objects.filter(
            is_active=False,
            updated_at__lt=retention_period
        )
        
        count = expired_accounts.count()
        if count > 0:
            self.stdout.write(f'Found {count} expired user accounts')
            
            if not dry_run:
                # Log each account being purged
                for user in expired_accounts:
                    logger.info(f'Purging user account: {user.username} (ID: {user.id})')
                
                # Delete the accounts
                expired_accounts.delete()
                
                self.stdout.write(self.style.SUCCESS(f'Purged {count} expired user accounts'))
            else:
                self.stdout.write(f'Would purge {count} expired user accounts')
            
            stats['user_accounts'] = count
    
    def _purge_chat_messages(self, now, stats, dry_run):
        """Purge chat messages that have exceeded their retention period"""
        # Chat messages are retained for 2 years
        retention_period = now - timedelta(days=365 * 2)
        
        # Find expired chat messages
        expired_messages = ChatMessage.objects.filter(
            created_at__lt=retention_period
        )
        
        count = expired_messages.count()
        if count > 0:
            self.stdout.write(f'Found {count} expired chat messages')
            
            if not dry_run:
                # Log the purge operation
                logger.info(f'Purging {count} expired chat messages')
                
                # Delete the messages
                expired_messages.delete()
                
                self.stdout.write(self.style.SUCCESS(f'Purged {count} expired chat messages'))
            else:
                self.stdout.write(f'Would purge {count} expired chat messages')
            
            stats['chat_messages'] = count
    
    def _purge_forum_content(self, now, stats, dry_run):
        """Purge forum content that has exceeded its retention period"""
        # Forum posts are retained for 5 years
        posts_retention_period = now - timedelta(days=365 * 5)
        
        # Forum comments are retained for 3 years
        comments_retention_period = now - timedelta(days=365 * 3)
        
        # Find expired forum posts
        expired_posts = ForumPost.objects.filter(
            created_at__lt=posts_retention_period
        )
        
        posts_count = expired_posts.count()
        if posts_count > 0:
            self.stdout.write(f'Found {posts_count} expired forum posts')
            
            if not dry_run:
                # Log the purge operation
                logger.info(f'Purging {posts_count} expired forum posts')
                
                # Delete the posts
                expired_posts.delete()
                
                self.stdout.write(self.style.SUCCESS(f'Purged {posts_count} expired forum posts'))
            else:
                self.stdout.write(f'Would purge {posts_count} expired forum posts')
            
            stats['forum_posts'] = posts_count
        
        # Find expired forum comments
        expired_comments = ForumComment.objects.filter(
            created_at__lt=comments_retention_period
        )
        
        comments_count = expired_comments.count()
        if comments_count > 0:
            self.stdout.write(f'Found {comments_count} expired forum comments')
            
            if not dry_run:
                # Log the purge operation
                logger.info(f'Purging {comments_count} expired forum comments')
                
                # Delete the comments
                expired_comments.delete()
                
                self.stdout.write(self.style.SUCCESS(f'Purged {comments_count} expired forum comments'))
            else:
                self.stdout.write(f'Would purge {comments_count} expired forum comments')
            
            stats['forum_comments'] = comments_count
    
    def _purge_user_progress(self, now, stats, dry_run):
        """Purge user progress data that has exceeded its retention period"""
        # User progress is retained for 3 years after last activity
        retention_period = now - timedelta(days=365 * 3)
        
        # Find expired user progress data
        expired_progress = UserProgress.objects.filter(
            updated_at__lt=retention_period
        )
        
        count = expired_progress.count()
        if count > 0:
            self.stdout.write(f'Found {count} expired user progress records')
            
            if not dry_run:
                # Log the purge operation
                logger.info(f'Purging {count} expired user progress records')
                
                # Delete the progress records
                expired_progress.delete()
                
                self.stdout.write(self.style.SUCCESS(f'Purged {count} expired user progress records'))
            else:
                self.stdout.write(f'Would purge {count} expired user progress records')
            
            stats['user_progress'] = count
    
    def _purge_activity_logs(self, now, stats, dry_run):
        """Purge activity logs that have exceeded their retention period"""
        # Activity logs are retained for 2 years
        retention_period = now - timedelta(days=365 * 2)
        
        # Find expired activity logs
        expired_logs = ActivityLog.objects.filter(
            timestamp__lt=retention_period
        )
        
        count = expired_logs.count()
        if count > 0:
            self.stdout.write(f'Found {count} expired activity logs')
            
            if not dry_run:
                # Log the purge operation
                logger.info(f'Purging {count} expired activity logs')
                
                # Delete the logs
                expired_logs.delete()
                
                self.stdout.write(self.style.SUCCESS(f'Purged {count} expired activity logs'))
            else:
                self.stdout.write(f'Would purge {count} expired activity logs')
            
            stats['activity_logs'] = count
    
    def _purge_compliance_data(self, now, stats, dry_run):
        """Purge compliance data that has exceeded its retention period"""
        # Consent records are retained for 7 years after account closure
        # Since we can't easily determine when an account was closed,
        # we'll use the consent date as a proxy and retain for 7 years
        consents_retention_period = now - timedelta(days=365 * 7)
        
        # Data deletion requests are retained for 3 years after completion
        deletion_retention_period = now - timedelta(days=365 * 3)
        
        # Data export requests are retained for 1 year after completion
        export_retention_period = now - timedelta(days=365)
        
        # Find expired consent records
        expired_consents = DataProcessingConsent.objects.filter(
            consent_date__lt=consents_retention_period
        )
        
        consents_count = expired_consents.count()
        if consents_count > 0:
            self.stdout.write(f'Found {consents_count} expired consent records')
            
            if not dry_run:
                # Log the purge operation
                logger.info(f'Purging {consents_count} expired consent records')
                
                # Delete the consent records
                expired_consents.delete()
                
                self.stdout.write(self.style.SUCCESS(f'Purged {consents_count} expired consent records'))
            else:
                self.stdout.write(f'Would purge {consents_count} expired consent records')
            
            stats['consents'] = consents_count
        
        # Find expired data deletion requests
        expired_deletion_requests = DataDeletionRequest.objects.filter(
            status='completed',
            completion_date__lt=deletion_retention_period
        )
        
        deletion_count = expired_deletion_requests.count()
        if deletion_count > 0:
            self.stdout.write(f'Found {deletion_count} expired data deletion requests')
            
            if not dry_run:
                # Log the purge operation
                logger.info(f'Purging {deletion_count} expired data deletion requests')
                
                # Delete the deletion requests
                expired_deletion_requests.delete()
                
                self.stdout.write(self.style.SUCCESS(f'Purged {deletion_count} expired data deletion requests'))
            else:
                self.stdout.write(f'Would purge {deletion_count} expired data deletion requests')
            
            stats['deletion_requests'] = deletion_count
        
        # Find expired data export requests
        expired_export_requests = DataExportRequest.objects.filter(
            status='completed',
            completion_date__lt=export_retention_period
        )
        
        export_count = expired_export_requests.count()
        if export_count > 0:
            self.stdout.write(f'Found {export_count} expired data export requests')
            
            if not dry_run:
                # Log the purge operation
                logger.info(f'Purging {export_count} expired data export requests')
                
                # Delete the export requests
                expired_export_requests.delete()
                
                self.stdout.write(self.style.SUCCESS(f'Purged {export_count} expired data export requests'))
            else:
                self.stdout.write(f'Would purge {export_count} expired data export requests')
            
            stats['export_requests'] = export_count