import logging
from django.utils import timezone
from django.conf import settings
from .content_filter import ContentFilter
from .moderation import ModerationService
from .models import Thread, Reply, Report

logger = logging.getLogger(__name__)

class AutoModeration:
    """
    Automated moderation system that uses content filtering to detect and handle inappropriate content
    
    This class provides methods to:
    - Automatically check new threads and replies for inappropriate content
    - Flag content for moderator review
    - Automatically hide extremely inappropriate content
    - Create reports for content that needs review
    """
    
    def __init__(self):
        """Initialize the auto moderation system"""
        self.content_filter = ContentFilter()
        
        # Get configuration from settings
        self.auto_flag_threshold = getattr(settings, 'AUTO_FLAG_THRESHOLD', 60)
        self.auto_hide_threshold = getattr(settings, 'AUTO_HIDE_THRESHOLD', 30)
        self.system_moderator_id = getattr(settings, 'SYSTEM_MODERATOR_ID', None)
    
    def check_thread(self, thread):
        """
        Check a thread for inappropriate content
        
        Args:
            thread: Thread object to check
            
        Returns:
            Dictionary with check results:
            {
                'is_appropriate': boolean,
                'score': float,
                'issues': list of issues,
                'action_taken': string describing any action taken
            }
        """
        # Check both title and content
        title_result = self.content_filter.score_content(thread.title)
        content_result = self.content_filter.score_content(thread.content)
        
        # Combine results (use the lower score)
        combined_score = min(title_result['score'], content_result['score'])
        combined_issues = title_result['issues'] + content_result['issues']
        is_appropriate = combined_score >= self.auto_flag_threshold
        
        result = {
            'is_appropriate': is_appropriate,
            'score': combined_score,
            'issues': combined_issues,
            'action_taken': None
        }
        
        # Take action based on score
        if combined_score < self.auto_hide_threshold:
            # Auto-hide extremely inappropriate content
            self._auto_hide_thread(thread, combined_issues)
            result['action_taken'] = 'auto_hide'
        elif not is_appropriate:
            # Flag for moderator review
            self._flag_thread_for_review(thread, combined_issues)
            result['action_taken'] = 'flagged'
        
        return result
    
    def check_reply(self, reply):
        """
        Check a reply for inappropriate content
        
        Args:
            reply: Reply object to check
            
        Returns:
            Dictionary with check results:
            {
                'is_appropriate': boolean,
                'score': float,
                'issues': list of issues,
                'action_taken': string describing any action taken
            }
        """
        # Check content
        content_result = self.content_filter.score_content(reply.content)
        
        is_appropriate = content_result['score'] >= self.auto_flag_threshold
        
        result = {
            'is_appropriate': is_appropriate,
            'score': content_result['score'],
            'issues': content_result['issues'],
            'action_taken': None
        }
        
        # Take action based on score
        if content_result['score'] < self.auto_hide_threshold:
            # Auto-hide extremely inappropriate content
            self._auto_hide_reply(reply, content_result['issues'])
            result['action_taken'] = 'auto_hide'
        elif not is_appropriate:
            # Flag for moderator review
            self._flag_reply_for_review(reply, content_result['issues'])
            result['action_taken'] = 'flagged'
        
        return result
    
    def _auto_hide_thread(self, thread, issues):
        """
        Automatically hide a thread due to inappropriate content
        
        Args:
            thread: Thread object to hide
            issues: List of content issues
        """
        if not self.system_moderator_id:
            logger.warning("Cannot auto-hide thread: SYSTEM_MODERATOR_ID not configured")
            return
        
        try:
            from users.models import User
            system_moderator = User.objects.get(id=self.system_moderator_id)
            
            reason = "Automatically hidden due to inappropriate content: " + "; ".join(issues)
            
            success, result = ModerationService.hide_thread(
                thread_id=thread.id,
                moderator=system_moderator,
                reason=reason
            )
            
            if success:
                logger.info(f"Auto-moderation: Thread {thread.id} hidden automatically")
            else:
                logger.error(f"Auto-moderation: Failed to hide thread {thread.id}: {result}")
                
        except User.DoesNotExist:
            logger.error(f"Auto-moderation: System moderator with ID {self.system_moderator_id} not found")
        except Exception as e:
            logger.error(f"Auto-moderation: Error hiding thread {thread.id}: {str(e)}")
    
    def _auto_hide_reply(self, reply, issues):
        """
        Automatically hide a reply due to inappropriate content
        
        Args:
            reply: Reply object to hide
            issues: List of content issues
        """
        if not self.system_moderator_id:
            logger.warning("Cannot auto-hide reply: SYSTEM_MODERATOR_ID not configured")
            return
        
        try:
            from users.models import User
            system_moderator = User.objects.get(id=self.system_moderator_id)
            
            reason = "Automatically hidden due to inappropriate content: " + "; ".join(issues)
            
            success, result = ModerationService.hide_reply(
                reply_id=reply.id,
                moderator=system_moderator,
                reason=reason
            )
            
            if success:
                logger.info(f"Auto-moderation: Reply {reply.id} hidden automatically")
            else:
                logger.error(f"Auto-moderation: Failed to hide reply {reply.id}: {result}")
                
        except User.DoesNotExist:
            logger.error(f"Auto-moderation: System moderator with ID {self.system_moderator_id} not found")
        except Exception as e:
            logger.error(f"Auto-moderation: Error hiding reply {reply.id}: {str(e)}")
    
    def _flag_thread_for_review(self, thread, issues):
        """
        Flag a thread for moderator review
        
        Args:
            thread: Thread object to flag
            issues: List of content issues
        """
        try:
            if not self.system_moderator_id:
                logger.warning("Cannot flag thread: SYSTEM_MODERATOR_ID not configured")
                return
                
            from users.models import User
            system_moderator = User.objects.get(id=self.system_moderator_id)
            
            # Create a report for this thread
            details = "Automatically flagged for review due to: " + "; ".join(issues)
            
            Report.objects.create(
                reporter=system_moderator,
                content_type='thread',
                thread=thread,
                reported_user=thread.author,
                reason='inappropriate',
                details=details,
                status='pending'
            )
            
            logger.info(f"Auto-moderation: Thread {thread.id} flagged for review")
            
        except User.DoesNotExist:
            logger.error(f"Auto-moderation: System moderator with ID {self.system_moderator_id} not found")
        except Exception as e:
            logger.error(f"Auto-moderation: Error flagging thread {thread.id}: {str(e)}")
    
    def _flag_reply_for_review(self, reply, issues):
        """
        Flag a reply for moderator review
        
        Args:
            reply: Reply object to flag
            issues: List of content issues
        """
        try:
            if not self.system_moderator_id:
                logger.warning("Cannot flag reply: SYSTEM_MODERATOR_ID not configured")
                return
                
            from users.models import User
            system_moderator = User.objects.get(id=self.system_moderator_id)
            
            # Create a report for this reply
            details = "Automatically flagged for review due to: " + "; ".join(issues)
            
            Report.objects.create(
                reporter=system_moderator,
                content_type='reply',
                reply=reply,
                thread=reply.thread,
                reported_user=reply.author,
                reason='inappropriate',
                details=details,
                status='pending'
            )
            
            logger.info(f"Auto-moderation: Reply {reply.id} flagged for review")
            
        except User.DoesNotExist:
            logger.error(f"Auto-moderation: System moderator with ID {self.system_moderator_id} not found")
        except Exception as e:
            logger.error(f"Auto-moderation: Error flagging reply {reply.id}: {str(e)}")