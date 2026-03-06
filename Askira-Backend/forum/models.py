from django.conf import settings
from django.contrib.auth import get_user_model
from django.db import models
from django.db.models import Q
from django.utils import timezone
from django.utils.text import slugify

from users.models import User

User = get_user_model()


class DiscussionBoard(models.Model):
    name = models.CharField(max_length=255, default="")
    description = models.TextField(default="")


class StudyGroup(models.Model):
    """Study group for collaborative learning"""

    name = models.CharField(max_length=100, default="")
    description = models.TextField(blank=True, default="")
    created_by = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name="created_study_groups",
        default=1,
    )
    members = models.ManyToManyField(
        User, through="forum.StudyGroupMembership", related_name="study_groups"
    )
    is_private = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    slug = models.SlugField(unique=True, blank=True, default="")
    board = models.ForeignKey(
        "forum.DiscussionBoard",
        on_delete=models.CASCADE,
        related_name="study_groups",
        default=1,
    )

    def save(self, *args, **kwargs):
        if not self.slug:
            self.slug = slugify(self.name)
        super().save(*args, **kwargs)

    def __str__(self):
        return self.name

    class Meta:
        ordering = ["-created_at"]


class StudyGroupMembership(models.Model):
    """Membership model for study groups"""

    ROLE_CHOICES = (
        ("member", "Member"),
        ("moderator", "Moderator"),
        ("admin", "Admin"),
    )

    user = models.ForeignKey(User, on_delete=models.CASCADE, default=1)
    study_group = models.ForeignKey(
        "forum.StudyGroup", on_delete=models.CASCADE, default=1
    )
    role = models.CharField(max_length=10, choices=ROLE_CHOICES, default="member")
    joined_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.user} - {self.study_group} ({self.role})"

    class Meta:
        unique_together = ("user", "study_group")
        # db_table = 'forum_studygroupmembership'


class ForumCategory(models.Model):
    """Category for organizing forum threads"""

    ROLE_CHOICES = [
        ("all", "All Users"),
        ("student", "Students Only"),
        ("admin", "Admins Only"),
    ]

    name = models.CharField(max_length=100, default="")
    description = models.TextField(blank=True, default="")
    slug = models.SlugField(unique=True, blank=True, default="")
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    order = models.IntegerField(default=0)
    user_role = models.CharField(
        max_length=20,
        choices=ROLE_CHOICES,
        default="all",
        help_text="Specifies which user roles can access this category",
    )

    def save(self, *args, **kwargs):
        if not self.slug:
            self.slug = slugify(self.name)
        super().save(*args, **kwargs)

    def __str__(self):
        return self.name

    @classmethod
    def get_categories_for_user(cls, user):
        """
        Returns categories that the user can access based on their role.
        """
        if user.is_superuser:
            return cls.objects.all()

        if user.is_admin():
            return cls.objects.filter(Q(user_role="all") | Q(user_role="admin"))

        if user.is_student():
            return cls.objects.filter(Q(user_role="all") | Q(user_role="student"))

        # For visitors or other roles
        return cls.objects.filter(user_role="all")

    def can_user_access(self, user):
        """
        Check if a user can access this category based on their role.
        """
        if user.is_superuser:
            return True

        if self.user_role == "all":
            return True

        if self.user_role == "student" and user.is_student():
            return True

        if self.user_role == "admin" and user.is_admin():
            return True

        return False

    class Meta:
        verbose_name_plural = "Forum Categories"
        ordering = ["order", "name"]


class Thread(models.Model):
    """Forum thread model"""

    title = models.CharField(max_length=200, default="")
    content = models.TextField(default="")
    category = models.ForeignKey(
        ForumCategory, on_delete=models.CASCADE, related_name="threads", default=1
    )
    author = models.ForeignKey(
        User, on_delete=models.CASCADE, related_name="threads", default=1
    )
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    is_pinned = models.BooleanField(default=False)
    is_locked = models.BooleanField(default=False)
    views_count = models.PositiveIntegerField(default=0)
    slug = models.SlugField(unique=True, blank=True, default="")

    @classmethod
    def get_threads_for_user(cls, user):
        """
        Returns threads that the user can access based on their role.
        """
        accessible_categories = ForumCategory.get_categories_for_user(user)
        return cls.objects.filter(category__in=accessible_categories)

    def can_user_access(self, user):
        """
        Check if a user can access this thread based on their role.
        """
        return self.category.can_user_access(user)

    def save(self, *args, **kwargs):
        if not self.slug:
            self.slug = slugify(self.title)
        super().save(*args, **kwargs)

    def __str__(self):
        return self.title

    class Meta:
        ordering = ["-is_pinned", "-created_at"]


class Reply(models.Model):
    """Reply to a forum thread"""

    thread = models.ForeignKey(
        Thread, on_delete=models.CASCADE, related_name="replies", default=1
    )
    author = models.ForeignKey(
        User, on_delete=models.CASCADE, related_name="forum_replies", default=1
    )
    content = models.TextField(default="")
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    is_solution = models.BooleanField(default=False)

    def __str__(self):
        return f"Reply to {self.thread.title} by {self.author}"

    class Meta:
        verbose_name_plural = "Replies"
        ordering = ["created_at"]


class ThreadLike(models.Model):
    """Model for users liking threads"""

    thread = models.ForeignKey(
        Thread, on_delete=models.CASCADE, related_name="likes", default=1
    )
    user = models.ForeignKey(
        User, on_delete=models.CASCADE, related_name="thread_likes", default=1
    )
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        unique_together = ("thread", "user")


class ReplyLike(models.Model):
    """Model for users liking replies"""

    reply = models.ForeignKey(
        Reply, on_delete=models.CASCADE, related_name="likes", default=1
    )
    user = models.ForeignKey(
        User, on_delete=models.CASCADE, related_name="reply_likes", default=1
    )
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        unique_together = ("reply", "user")


class Report(models.Model):
    """Model for reporting inappropriate content"""

    REPORT_TYPES = (
        ("thread", "Thread"),
        ("reply", "Reply"),
    )

    REPORT_REASONS = (
        ("spam", "Spam"),
        ("offensive", "Offensive Content"),
        ("inappropriate", "Inappropriate Content"),
        ("other", "Other"),
    )

    REPORT_STATUS = (
        ("pending", "Pending Review"),
        ("reviewed", "Reviewed"),
        ("resolved", "Resolved"),
        ("dismissed", "Dismissed"),
    )

    reporter = models.ForeignKey(
        User, on_delete=models.CASCADE, related_name="reports_filed", default=1
    )
    content_type = models.CharField(
        max_length=10, choices=REPORT_TYPES, default="thread"
    )
    thread = models.ForeignKey(
        Thread,
        on_delete=models.CASCADE,
        null=True,
        blank=True,
        related_name="reports",
        default=None,
    )
    reply = models.ForeignKey(
        Reply,
        on_delete=models.CASCADE,
        null=True,
        blank=True,
        related_name="reports",
        default=None,
    )
    reason = models.CharField(max_length=20, choices=REPORT_REASONS, default="other")
    details = models.TextField(blank=True, default="")
    status = models.CharField(max_length=10, choices=REPORT_STATUS, default="pending")
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    reviewed_by = models.ForeignKey(
        User,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="reports_reviewed",
        default=None,
    )

    def __str__(self):
        if self.content_type == "thread":
            return f"Report on thread: {self.thread.title}"
        else:
            return f"Report on reply by {self.reply.author}"


class UserWarning(models.Model):
    """Model for tracking warnings issued to users"""

    WARNING_LEVELS = (
        ("minor", "Minor Warning"),
        ("moderate", "Moderate Warning"),
        ("severe", "Severe Warning"),
    )

    user = models.ForeignKey(
        User, on_delete=models.CASCADE, related_name="forum_warnings", default=1
    )
    issued_by = models.ForeignKey(
        User, on_delete=models.CASCADE, related_name="warnings_issued", default=1
    )
    reason = models.TextField(default="")
    level = models.CharField(max_length=10, choices=WARNING_LEVELS, default="minor")
    details = models.TextField(blank=True, default="")
    created_at = models.DateTimeField(auto_now_add=True)
    acknowledged = models.BooleanField(default=False)
    acknowledged_at = models.DateTimeField(null=True, blank=True, default=None)

    def __str__(self):
        return f"{self.get_level_display()} for {self.user}"

    class Meta:
        ordering = ["-created_at"]


class UserSuspension(models.Model):
    """Model for tracking temporary suspensions of users"""

    user = models.ForeignKey(
        User, on_delete=models.CASCADE, related_name="forum_suspensions", default=1
    )
    suspended_by = models.ForeignKey(
        User, on_delete=models.CASCADE, related_name="suspensions_issued", default=1
    )
    reason = models.TextField(default="")
    start_date = models.DateTimeField(auto_now_add=True)
    end_date = models.DateTimeField(default=timezone.now)  # Required for suspensions
    is_active = models.BooleanField(default=True)

    def __str__(self):
        return f"Suspension for {self.user} until {self.end_date}"

    class Meta:
        ordering = ["-start_date"]


class StudyGroupPost(models.Model):
    """Model for posts within study groups"""

    study_group = models.ForeignKey(
        StudyGroup, on_delete=models.CASCADE, related_name="posts", default=1
    )
    author = models.ForeignKey(
        User, on_delete=models.CASCADE, related_name="study_group_posts", default=1
    )
    title = models.CharField(max_length=200, default="")
    content = models.TextField(default="")
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    is_pinned = models.BooleanField(default=False)
    is_announcement = models.BooleanField(default=False)
    is_hidden = models.BooleanField(default=False)
    hidden_by = models.ForeignKey(
        User,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="hidden_study_group_posts",
        default=None,
    )
    hidden_reason = models.TextField(blank=True, default="")
    hidden_at = models.DateTimeField(null=True, blank=True, default=None)

    def __str__(self):
        return f"{self.title} - {self.study_group.name}"

    class Meta:
        ordering = ["-is_pinned", "-created_at"]


class StudyGroupComment(models.Model):
    """Model for comments on study group posts"""

    post = models.ForeignKey(
        StudyGroupPost, on_delete=models.CASCADE, related_name="comments", default=1
    )
    author = models.ForeignKey(
        User, on_delete=models.CASCADE, related_name="study_group_comments", default=1
    )
    content = models.TextField(default="")
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    is_hidden = models.BooleanField(default=False)
    hidden_by = models.ForeignKey(
        User,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="hidden_study_group_comments",
        default=None,
    )
    hidden_reason = models.TextField(blank=True, default="")
    hidden_at = models.DateTimeField(null=True, blank=True, default=None)

    def __str__(self):
        return f"Comment by {self.author.username} on {self.post.title}"

    class Meta:
        ordering = ["created_at"]


class StudyGroupResource(models.Model):
    """Model for resources shared within study groups"""

    RESOURCE_TYPES = (
        ("link", "External Link"),
        ("file", "Uploaded File"),
        ("note", "Study Note"),
        ("other", "Other Resource"),
    )

    study_group = models.ForeignKey(
        StudyGroup, on_delete=models.CASCADE, related_name="resources", default=1
    )
    author = models.ForeignKey(
        User, on_delete=models.CASCADE, related_name="shared_resources", default=1
    )
    title = models.CharField(max_length=200, default="")
    description = models.TextField(blank=True, default="")
    resource_type = models.CharField(max_length=10, choices=RESOURCE_TYPES, default="link")
    url = models.URLField(blank=True, default="")  # For external links
    file = models.FileField(
        upload_to="study_group_resources/", blank=True, null=True, default=None
    )  # For uploaded files
    content = models.TextField(blank=True, default="")  # For study notes
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    is_hidden = models.BooleanField(default=False)
    hidden_by = models.ForeignKey(
        User,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="hidden_study_group_resources",
        default=None,
    )
    hidden_reason = models.TextField(blank=True, default="")
    hidden_at = models.DateTimeField(null=True, blank=True, default=None)

    def __str__(self):
        return f"{self.title} - {self.get_resource_type_display()}"

    class Meta:
        ordering = ["-created_at"]


class StudyGroupEvent(models.Model):
    """Model for events/meetings within study groups"""

    EVENT_TYPES = (
        ("study_session", "Study Session"),
        ("discussion", "Group Discussion"),
        ("presentation", "Presentation"),
        ("other", "Other Event"),
    )

    study_group = models.ForeignKey(
        StudyGroup, on_delete=models.CASCADE, related_name="events", default=1
    )
    creator = models.ForeignKey(
        User, on_delete=models.CASCADE, related_name="created_events", default=1
    )
    title = models.CharField(max_length=200, default="")
    description = models.TextField(blank=True, default="")
    event_type = models.CharField(
        max_length=15, choices=EVENT_TYPES, default="study_session"
    )
    start_time = models.DateTimeField(default=timezone.now)
    end_time = models.DateTimeField(default=timezone.now)
    location = models.CharField(
        max_length=200, blank=True, default=""
    )  # Physical location or virtual meeting link
    is_online = models.BooleanField(default=True)
    meeting_link = models.URLField(blank=True, default="")
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    is_cancelled = models.BooleanField(default=False)
    cancelled_reason = models.TextField(blank=True, default="")

    def __str__(self):
        return f"{self.title} - {self.study_group.name}"

    class Meta:
        ordering = ["start_time"]


class StudyGroupEventAttendee(models.Model):
    """Model for tracking event attendance"""

    ATTENDANCE_STATUS = (
        ("attending", "Attending"),
        ("maybe", "Maybe"),
        ("not_attending", "Not Attending"),
    )

    event = models.ForeignKey(
        StudyGroupEvent, on_delete=models.CASCADE, related_name="attendees", default=1
    )
    user = models.ForeignKey(
        User, on_delete=models.CASCADE, related_name="event_responses", default=1
    )
    status = models.CharField(
        max_length=15, choices=ATTENDANCE_STATUS, default="attending"
    )
    response_time = models.DateTimeField(auto_now_add=True)
    notes = models.TextField(
        blank=True, default=""
    )  # For any notes the attendee wants to add

    def __str__(self):
        return f"{self.user.username} - {self.status} - {self.event.title}"

    class Meta:
        unique_together = ("event", "user")
        ordering = ["response_time"]


class UserBan(models.Model):
    """Model for banning users from the forum"""

    user = models.ForeignKey(
        User, on_delete=models.CASCADE, related_name="forum_bans", default=1
    )
    banned_by = models.ForeignKey(
        User, on_delete=models.CASCADE, related_name="bans_issued", default=1
    )
    reason = models.TextField(default="")
    start_date = models.DateTimeField(auto_now_add=True)
    end_date = models.DateTimeField(
        null=True, blank=True, default=None
    )  # Null means permanent ban
    is_active = models.BooleanField(default=True)

    def __str__(self):
        return f"Ban for {self.user}"

    class Meta:
        ordering = ["-start_date"]


class Topic(models.Model):
    board = models.ForeignKey(
        DiscussionBoard, on_delete=models.CASCADE, related_name="topics", default=1
    )
    title = models.CharField(max_length=255, default="")
    created_by = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.CASCADE, default=1
    )
    created_at = models.DateTimeField(auto_now_add=True)
    pinned = models.BooleanField(default=False)


class Post(models.Model):
    topic = models.ForeignKey(
        Topic, on_delete=models.CASCADE, related_name="posts", default=1
    )
    message = models.TextField(default="")
    created_by = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.CASCADE, default=1
    )
    created_at = models.DateTimeField(auto_now_add=True)


class FlaggedPost(models.Model):
    post = models.ForeignKey(
        "Post", on_delete=models.CASCADE, related_name="flags", default=1
    )
    flagged_by = models.ForeignKey(User, on_delete=models.CASCADE, default=1)
    reason = models.CharField(max_length=255, default="")
    created_at = models.DateTimeField(auto_now_add=True)