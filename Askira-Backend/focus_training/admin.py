from django.contrib import admin
from .models import FocusAssessment, FocusExercise, FocusSession, FocusTrainingPlan, PlanExercise


class PlanExerciseInline(admin.TabularInline):
    model = PlanExercise
    extra = 1
    fields = ('exercise', 'day_number', 'order', 'custom_instructions')


@admin.register(FocusAssessment)
class FocusAssessmentAdmin(admin.ModelAdmin):
    list_display = ('user', 'date_taken', 'distractibility_score', 'attention_span_score', 'multitasking_score', 'focus_recovery_score')
    list_filter = ('date_taken', 'preferred_study_time')
    search_fields = ('user__username', 'user__email', 'notes')
    date_hierarchy = 'date_taken'
    fieldsets = (
        (None, {
            'fields': ('user', 'date_taken', 'notes')
        }),
        ('Assessment Scores', {
            'fields': ('distractibility_score', 'attention_span_score', 'multitasking_score', 'focus_recovery_score')
        }),
        ('Environmental Factors', {
            'fields': ('noise_sensitivity', 'visual_sensitivity', 'preferred_study_time')
        }),
    )


@admin.register(FocusExercise)
class FocusExerciseAdmin(admin.ModelAdmin):
    list_display = ('title', 'exercise_type', 'difficulty_level', 'duration_minutes')
    list_filter = ('exercise_type', 'difficulty_level', 'improves_distractibility', 'improves_attention_span', 'improves_multitasking', 'improves_focus_recovery')
    search_fields = ('title', 'description', 'instructions', 'tips')
    fieldsets = (
        (None, {
            'fields': ('title', 'description', 'duration_minutes', 'difficulty_level', 'exercise_type')
        }),
        ('Target Areas', {
            'fields': ('improves_distractibility', 'improves_attention_span', 'improves_multitasking', 'improves_focus_recovery')
        }),
        ('Instructions', {
            'fields': ('instructions', 'tips')
        }),
    )


@admin.register(FocusSession)
class FocusSessionAdmin(admin.ModelAdmin):
    list_display = ('user', 'exercise', 'start_time', 'end_time', 'completed', 'duration_minutes')
    list_filter = ('completed', 'start_time', 'exercise__exercise_type')
    search_fields = ('user__username', 'user__email', 'exercise__title', 'notes')
    date_hierarchy = 'start_time'
    readonly_fields = ('duration_minutes',)
    fieldsets = (
        (None, {
            'fields': ('user', 'exercise', 'start_time', 'end_time', 'completed')
        }),
        ('Feedback', {
            'fields': ('effectiveness_rating', 'difficulty_rating', 'notes')
        }),
        ('Statistics', {
            'fields': ('duration_minutes',)
        }),
    )


@admin.register(FocusTrainingPlan)
class FocusTrainingPlanAdmin(admin.ModelAdmin):
    list_display = ('title', 'user', 'start_date', 'end_date', 'status', 'created_at')
    list_filter = ('status', 'start_date', 'end_date', 'created_at')
    search_fields = ('title', 'description', 'user__username', 'user__email')
    date_hierarchy = 'created_at'
    inlines = [PlanExerciseInline]
    fieldsets = (
        (None, {
            'fields': ('user', 'title', 'description')
        }),
        ('Schedule', {
            'fields': ('start_date', 'end_date', 'status')
        }),
    )


@admin.register(PlanExercise)
class PlanExerciseAdmin(admin.ModelAdmin):
    list_display = ('plan', 'exercise', 'day_number', 'order')
    list_filter = ('day_number', 'exercise__exercise_type', 'exercise__difficulty_level')
    search_fields = ('plan__title', 'exercise__title', 'custom_instructions')
    fieldsets = (
        (None, {
            'fields': ('plan', 'exercise', 'day_number', 'order')
        }),
        ('Custom Instructions', {
            'fields': ('custom_instructions',)
        }),
    )