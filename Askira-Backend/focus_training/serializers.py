from rest_framework import serializers
from .models import FocusAssessment, FocusExercise, FocusSession, FocusTrainingPlan, PlanExercise


class FocusAssessmentSerializer(serializers.ModelSerializer):
    class Meta:
        model = FocusAssessment
        fields = '__all__'
        read_only_fields = ['user']


class FocusExerciseSerializer(serializers.ModelSerializer):
    class Meta:
        model = FocusExercise
        fields = '__all__'


class FocusSessionSerializer(serializers.ModelSerializer):
    exercise_title = serializers.CharField(source='exercise.title', read_only=True)
    exercise_type = serializers.CharField(source='exercise.get_exercise_type_display', read_only=True)
    duration = serializers.SerializerMethodField()
    
    class Meta:
        model = FocusSession
        fields = [
            'id', 'user', 'exercise', 'exercise_title', 'exercise_type',
            'start_time', 'end_time', 'completed', 'effectiveness_rating',
            'difficulty_rating', 'notes', 'duration'
        ]
        read_only_fields = ['user']
    
    def get_duration(self, obj):
        return obj.duration_minutes()


class PlanExerciseSerializer(serializers.ModelSerializer):
    exercise_title = serializers.CharField(source='exercise.title', read_only=True)
    exercise_type = serializers.CharField(source='exercise.get_exercise_type_display', read_only=True)
    exercise_description = serializers.CharField(source='exercise.description', read_only=True)
    exercise_duration = serializers.IntegerField(source='exercise.duration_minutes', read_only=True)
    
    class Meta:
        model = PlanExercise
        fields = [
            'id', 'plan', 'exercise', 'exercise_title', 'exercise_type',
            'exercise_description', 'exercise_duration', 'day_number',
            'order', 'custom_instructions'
        ]


class FocusTrainingPlanSerializer(serializers.ModelSerializer):
    exercises = PlanExerciseSerializer(source='planexercise_set', many=True, read_only=True)
    
    class Meta:
        model = FocusTrainingPlan
        fields = [
            'id', 'user', 'title', 'description', 'created_at',
            'updated_at', 'start_date', 'end_date', 'status', 'exercises'
        ]
        read_only_fields = ['user', 'created_at', 'updated_at']


class FocusTrainingPlanCreateSerializer(serializers.ModelSerializer):
    class Meta:
        model = FocusTrainingPlan
        fields = [
            'id', 'title', 'description', 'start_date', 'end_date', 'status'
        ]
        read_only_fields = ['id']


class FocusSessionCreateSerializer(serializers.ModelSerializer):
    class Meta:
        model = FocusSession
        fields = [
            'id', 'exercise', 'start_time', 'end_time', 'completed',
            'effectiveness_rating', 'difficulty_rating', 'notes'
        ]
        read_only_fields = ['id']


class FocusAssessmentCreateSerializer(serializers.ModelSerializer):
    class Meta:
        model = FocusAssessment
        fields = [
            'id', 'distractibility_score', 'attention_span_score',
            'multitasking_score', 'focus_recovery_score', 'noise_sensitivity',
            'visual_sensitivity', 'preferred_study_time', 'notes'
        ]
        read_only_fields = ['id']