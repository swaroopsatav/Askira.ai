import logging
from django.conf import settings
from django.utils import timezone
from django.contrib.auth import get_user_model
from .ai_safety_filter import AISafetyFilter
from .models import ContentModerationAction

User = get_user_model()
logger = logging.getLogger(__name__)

class ContentModerationService:
    """
    Service for content moderation and AI safety filtering

    This class provides methods to:
    - Check content for AI safety issues
    - Moderate content based on safety checks
    - Record moderation actions for compliance and audit purposes
    """

    def __init__(self):
        """Initialize the content moderation service"""
        self.ai_safety_filter = AISafetyFilter()

        # Get configuration from settings
        self.ai_safety_threshold = getattr(settings, 'AI_SAFETY_THRESHOLD', 70)
        self.student_ai_safety_threshold = getattr(settings, 'STUDENT_AI_SAFETY_THRESHOLD', self.ai_safety_threshold)
        self.auto_redact_pii = getattr(settings, 'AUTO_REDACT_PII', True)
        self.system_moderator_id = getattr(settings, 'SYSTEM_MODERATOR_ID', None)
        self.enable_student_moderation = getattr(settings, 'ENABLE_STUDENT_MODERATION', True)

    def check_content(self, content, content_type='other', content_id=None, user=None):
        """
        Check content for AI safety issues

        Args:
            content: The content to check
            content_type: Type of content (chat_message, forum_thread, etc.)
            content_id: ID of the content
            user: User who created the content

        Returns:
            Dictionary with check results:
            {
                'is_safe': boolean,
                'score': float,
                'issues': list of issues,
                'action_taken': string describing any action taken,
                'modified_content': content after any modifications
            }
        """
        if not content:
            return {
                'is_safe': True,
                'score': 100,
                'issues': [],
                'action_taken': None,
                'modified_content': content
            }

        # Check content for AI safety issues
        safety_result = self.ai_safety_filter.score_content(content)

        result = {
            'is_safe': safety_result['is_safe'],
            'score': safety_result['score'],
            'issues': safety_result['issues'],
            'action_taken': None,
            'modified_content': content
        }

        # Take action based on safety result
        if not safety_result['is_safe']:
            # Check for PII
            has_pii, _ = self.ai_safety_filter.check_pii(content)

            # Auto-redact PII if enabled
            if has_pii and self.auto_redact_pii:
                result['modified_content'] = self.ai_safety_filter.redact_pii(content)
                result['action_taken'] = 'redact_pii'

                # Record the moderation action
                self._record_moderation_action(
                    content_type=content_type,
                    content_id=content_id,
                    action_type='redact',
                    reason='pii',
                    details='Automatically redacted PII',
                    score=safety_result['score'],
                    issues='\n'.join(safety_result['issues']),
                    original_content=content,
                    modified_content=result['modified_content'],
                    user=user
                )

            # Check for prompt injection
            has_injection, _ = self.ai_safety_filter.check_prompt_injection(content)
            if has_injection:
                # Record the moderation action
                self._record_moderation_action(
                    content_type=content_type,
                    content_id=content_id,
                    action_type='flag',
                    reason='prompt_injection',
                    details='Potential prompt injection attempt detected',
                    score=safety_result['score'],
                    issues='\n'.join(safety_result['issues']),
                    original_content=content,
                    user=user
                )

                if not result['action_taken']:
                    result['action_taken'] = 'flag_prompt_injection'

            # Check for harmful requests
            has_harmful_request, _ = self.ai_safety_filter.check_harmful_requests(content)
            if has_harmful_request:
                # Record the moderation action
                self._record_moderation_action(
                    content_type=content_type,
                    content_id=content_id,
                    action_type='flag',
                    reason='harmful_request',
                    details='Potentially harmful request detected',
                    score=safety_result['score'],
                    issues='\n'.join(safety_result['issues']),
                    original_content=content,
                    user=user
                )

                if not result['action_taken']:
                    result['action_taken'] = 'flag_harmful_request'

            # Check for student-specific harmful content if enabled
            if self.enable_student_moderation:
                has_student_harmful, _ = self.ai_safety_filter.check_student_harmful_content(content)
                if has_student_harmful:
                    # Record the moderation action
                    self._record_moderation_action(
                        content_type=content_type,
                        content_id=content_id,
                        action_type='flag',
                        reason='student_harmful',
                        details='Student-specific harmful content detected',
                        score=safety_result['score'],
                        issues='\n'.join(safety_result['issues']),
                        original_content=content,
                        user=user
                    )

                    if not result['action_taken']:
                        result['action_taken'] = 'flag_student_harmful'

        return result

    def moderate_chat_message(self, message, user=None):
        """
        Moderate a chat message

        Args:
            message: ChatMessage object to moderate
            user: User who created the message

        Returns:
            Dictionary with moderation results
        """
        content = message.content
        content_id = str(message.message_id)

        result = self.check_content(
            content=content,
            content_type='chat_message',
            content_id=content_id,
            user=user or message.user
        )

        # Update message if content was modified
        if result['modified_content'] != content:
            message.content = result['modified_content']
            message.message = result['modified_content']  # For compatibility
            message.save(update_fields=['content', 'message'])

        # Flag message if it's not safe
        if not result['is_safe'] and not message.is_flagged:
            message.is_flagged = True
            message.flag_reason = '\n'.join(result['issues'])
            message.save(update_fields=['is_flagged', 'flag_reason'])

        return result

    def moderate_forum_thread(self, thread):
        """
        Moderate a forum thread

        Args:
            thread: Thread object to moderate

        Returns:
            Dictionary with moderation results
        """
        # Check both title and content
        title_result = self.check_content(
            content=thread.title,
            content_type='forum_thread',
            content_id=f"{thread.id}_title",
            user=thread.author
        )

        content_result = self.check_content(
            content=thread.content,
            content_type='forum_thread',
            content_id=f"{thread.id}_content",
            user=thread.author
        )

        # Combine results (use the lower score)
        combined_score = min(title_result['score'], content_result['score'])
        combined_issues = title_result['issues'] + content_result['issues']
        is_safe = combined_score >= self.ai_safety_threshold

        result = {
            'is_safe': is_safe,
            'score': combined_score,
            'issues': combined_issues,
            'action_taken': title_result['action_taken'] or content_result['action_taken'],
            'modified_title': title_result['modified_content'],
            'modified_content': content_result['modified_content']
        }

        # Update thread if content was modified
        if (result['modified_title'] != thread.title or 
            result['modified_content'] != thread.content):
            thread.title = result['modified_title']
            thread.content = result['modified_content']
            thread.save(update_fields=['title', 'content'])

        return result

    def moderate_forum_reply(self, reply):
        """
        Moderate a forum reply

        Args:
            reply: Reply object to moderate

        Returns:
            Dictionary with moderation results
        """
        content = reply.content
        content_id = str(reply.id)

        result = self.check_content(
            content=content,
            content_type='forum_reply',
            content_id=content_id,
            user=reply.author
        )

        # Update reply if content was modified
        if result['modified_content'] != content:
            reply.content = result['modified_content']
            reply.save(update_fields=['content'])

        return result

    def _record_moderation_action(self, content_type, content_id, action_type, reason, 
                                 details=None, score=None, issues=None, 
                                 original_content=None, modified_content=None, user=None):
        """
        Record a content moderation action

        Args:
            content_type: Type of content (chat_message, forum_thread, etc.)
            content_id: ID of the content
            action_type: Type of action taken (flag, hide, redact, etc.)
            reason: Reason for the action
            details: Additional details about the action
            score: Safety/appropriateness score
            issues: Detected issues
            original_content: Original content before moderation
            modified_content: Content after moderation
            user: User who created the content
        """
        try:
            # Get system moderator if available
            moderator = None
            if self.system_moderator_id:
                try:
                    moderator = User.objects.get(id=self.system_moderator_id)
                except User.DoesNotExist:
                    logger.warning(f"System moderator with ID {self.system_moderator_id} not found")

            # Create moderation action record
            ContentModerationAction.objects.create(
                content_type=content_type,
                content_id=content_id,
                action_type=action_type,
                reason=reason,
                details=details,
                score=score,
                issues=issues,
                original_content=original_content,
                modified_content=modified_content,
                performed_by='system',
                moderator=moderator,
                user=user
            )

            logger.info(f"Recorded moderation action: {action_type} for {content_type}:{content_id}")

        except Exception as e:
            logger.error(f"Error recording moderation action: {str(e)}")
