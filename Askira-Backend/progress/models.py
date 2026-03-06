from datetime import timedelta

from django.conf import settings
from django.db import models
from django.contrib.auth.models import User

class StudySession(models.Model):
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE)
    date = models.DateField(auto_now_add=True)
    duration_minutes = models.IntegerField()
    notes = models.TextField(blank=True)

class Challenge(models.Model):
    name = models.CharField(max_length=255)
    description = models.TextField()

class ChallengeCompletion(models.Model):
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE)
    challenge = models.ForeignKey(Challenge, on_delete=models.CASCADE)
    completed_on = models.DateField(auto_now_add=True)

class UserChallenge(models.Model):
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE)
    challenge = models.ForeignKey(Challenge, on_delete=models.CASCADE)
    start_date = models.DateField(auto_now_add=True)
    completed = models.BooleanField(default=False)

    @property
    def end_date(self):
        return self.start_date + timedelta(days=self.challenge.total_days)

class ChallengeProgress(models.Model):
    user_challenge = models.ForeignKey(UserChallenge, on_delete=models.CASCADE)
    date = models.DateField()
    progress_notes = models.TextField(blank=True)
    completed = models.BooleanField(default=False)

    class Meta:
        unique_together = ('user_challenge', 'date')

