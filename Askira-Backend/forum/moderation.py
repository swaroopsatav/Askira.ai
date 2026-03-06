import logging
from django.db import models, transaction
from django.conf import settings
from django.utils import timezone
from django.core.mail import send_mail
from django.template.loader import render_to_string
from .models import Thread, Reply, Report

logger = logging.getLogger(__name__)


class ModerationAction(models.Model):
    """
    Records moderation actions taken by moderators
    """

    ACTION_TYPES = [
        ("thread_hide", "Hide Thread"),
        ("thread_unhide", "Unhide Thread"),
        ("thread_lock", "Lock Thread"),
        ("thread_unlock", "Unlock Thread"),
        ("thread_pin", "Pin Thread"),
        ("thread_unpin", "Unpin Thread"),
        ("thread_move", "Move Thread"),
        ("reply_hide", "Hide Reply"),
        ("reply_unhide", "Unhide Reply"),
        ("user_warn", "Warn User"),
        ("user_suspend", "Suspend User"),
        ("user_ban", "Ban User"),
        ("user_unban", "Unban User"),
        ("report_resolve", "Resolve Report"),
        ("report_dismiss", "Dismiss Report"),
        ("chat_history_view", "View Chat History"),
        ("study_group_post_hide", "Hide Study Group Post"),
        ("study_group_post_unhide", "Unhide Study Group Post"),
        ("study_group_comment_hide", "Hide Study Group Comment"),
        ("study_group_comment_unhide", "Unhide Study Group Comment"),
        ("study_group_resource_hide", "Hide Study Group Resource"),
        ("study_group_resource_unhide", "Unhide Study Group Resource"),
    ]

    moderator = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="forum_moderation_actions",
        default=1,
    )
    action_type = models.CharField(
        max_length=30, choices=ACTION_TYPES, default="thread_hide"
    )
    thread = models.ForeignKey(
        "Thread",
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="moderation_actions",
        default=None,
    )
    reply = models.ForeignKey(
        "Reply",
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="moderation_actions",
        default=None,
    )
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="received_moderation_actions",
        default=None,
    )
    report = models.ForeignKey(
        "Report",
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="moderation_actions",
        default=None,
    )
    reason = models.TextField(blank=True, default="")
    notes = models.TextField(blank=True, default="")
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-created_at"]

    def __str__(self):
        return f"{self.get_action_type_display()} by {self.moderator.username} on {self.created_at.strftime('%Y-%m-%d')}"


class ModerationService:
    """
    Service class for forum moderation actions

    Provides methods for:
    - Thread moderation (hide, unhide, lock, unlock, pin, unpin)
    - Reply moderation (hide, unhide)
    - User moderation (warn, suspend, ban, unban)
    - Report handling (resolve, dismiss)
    - Chat history viewing (for moderation purposes)
    - Study group content moderation (hide/unhide posts, comments, resources)
    """

    @staticmethod
    def hide_thread(thread_id, moderator, reason=""):
        """
        Hide a thread from public view
        """
        try:
            with transaction.atomic():
                thread = Thread.objects.get(id=thread_id)
                thread.is_hidden = True
                thread.hidden_at = timezone.now()
                thread.hidden_by = moderator
                thread.hidden_reason = reason
                thread.save()

                # Record the action
                action = ModerationAction.objects.create(
                    moderator=moderator,
                    action_type="thread_hide",
                    thread=thread,
                    user=thread.author,
                    reason=reason,
                )

                # Notify the author
                ModerationService._notify_user_thread_hidden(thread, moderator, reason)

                return True, action
        except Thread.DoesNotExist:
            return False, "Thread not found"
        except Exception as e:
            logger.error(f"Error hiding thread: {str(e)}")
            return False, str(e)

    @staticmethod
    def unhide_thread(thread_id, moderator, reason=""):
        """
        Unhide a previously hidden thread
        """
        try:
            with transaction.atomic():
                thread = Thread.objects.get(id=thread_id)
                thread.is_hidden = False
                thread.hidden_at = None
                thread.hidden_by = None
                thread.hidden_reason = ""
                thread.save()

                # Record the action
                action = ModerationAction.objects.create(
                    moderator=moderator,
                    action_type="thread_unhide",
                    thread=thread,
                    user=thread.author,
                    reason=reason,
                )

                # Notify the author
                ModerationService._notify_user_thread_unhidden(thread, moderator)

                return True, action
        except Thread.DoesNotExist:
            return False, "Thread not found"
        except Exception as e:
            logger.error(f"Error unhiding thread: {str(e)}")
            return False, str(e)

    @staticmethod
    def lock_thread(thread_id, moderator, reason=""):
        """
        Lock a thread to prevent new replies
        """
        try:
            with transaction.atomic():
                thread = Thread.objects.get(id=thread_id)
                thread.is_locked = True
                thread.locked_at = timezone.now()
                thread.locked_by = moderator
                thread.locked_reason = reason
                thread.save()

                # Record the action
                action = ModerationAction.objects.create(
                    moderator=moderator,
                    action_type="thread_lock",
                    thread=thread,
                    user=thread.author,
                    reason=reason,
                )

                # Notify the author
                ModerationService._notify_user_thread_locked(thread, moderator, reason)

                return True, action
        except Thread.DoesNotExist:
            return False, "Thread not found"
        except Exception as e:
            logger.error(f"Error locking thread: {str(e)}")
            return False, str(e)

    @staticmethod
    def unlock_thread(thread_id, moderator, reason=""):
        """
        Unlock a previously locked thread
        """
        try:
            with transaction.atomic():
                thread = Thread.objects.get(id=thread_id)
                thread.is_locked = False
                thread.locked_at = None
                thread.locked_by = None
                thread.locked_reason = ""
                thread.save()

                # Record the action
                action = ModerationAction.objects.create(
                    moderator=moderator,
                    action_type="thread_unlock",
                    thread=thread,
                    user=thread.author,
                    reason=reason,
                )

                # Notify the author
                ModerationService._notify_user_thread_unlocked(thread, moderator)

                return True, action
        except Thread.DoesNotExist:
            return False, "Thread not found"
        except Exception as e:
            logger.error(f"Error unlocking thread: {str(e)}")
            return False, str(e)

    @staticmethod
    def pin_thread(thread_id, moderator, reason=""):
        """
        Pin a thread to the top of the forum
        """
        try:
            with transaction.atomic():
                thread = Thread.objects.get(id=thread_id)
                thread.is_pinned = True
                thread.pinned_at = timezone.now()
                thread.pinned_by = moderator
                thread.save()

                # Record the action
                action = ModerationAction.objects.create(
                    moderator=moderator,
                    action_type="thread_pin",
                    thread=thread,
                    user=thread.author,
                    reason=reason,
                )

                return True, action
        except Thread.DoesNotExist:
            return False, "Thread not found"
        except Exception as e:
            logger.error(f"Error pinning thread: {str(e)}")
            return False, str(e)

    @staticmethod
    def unpin_thread(thread_id, moderator, reason=""):
        """
        Unpin a previously pinned thread
        """
        try:
            with transaction.atomic():
                thread = Thread.objects.get(id=thread_id)
                thread.is_pinned = False
                thread.pinned_at = None
                thread.pinned_by = None
                thread.save()

                # Record the action
                action = ModerationAction.objects.create(
                    moderator=moderator,
                    action_type="thread_unpin",
                    thread=thread,
                    user=thread.author,
                    reason=reason,
                )

                return True, action
        except Thread.DoesNotExist:
            return False, "Thread not found"
        except Exception as e:
            logger.error(f"Error unpinning thread: {str(e)}")
            return False, str(e)

    @staticmethod
    def hide_reply(reply_id, moderator, reason=""):
        """
        Hide a reply from public view
        """
        try:
            with transaction.atomic():
                reply = Reply.objects.get(id=reply_id)
                reply.is_hidden = True
                reply.hidden_at = timezone.now()
                reply.hidden_by = moderator
                reply.hidden_reason = reason
                reply.save()

                # Record the action
                action = ModerationAction.objects.create(
                    moderator=moderator,
                    action_type="reply_hide",
                    reply=reply,
                    thread=reply.thread,
                    user=reply.author,
                    reason=reason,
                )

                # Notify the author
                ModerationService._notify_user_reply_hidden(reply, moderator, reason)

                return True, action
        except Reply.DoesNotExist:
            return False, "Reply not found"
        except Exception as e:
            logger.error(f"Error hiding reply: {str(e)}")
            return False, str(e)

    @staticmethod
    def unhide_reply(reply_id, moderator, reason=""):
        """
        Unhide a previously hidden reply
        """
        try:
            with transaction.atomic():
                reply = Reply.objects.get(id=reply_id)
                reply.is_hidden = False
                reply.hidden_at = None
                reply.hidden_by = None
                reply.hidden_reason = ""
                reply.save()

                # Record the action
                action = ModerationAction.objects.create(
                    moderator=moderator,
                    action_type="reply_unhide",
                    reply=reply,
                    thread=reply.thread,
                    user=reply.author,
                    reason=reason,
                )

                # Notify the author
                ModerationService._notify_user_reply_unhidden(reply, moderator)

                return True, action
        except Reply.DoesNotExist:
            return False, "Reply not found"
        except Exception as e:
            logger.error(f"Error unhiding reply: {str(e)}")
            return False, str(e)

    @staticmethod
    def resolve_report(report_id, moderator, resolution_notes=""):
        """
        Mark a report as resolved after taking appropriate action
        """
        try:
            with transaction.atomic():
                report = Report.objects.get(id=report_id)
                report.status = "resolved"
                report.resolved_at = timezone.now()
                report.resolved_by = moderator
                report.resolution_notes = resolution_notes
                report.save()

                # Record the action
                action = ModerationAction.objects.create(
                    moderator=moderator,
                    action_type="report_resolve",
                    report=report,
                    thread=report.thread,
                    reply=report.reply,
                    user=report.reported_user,
                    reason=report.reason,
                    notes=resolution_notes,
                )

                # Notify the reporter
                ModerationService._notify_user_report_resolved(report, moderator)

                return True, action
        except Report.DoesNotExist:
            return False, "Report not found"
        except Exception as e:
            logger.error(f"Error resolving report: {str(e)}")
            return False, str(e)

    @staticmethod
    def dismiss_report(report_id, moderator, dismissal_reason=""):
        """
        Dismiss a report as not requiring action
        """
        try:
            with transaction.atomic():
                report = Report.objects.get(id=report_id)
                report.status = "dismissed"
                report.resolved_at = timezone.now()
                report.resolved_by = moderator
                report.resolution_notes = f"Dismissed: {dismissal_reason}"
                report.save()

                # Record the action
                action = ModerationAction.objects.create(
                    moderator=moderator,
                    action_type="report_dismiss",
                    report=report,
                    thread=report.thread,
                    reply=report.reply,
                    user=report.reported_user,
                    reason=dismissal_reason,
                )

                # Notify the reporter
                ModerationService._notify_user_report_dismissed(
                    report, moderator, dismissal_reason
                )

                return True, action
        except Report.DoesNotExist:
            return False, "Report not found"
        except Exception as e:
            logger.error(f"Error dismissing report: {str(e)}")
            return False, str(e)

    # Helper methods for notifications

    @staticmethod
    def _notify_user_thread_hidden(thread, moderator, reason):
        """Send notification to user about their thread being hidden"""
        try:
            subject = "Your thread has been hidden"
            context = {
                "user": thread.author,
                "thread": thread,
                "moderator": moderator,
                "reason": reason,
                "site_name": settings.SITE_NAME,
            }
            message = render_to_string("forum/emails/thread_hidden.txt", context)
            html_message = render_to_string("forum/emails/thread_hidden.html", context)

            send_mail(
                subject=subject,
                message=message,
                from_email=settings.DEFAULT_FROM_EMAIL,
                recipient_list=[thread.author.email],
                html_message=html_message,
            )
        except Exception as e:
            logger.error(f"Error sending thread hidden notification: {str(e)}")

    @staticmethod
    def _notify_user_thread_unhidden(thread, moderator):
        """Send notification to user about their thread being unhidden"""
        try:
            subject = "Your thread has been restored"
            context = {
                "user": thread.author,
                "thread": thread,
                "moderator": moderator,
                "site_name": settings.SITE_NAME,
            }
            message = render_to_string("forum/emails/thread_unhidden.txt", context)
            html_message = render_to_string(
                "forum/emails/thread_unhidden.html", context
            )

            send_mail(
                subject=subject,
                message=message,
                from_email=settings.DEFAULT_FROM_EMAIL,
                recipient_list=[thread.author.email],
                html_message=html_message,
            )
        except Exception as e:
            logger.error(f"Error sending thread unhidden notification: {str(e)}")

    @staticmethod
    def _notify_user_thread_locked(thread, moderator, reason):
        """Send notification to user about their thread being locked"""
        try:
            subject = "Your thread has been locked"
            context = {
                "user": thread.author,
                "thread": thread,
                "moderator": moderator,
                "reason": reason,
                "site_name": settings.SITE_NAME,
            }
            message = render_to_string("forum/emails/thread_locked.txt", context)
            html_message = render_to_string("forum/emails/thread_locked.html", context)

            send_mail(
                subject=subject,
                message=message,
                from_email=settings.DEFAULT_FROM_EMAIL,
                recipient_list=[thread.author.email],
                html_message=html_message,
            )
        except Exception as e:
            logger.error(f"Error sending thread locked notification: {str(e)}")

    @staticmethod
    def _notify_user_thread_unlocked(thread, moderator):
        """Send notification to user about their thread being unlocked"""
        try:
            subject = "Your thread has been unlocked"
            context = {
                "user": thread.author,
                "thread": thread,
                "moderator": moderator,
                "site_name": settings.SITE_NAME,
            }
            message = render_to_string("forum/emails/thread_unlocked.txt", context)
            html_message = render_to_string(
                "forum/emails/thread_unlocked.html", context
            )

            send_mail(
                subject=subject,
                message=message,
                from_email=settings.DEFAULT_FROM_EMAIL,
                recipient_list=[thread.author.email],
                html_message=html_message,
            )
        except Exception as e:
            logger.error(f"Error sending thread unlocked notification: {str(e)}")

    @staticmethod
    def _notify_user_reply_hidden(reply, moderator, reason):
        """Send notification to user about their reply being hidden"""
        try:
            subject = "Your reply has been hidden"
            context = {
                "user": reply.author,
                "reply": reply,
                "thread": reply.thread,
                "moderator": moderator,
                "reason": reason,
                "site_name": settings.SITE_NAME,
            }
            message = render_to_string("forum/emails/reply_hidden.txt", context)
            html_message = render_to_string("forum/emails/reply_hidden.html", context)

            send_mail(
                subject=subject,
                message=message,
                from_email=settings.DEFAULT_FROM_EMAIL,
                recipient_list=[reply.author.email],
                html_message=html_message,
            )
        except Exception as e:
            logger.error(f"Error sending reply hidden notification: {str(e)}")

    @staticmethod
    def _notify_user_reply_unhidden(reply, moderator):
        """Send notification to user about their reply being unhidden"""
        try:
            subject = "Your reply has been restored"
            context = {
                "user": reply.author,
                "reply": reply,
                "thread": reply.thread,
                "moderator": moderator,
                "site_name": settings.SITE_NAME,
            }
            message = render_to_string("forum/emails/reply_unhidden.txt", context)
            html_message = render_to_string("forum/emails/reply_unhidden.html", context)

            send_mail(
                subject=subject,
                message=message,
                from_email=settings.DEFAULT_FROM_EMAIL,
                recipient_list=[reply.author.email],
                html_message=html_message,
            )
        except Exception as e:
            logger.error(f"Error sending reply unhidden notification: {str(e)}")

    @staticmethod
    def _notify_user_report_resolved(report, moderator):
        """Send notification to user about their report being resolved"""
        try:
            subject = "Your report has been resolved"
            context = {
                "user": report.reporter,
                "report": report,
                "moderator": moderator,
                "site_name": settings.SITE_NAME,
            }
            message = render_to_string("forum/emails/report_resolved.txt", context)
            html_message = render_to_string(
                "forum/emails/report_resolved.html", context
            )

            send_mail(
                subject=subject,
                message=message,
                from_email=settings.DEFAULT_FROM_EMAIL,
                recipient_list=[report.reporter.email],
                html_message=html_message,
            )
        except Exception as e:
            logger.error(f"Error sending report resolved notification: {str(e)}")

    @staticmethod
    def _notify_user_report_dismissed(report, moderator, reason):
        """Send notification to user about their report being dismissed"""
        try:
            subject = "Your report has been reviewed"
            context = {
                "user": report.reporter,
                "report": report,
                "moderator": moderator,
                "reason": reason,
                "site_name": settings.SITE_NAME,
            }
            message = render_to_string("forum/emails/report_dismissed.txt", context)
            html_message = render_to_string(
                "forum/emails/report_dismissed.html", context
            )

            send_mail(
                subject=subject,
                message=message,
                from_email=settings.DEFAULT_from_email,
                recipient_list=[report.reporter.email],
                html_message=html_message,
            )
        except Exception as e:
            logger.error(f"Error sending report dismissed notification: {str(e)}")

    @staticmethod
    def warn_user(user_id, moderator, reason, level="minor", details=""):
        """
        Issue a warning to a user

        Args:
            user_id: ID of the user to warn
            moderator: User object of the moderator issuing the warning
            reason: Reason for the warning
            level: Warning level (minor, moderate, severe)
            details: Additional details about the warning

        Returns:
            Tuple of (success, result)
            - If successful, result is the UserWarning object
            - If unsuccessful, result is an error message
        """
        from .models import UserWarning

        try:
            with transaction.atomic():
                from users.models import User

                user = User.objects.get(id=user_id)

                # Create the warning
                warning = UserWarning.objects.create(
                    user=user,
                    issued_by=moderator,
                    reason=reason,
                    level=level,
                    details=details,
                )

                # Record the action
                action = ModerationAction.objects.create(
                    moderator=moderator,
                    action_type="user_warn",
                    user=user,
                    reason=reason,
                    notes=f"Warning level: {level}\n{details}",
                )

                # Notify the user
                ModerationService._notify_user_warning(warning, moderator)

                return True, warning
        except User.DoesNotExist:
            return False, "User not found"
        except Exception as e:
            logger.error(f"Error warning user: {str(e)}")
            return False, str(e)

    @staticmethod
    def suspend_user(user_id, moderator, reason, end_date, details=""):
        """
        Temporarily suspend a user

        Args:
            user_id: ID of the user to suspend
            moderator: User object of the moderator issuing the suspension
            reason: Reason for the suspension
            end_date: DateTime when the suspension ends
            details: Additional details about the suspension

        Returns:
            Tuple of (success, result)
            - If successful, result is the UserSuspension object
            - If unsuccessful, result is an error message
        """
        from .models import UserSuspension

        try:
            with transaction.atomic():
                from users.models import User

                user = User.objects.get(id=user_id)

                # Create the suspension
                suspension = UserSuspension.objects.create(
                    user=user,
                    suspended_by=moderator,
                    reason=reason,
                    end_date=end_date,
                    is_active=True,
                )

                # Record the action
                action = ModerationAction.objects.create(
                    moderator=moderator,
                    action_type="user_suspend",
                    user=user,
                    reason=reason,
                    notes=f"Suspended until: {end_date}\n{details}",
                )

                # Notify the user
                ModerationService._notify_user_suspension(
                    suspension, moderator, details
                )

                return True, suspension
        except User.DoesNotExist:
            return False, "User not found"
        except Exception as e:
            logger.error(f"Error suspending user: {str(e)}")
            return False, str(e)

    @staticmethod
    def ban_user(user_id, moderator, reason, end_date=None, details=""):
        """
        Ban a user from the forum

        Args:
            user_id: ID of the user to ban
            moderator: User object of the moderator issuing the ban
            reason: Reason for the ban
            end_date: DateTime when the ban ends (None for permanent ban)
            details: Additional details about the ban

        Returns:
            Tuple of (success, result)
            - If successful, result is the UserBan object
            - If unsuccessful, result is an error message
        """
        from .models import UserBan

        try:
            with transaction.atomic():
                from users.models import User

                user = User.objects.get(id=user_id)

                # Create the ban
                ban = UserBan.objects.create(
                    user=user,
                    banned_by=moderator,
                    reason=reason,
                    end_date=end_date,
                    is_active=True,
                )

                # Record the action
                action = ModerationAction.objects.create(
                    moderator=moderator,
                    action_type="user_ban",
                    user=user,
                    reason=reason,
                    notes=f"Ban {'until: ' + str(end_date) if end_date else 'permanent'}\n{details}",
                )

                # Notify the user
                ModerationService._notify_user_ban(ban, moderator, details)

                return True, ban
        except User.DoesNotExist:
            return False, "User not found"
        except Exception as e:
            logger.error(f"Error banning user: {str(e)}")
            return False, str(e)

    @staticmethod
    def unban_user(user_id, moderator, reason=""):
        """
        Remove a ban from a user

        Args:
            user_id: ID of the user to unban
            moderator: User object of the moderator removing the ban
            reason: Reason for removing the ban

        Returns:
            Tuple of (success, result)
            - If successful, result is the updated UserBan object
            - If unsuccessful, result is an error message
        """
        from .models import UserBan

        try:
            with transaction.atomic():
                from users.models import User

                user = User.objects.get(id=user_id)

                # Find active bans for this user
                active_ban = UserBan.objects.filter(user=user, is_active=True).first()

                if not active_ban:
                    return False, "No active ban found for this user"

                # Deactivate the ban
                active_ban.is_active = False
                active_ban.save()

                # Record the action
                action = ModerationAction.objects.create(
                    moderator=moderator,
                    action_type="user_unban",
                    user=user,
                    reason=reason,
                )

                # Notify the user
                ModerationService._notify_user_unban(user, moderator, reason)

                return True, active_ban
        except User.DoesNotExist:
            return False, "User not found"
        except Exception as e:
            logger.error(f"Error unbanning user: {str(e)}")
            return False, str(e)

    @staticmethod
    def _notify_user_warning(warning, moderator):
        """Send notification to user about receiving a warning"""
        try:
            subject = f"{warning.get_level_display()} - Forum Rules Reminder"
            context = {
                "user": warning.user,
                "warning": warning,
                "moderator": moderator,
                "site_name": settings.SITE_NAME,
            }
            message = render_to_string("forum/emails/user_warning.txt", context)
            html_message = render_to_string("forum/emails/user_warning.html", context)

            send_mail(
                subject=subject,
                message=message,
                from_email=settings.DEFAULT_FROM_EMAIL,
                recipient_list=[warning.user.email],
                html_message=html_message,
            )
        except Exception as e:
            logger.error(f"Error sending user warning notification: {str(e)}")

    @staticmethod
    def _notify_user_suspension(suspension, moderator, details):
        """Send notification to user about being suspended"""
        try:
            subject = "Your account has been temporarily suspended"
            context = {
                "user": suspension.user,
                "suspension": suspension,
                "moderator": moderator,
                "details": details,
                "site_name": settings.SITE_NAME,
            }
            message = render_to_string("forum/emails/user_suspension.txt", context)
            html_message = render_to_string(
                "forum/emails/user_suspension.html", context
            )

            send_mail(
                subject=subject,
                message=message,
                from_email=settings.DEFAULT_FROM_EMAIL,
                recipient_list=[suspension.user.email],
                html_message=html_message,
            )
        except Exception as e:
            logger.error(f"Error sending user suspension notification: {str(e)}")

    @staticmethod
    def _notify_user_ban(ban, moderator, details):
        """Send notification to user about being banned"""
        try:
            if ban.end_date:
                subject = "Your account has been temporarily banned"
            else:
                subject = "Your account has been permanently banned"

            context = {
                "user": ban.user,
                "ban": ban,
                "moderator": moderator,
                "details": details,
                "site_name": settings.SITE_NAME,
            }
            message = render_to_string("forum/emails/user_ban.txt", context)
            html_message = render_to_string("forum/emails/user_ban.html", context)

            send_mail(
                subject=subject,
                message=message,
                from_email=settings.DEFAULT_FROM_EMAIL,
                recipient_list=[ban.user.email],
                html_message=html_message,
            )
        except Exception as e:
            logger.error(f"Error sending user ban notification: {str(e)}")

    @staticmethod
    def _notify_user_unban(user, moderator, reason):
        """Send notification to user about being unbanned"""
        try:
            subject = "Your account has been unbanned"
            context = {
                "user": user,
                "moderator": moderator,
                "reason": reason,
                "site_name": settings.SITE_NAME,
            }
            message = render_to_string("forum/emails/user_unban.txt", context)
            html_message = render_to_string("forum/emails/user_unban.html", context)

            send_mail(
                subject=subject,
                message=message,
                from_email=settings.DEFAULT_FROM_EMAIL,
                recipient_list=[user.email],
                html_message=html_message,
            )
        except Exception as e:
            logger.error(f"Error sending user unban notification: {str(e)}")

    # Study Group Content Moderation Methods

    @staticmethod
    def hide_study_group_post(post_id, moderator, reason=""):
        """
        Hide a study group post from view

        Args:
            post_id: ID of the post to hide
            moderator: User object of the moderator hiding the post
            reason: Reason for hiding the post

        Returns:
            Tuple of (success, result)
            - If successful, result is the ModerationAction object
            - If unsuccessful, result is an error message
        """
        from .models import StudyGroupPost, ModerationAction

        try:
            with transaction.atomic():
                post = StudyGroupPost.objects.get(id=post_id)
                post.is_hidden = True
                post.hidden_at = timezone.now()
                post.hidden_by = moderator
                post.hidden_reason = reason
                post.save()

                # Record the action
                action = ModerationAction.objects.create(
                    moderator=moderator,
                    action_type="study_group_post_hide",
                    user=post.author,
                    reason=reason,
                    notes=f"Hidden post in study group: {post.study_group.name}",
                )

                # Notify the author
                ModerationService._notify_user_study_group_post_hidden(
                    post, moderator, reason
                )

                return True, action
        except StudyGroupPost.DoesNotExist:
            return False, "Study group post not found"
        except Exception as e:
            logger.error(f"Error hiding study group post: {str(e)}")
            return False, str(e)

    @staticmethod
    def unhide_study_group_post(post_id, moderator, reason=""):
        """
        Unhide a previously hidden study group post

        Args:
            post_id: ID of the post to unhide
            moderator: User object of the moderator unhiding the post
            reason: Reason for unhiding the post

        Returns:
            Tuple of (success, result)
            - If successful, result is the ModerationAction object
            - If unsuccessful, result is an error message
        """
        from .models import StudyGroupPost, ModerationAction

        try:
            with transaction.atomic():
                post = StudyGroupPost.objects.get(id=post_id)
                post.is_hidden = False
                post.hidden_at = None
                post.hidden_by = None
                post.hidden_reason = ""
                post.save()

                # Record the action
                action = ModerationAction.objects.create(
                    moderator=moderator,
                    action_type="study_group_post_unhide",
                    user=post.author,
                    reason=reason,
                    notes=f"Unhidden post in study group: {post.study_group.name}",
                )

                # Notify the author
                ModerationService._notify_user_study_group_post_unhidden(
                    post, moderator
                )

                return True, action
        except StudyGroupPost.DoesNotExist:
            return False, "Study group post not found"
        except Exception as e:
            logger.error(f"Error unhiding study group post: {str(e)}")
            return False, str(e)

    @staticmethod
    def hide_study_group_comment(comment_id, moderator, reason=""):
        """
        Hide a study group comment from view

        Args:
            comment_id: ID of the comment to hide
            moderator: User object of the moderator hiding the comment
            reason: Reason for hiding the comment

        Returns:
            Tuple of (success, result)
            - If successful, result is the ModerationAction object
            - If unsuccessful, result is an error message
        """
        from .models import StudyGroupComment, ModerationAction

        try:
            with transaction.atomic():
                comment = StudyGroupComment.objects.get(id=comment_id)
                comment.is_hidden = True
                comment.hidden_at = timezone.now()
                comment.hidden_by = moderator
                comment.hidden_reason = reason
                comment.save()

                # Record the action
                action = ModerationAction.objects.create(
                    moderator=moderator,
                    action_type="study_group_comment_hide",
                    user=comment.author,
                    reason=reason,
                    notes=f"Hidden comment on post: {comment.post.title}",
                )

                # Notify the author
                ModerationService._notify_user_study_group_comment_hidden(
                    comment, moderator, reason
                )

                return True, action
        except StudyGroupComment.DoesNotExist:
            return False, "Study group comment not found"
        except Exception as e:
            logger.error(f"Error hiding study group comment: {str(e)}")
            return False, str(e)

    @staticmethod
    def unhide_study_group_comment(comment_id, moderator, reason=""):
        """
        Unhide a previously hidden study group comment

        Args:
            comment_id: ID of the comment to unhide
            moderator: User object of the moderator unhiding the comment
            reason: Reason for unhiding the comment

        Returns:
            Tuple of (success, result)
            - If successful, result is the ModerationAction object
            - If unsuccessful, result is an error message
        """
        from .models import StudyGroupComment, ModerationAction

        try:
            with transaction.atomic():
                comment = StudyGroupComment.objects.get(id=comment_id)
                comment.is_hidden = False
                comment.hidden_at = None
                comment.hidden_by = None
                comment.hidden_reason = ""
                comment.save()

                # Record the action
                action = ModerationAction.objects.create(
                    moderator=moderator,
                    action_type="study_group_comment_unhide",
                    user=comment.author,
                    reason=reason,
                    notes=f"Unhidden comment on post: {comment.post.title}",
                )

                # Notify the author
                ModerationService._notify_user_study_group_comment_unhidden(
                    comment, moderator
                )

                return True, action
        except StudyGroupComment.DoesNotExist:
            return False, "Study group comment not found"
        except Exception as e:
            logger.error(f"Error unhiding study group comment: {str(e)}")
            return False, str(e)

    @staticmethod
    def hide_study_group_resource(resource_id, moderator, reason=""):
        """
        Hide a study group resource from view

        Args:
            resource_id: ID of the resource to hide
            moderator: User object of the moderator hiding the resource
            reason: Reason for hiding the resource

        Returns:
            Tuple of (success, result)
            - If successful, result is the ModerationAction object
            - If unsuccessful, result is an error message
        """
        from .models import StudyGroupResource, ModerationAction

        try:
            with transaction.atomic():
                resource = StudyGroupResource.objects.get(id=resource_id)
                resource.is_hidden = True
                resource.hidden_at = timezone.now()
                resource.hidden_by = moderator
                resource.hidden_reason = reason
                resource.save()

                # Record the action
                action = ModerationAction.objects.create(
                    moderator=moderator,
                    action_type="study_group_resource_hide",
                    user=resource.author,
                    reason=reason,
                    notes=f"Hidden resource in study group: {resource.study_group.name}",
                )

                # Notify the author
                ModerationService._notify_user_study_group_resource_hidden(
                    resource, moderator, reason
                )

                return True, action
        except StudyGroupResource.DoesNotExist:
            return False, "Study group resource not found"
        except Exception as e:
            logger.error(f"Error hiding study group resource: {str(e)}")
            return False, str(e)

    @staticmethod
    def unhide_study_group_resource(resource_id, moderator, reason=""):
        """
        Unhide a previously hidden study group resource

        Args:
            resource_id: ID of the resource to unhide
            moderator: User object of the moderator unhiding the resource
            reason: Reason for unhiding the resource

        Returns:
            Tuple of (success, result)
            - If successful, result is the ModerationAction object
            - If unsuccessful, result is an error message
        """
        from .models import StudyGroupResource, ModerationAction

        try:
            with transaction.atomic():
                resource = StudyGroupResource.objects.get(id=resource_id)
                resource.is_hidden = False
                resource.hidden_at = None
                resource.hidden_by = None
                resource.hidden_reason = ""
                resource.save()

                # Record the action
                action = ModerationAction.objects.create(
                    moderator=moderator,
                    action_type="study_group_resource_unhide",
                    user=resource.author,
                    reason=reason,
                    notes=f"Unhidden resource in study group: {resource.study_group.name}",
                )

                # Notify the author
                ModerationService._notify_user_study_group_resource_unhidden(
                    resource, moderator
                )

                return True, action
        except StudyGroupResource.DoesNotExist:
            return False, "Study group resource not found"
        except Exception as e:
            logger.error(f"Error unhiding study group resource: {str(e)}")
            return False, str(e)

    # Notification methods for study group content moderation

    @staticmethod
    def _notify_user_study_group_post_hidden(post, moderator, reason):
        """Send notification to user about their study group post being hidden"""
        try:
            subject = "Your study group post has been hidden"
            context = {
                "user": post.author,
                "post": post,
                "study_group": post.study_group,
                "moderator": moderator,
                "reason": reason,
                "site_name": settings.SITE_NAME,
            }
            message = render_to_string(
                "forum/emails/study_group_post_hidden.txt", context
            )
            html_message = render_to_string(
                "forum/emails/study_group_post_hidden.html", context
            )

            send_mail(
                subject=subject,
                message=message,
                from_email=settings.DEFAULT_FROM_EMAIL,
                recipient_list=[post.author.email],
                html_message=html_message,
            )
        except Exception as e:
            logger.error(
                f"Error sending study group post hidden notification: {str(e)}"
            )

    @staticmethod
    def _notify_user_study_group_post_unhidden(post, moderator):
        """Send notification to user about their study group post being unhidden"""
        try:
            subject = "Your study group post has been restored"
            context = {
                "user": post.author,
                "post": post,
                "study_group": post.study_group,
                "moderator": moderator,
                "site_name": settings.SITE_NAME,
            }
            message = render_to_string(
                "forum/emails/study_group_post_unhidden.txt", context
            )
            html_message = render_to_string(
                "forum/emails/study_group_post_unhidden.html", context
            )

            send_mail(
                subject=subject,
                message=message,
                from_email=settings.DEFAULT_FROM_EMAIL,
                recipient_list=[post.author.email],
                html_message=html_message,
            )
        except Exception as e:
            logger.error(
                f"Error sending study group post unhidden notification: {str(e)}"
            )

    @staticmethod
    def _notify_user_study_group_comment_hidden(comment, moderator, reason):
        """Send notification to user about their study group comment being hidden"""
        try:
            subject = "Your study group comment has been hidden"
            context = {
                "user": comment.author,
                "comment": comment,
                "post": comment.post,
                "study_group": comment.post.study_group,
                "moderator": moderator,
                "reason": reason,
                "site_name": settings.SITE_NAME,
            }
            message = render_to_string(
                "forum/emails/study_group_comment_hidden.txt", context
            )
            html_message = render_to_string(
                "forum/emails/study_group_comment_hidden.html", context
            )

            send_mail(
                subject=subject,
                message=message,
                from_email=settings.DEFAULT_FROM_EMAIL,
                recipient_list=[comment.author.email],
                html_message=html_message,
            )
        except Exception as e:
            logger.error(
                f"Error sending study group comment hidden notification: {str(e)}"
            )

    @staticmethod
    def _notify_user_study_group_comment_unhidden(comment, moderator):
        """Send notification to user about their study group comment being unhidden"""
        try:
            subject = "Your study group comment has been restored"
            context = {
                "user": comment.author,
                "comment": comment,
                "post": comment.post,
                "study_group": comment.post.study_group,
                "moderator": moderator,
                "site_name": settings.SITE_NAME,
            }
            message = render_to_string(
                "forum/emails/study_group_comment_unhidden.txt", context
            )
            html_message = render_to_string(
                "forum/emails/study_group_comment_unhidden.html", context
            )

            send_mail(
                subject=subject,
                message=message,
                from_email=settings.DEFAULT_FROM_EMAIL,
                recipient_list=[comment.author.email],
                html_message=html_message,
            )
        except Exception as e:
            logger.error(
                f"Error sending study group comment unhidden notification: {str(e)}"
            )

    @staticmethod
    def _notify_user_study_group_resource_hidden(resource, moderator, reason):
        """Send notification to user about their study group resource being hidden"""
        try:
            subject = "Your study group resource has been hidden"
            context = {
                "user": resource.author,
                "resource": resource,
                "study_group": resource.study_group,
                "moderator": moderator,
                "reason": reason,
                "site_name": settings.SITE_NAME,
            }
            message = render_to_string(
                "forum/emails/study_group_resource_hidden.txt", context
            )
            html_message = render_to_string(
                "forum/emails/study_group_resource_hidden.html", context
            )

            send_mail(
                subject=subject,
                message=message,
                from_email=settings.DEFAULT_FROM_EMAIL,
                recipient_list=[resource.author.email],
                html_message=html_message,
            )
        except Exception as e:
            logger.error(
                f"Error sending study group resource hidden notification: {str(e)}"
            )

    @staticmethod
    def _notify_user_study_group_resource_unhidden(resource, moderator):
        """Send notification to user about their study group resource being unhidden"""
        try:
            subject = "Your study group resource has been restored"
            context = {
                "user": resource.author,
                "resource": resource,
                "study_group": resource.study_group,
                "moderator": moderator,
                "site_name": settings.SITE_NAME,
            }
            message = render_to_string(
                "forum/emails/study_group_resource_unhidden.txt", context
            )
            html_message = render_to_string(
                "forum/emails/study_group_resource_unhidden.html", context
            )

            send_mail(
                subject=subject,
                message=message,
                from_email=settings.DEFAULT_FROM_EMAIL,
                recipient_list=[resource.author.email],
                html_message=html_message,
            )
        except Exception as e:
            logger.error(
                f"Error sending study group resource unhidden notification: {str(e)}"
            )

    @staticmethod
    def get_chat_history(
        moderator,
        user_id=None,
        session_id=None,
        start_date=None,
        end_date=None,
        flagged_only=False,
        page=1,
        page_size=50,
    ):
        """
        Retrieve chat history for moderation purposes.

        Args:
            moderator: User object of the moderator viewing the history
            user_id: Optional ID of the user whose chat history to view
            session_id: Optional ID of the specific chat session to view
            start_date: Optional start date for filtering messages
            end_date: Optional end date for filtering messages
            flagged_only: If True, only return flagged messages
            page: Page number for pagination
            page_size: Number of messages per page

        Returns:
            Tuple of (success, result)
            - If successful, result is a dict with 'messages', 'total_count', 'page', 'total_pages'
            - If unsuccessful, result is an error message
        """
        try:
            # from chats.models import ChatMessage, ChatSession
            from django.core.paginator import Paginator
            from django.db.models import Q

            # Record the moderation action
            action = ModerationAction.objects.create(
                moderator=moderator,
                action_type="chat_history_view",
                user_id=user_id,
                notes=f"Viewed chat history: {'Flagged messages only' if flagged_only else 'All messages'}",
            )

            # Build the query
            query = ChatMessage.objects.select_related("session", "user").order_by(
                "-created_at"
            )

            # Apply filters
            if user_id:
                query = query.filter(user_id=user_id)

            if session_id:
                query = query.filter(session__session_id=session_id)

            if start_date:
                query = query.filter(created_at__gte=start_date)

            if end_date:
                query = query.filter(created_at__lte=end_date)

            if flagged_only:
                query = query.filter(is_flagged=True)

            # Paginate the results
            paginator = Paginator(query, page_size)
            page_obj = paginator.get_page(page)

            # Prepare the result
            result = {
                "messages": list(
                    page_obj.object_list.values(
                        "message_id",
                        "session__session_id",
                        "user__username",
                        "sender",
                        "message",
                        "created_at",
                        "is_flagged",
                        "flag_reason",
                    )
                ),
                "total_count": paginator.count,
                "page": page,
                "total_pages": paginator.num_pages,
            }

            return True, result

        except Exception as e:
            logger.error(f"Error retrieving chat history: {str(e)}")
            return False, str(e)

    @staticmethod
    def get_gemini_chat_history(
        moderator,
        user_id=None,
        session_id=None,
        start_date=None,
        end_date=None,
        flagged_only=False,
        page=1,
        page_size=50,
    ):
        """
        Retrieve Gemini AI chat history for moderation purposes.

        Args:
            moderator: User object of the moderator viewing the history
            user_id: Optional ID of the user whose chat history to view
            session_id: Optional ID of the specific chat session to view
            start_date: Optional start date for filtering messages
            end_date: Optional end date for filtering messages
            flagged_only: If True, only return flagged messages
            page: Page number for pagination
            page_size: Number of messages per page

        Returns:
            Tuple of (success, result)
            - If successful, result is a dict with 'messages', 'total_count', 'page', 'total_pages'
            - If unsuccessful, result is an error message
        """
        try:
            # from gemini_chat.models import ChatMessage, ChatSession
            from django.core.paginator import Paginator
            from django.db.models import Q

            # Record the moderation action
            action = ModerationAction.objects.create(
                moderator=moderator,
                action_type="chat_history_view",
                user_id=user_id,
                notes=f"Viewed Gemini chat history: {'Flagged messages only' if flagged_only else 'All messages'}",
            )

            # Build the query
            query = ChatMessage.objects.select_related("session").order_by("-timestamp")

            # Apply filters
            if user_id:
                query = query.filter(session__user_id=user_id)

            if session_id:
                query = query.filter(session__session_id=session_id)

            if start_date:
                query = query.filter(timestamp__gte=start_date)

            if end_date:
                query = query.filter(timestamp__lte=end_date)

            if flagged_only:
                query = query.filter(is_flagged=True)

            # Paginate the results
            paginator = Paginator(query, page_size)
            page_obj = paginator.get_page(page)

            # Prepare the result
            result = {
                "messages": list(
                    page_obj.object_list.values(
                        "id",
                        "session__session_id",
                        "session__user__username",
                        "sender",
                        "message",
                        "timestamp",
                        "is_flagged",
                        "flag_reason",
                    )
                ),
                "total_count": paginator.count,
                "page": page,
                "total_pages": paginator.num_pages,
            }

            return True, result

        except Exception as e:
            logger.error(f"Error retrieving Gemini chat history: {str(e)}")
            return False, str(e)