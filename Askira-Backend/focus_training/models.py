from django.db import models
from users.models import User
from django.utils import timezone


class FocusAssessment(models.Model):
    """
    Model to store user's focus assessment results.
    This helps in personalizing the focus training program.
    """
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='focus_assessments')
    date_taken = models.DateTimeField(default=timezone.now)
    
    # Assessment scores (1-10 scale)
    distractibility_score = models.PositiveSmallIntegerField(help_text="How easily distracted (1-10, 10 being most distractible)")
    attention_span_score = models.PositiveSmallIntegerField(help_text="Attention span duration (1-10, 10 being longest)")
    multitasking_score = models.PositiveSmallIntegerField(help_text="Multitasking ability (1-10, 10 being best)")
    focus_recovery_score = models.PositiveSmallIntegerField(help_text="Ability to regain focus after distraction (1-10, 10 being best)")
    
    # Environmental factors
    noise_sensitivity = models.PositiveSmallIntegerField(help_text="Sensitivity to noise (1-10, 10 being most sensitive)")
    visual_sensitivity = models.PositiveSmallIntegerField(help_text="Sensitivity to visual distractions (1-10, 10 being most sensitive)")
    
    # Additional information
    preferred_study_time = models.CharField(max_length=50, choices=[
        ('morning', 'Morning'),
        ('afternoon', 'Afternoon'),
        ('evening', 'Evening'),
        ('night', 'Night'),
        ('varies', 'Varies')
    ])
    
    notes = models.TextField(blank=True, null=True)
    
    class Meta:
        ordering = ['-date_taken']
    
    def __str__(self):
        return f"Focus Assessment for {self.user.username} on {self.date_taken.strftime('%Y-%m-%d')}"


class FocusExercise(models.Model):
    """
    Model to store focus training exercises.
    """
    title = models.CharField(max_length=100)
    description = models.TextField()
    duration_minutes = models.PositiveSmallIntegerField()
    difficulty_level = models.PositiveSmallIntegerField(choices=[
        (1, 'Beginner'),
        (2, 'Intermediate'),
        (3, 'Advanced')
    ])
    
    # Exercise type
    exercise_type = models.CharField(max_length=50, choices=[
        ('meditation', 'Meditation'),
        ('pomodoro', 'Pomodoro Technique'),
        ('mindfulness', 'Mindfulness'),
        ('deep_work', 'Deep Work'),
        ('distraction_blocking', 'Distraction Blocking'),
        ('attention_training', 'Attention Training')
    ])
    
    # Target areas
    improves_distractibility = models.BooleanField(default=False)
    improves_attention_span = models.BooleanField(default=False)
    improves_multitasking = models.BooleanField(default=False)
    improves_focus_recovery = models.BooleanField(default=False)
    
    instructions = models.TextField()
    tips = models.TextField(blank=True, null=True)
    
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    def __str__(self):
        return f"{self.title} ({self.get_exercise_type_display()}, {self.get_difficulty_level_display()})"


class FocusSession(models.Model):
    """
    Model to track user's focus training sessions.
    """
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='focus_sessions')
    exercise = models.ForeignKey(FocusExercise, on_delete=models.CASCADE, related_name='sessions')
    
    start_time = models.DateTimeField(default=timezone.now)
    end_time = models.DateTimeField(null=True, blank=True)
    
    completed = models.BooleanField(default=False)
    
    # User feedback
    effectiveness_rating = models.PositiveSmallIntegerField(null=True, blank=True, help_text="Rating from 1-10")
    difficulty_rating = models.PositiveSmallIntegerField(null=True, blank=True, help_text="Rating from 1-10")
    notes = models.TextField(blank=True, null=True)
    
    class Meta:
        ordering = ['-start_time']
    
    def __str__(self):
        status = "Completed" if self.completed else "In Progress"
        return f"{self.exercise.title} - {status} - {self.start_time.strftime('%Y-%m-%d %H:%M')}"
    
    def duration_minutes(self):
        """Calculate the duration of the session in minutes."""
        if self.end_time and self.start_time:
            duration = self.end_time - self.start_time
            return round(duration.total_seconds() / 60)
        return None


class FocusTrainingPlan(models.Model):
    """
    Model to store personalized focus training plans for users.
    """
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='focus_plans')
    title = models.CharField(max_length=100)
    description = models.TextField()
    
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    start_date = models.DateField()
    end_date = models.DateField()
    
    # Plan status
    STATUS_CHOICES = [
        ('not_started', 'Not Started'),
        ('in_progress', 'In Progress'),
        ('completed', 'Completed'),
        ('abandoned', 'Abandoned')
    ]
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='not_started')
    
    # Exercises in this plan
    exercises = models.ManyToManyField(FocusExercise, through='PlanExercise')
    
    class Meta:
        ordering = ['-created_at']
    
    def __str__(self):
        return f"{self.title} for {self.user.username} ({self.get_status_display()})"


class PlanExercise(models.Model):
    """
    Through model for the many-to-many relationship between FocusTrainingPlan and FocusExercise.
    """
    plan = models.ForeignKey(FocusTrainingPlan, on_delete=models.CASCADE)
    exercise = models.ForeignKey(FocusExercise, on_delete=models.CASCADE)
    
    # Schedule
    day_number = models.PositiveSmallIntegerField(help_text="Day number in the plan (1-based)")
    order = models.PositiveSmallIntegerField(help_text="Order of exercise within the day")
    
    # Custom instructions for this exercise in this plan
    custom_instructions = models.TextField(blank=True, null=True)
    
    class Meta:
        ordering = ['day_number', 'order']
        unique_together = [['plan', 'day_number', 'order']]
    
    def __str__(self):
        return f"Day {self.day_number}, Exercise {self.order}: {self.exercise.title}"