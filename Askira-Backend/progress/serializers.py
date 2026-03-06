from rest_framework import serializers
from .models import ChallengeCompletion
from .models import Challenge, UserChallenge, StudySession
class StudySessionSerializer(serializers.ModelSerializer):
    class Meta:
        model = StudySession
        fields = '__all__'

class ChallengeCompletionSerializer(serializers.ModelSerializer):
    class Meta:
        model = ChallengeCompletion
        fields = '__all__'

class ChallengeSerializer(serializers.ModelSerializer):
    class Meta:
        model = Challenge
        fields = ['id', 'name', 'description', 'start_date', 'end_date', 'total_days']


class UserChallengeSerializer(serializers.ModelSerializer):
    challenge = ChallengeSerializer(read_only=True)
    percent_complete = serializers.FloatField()
    completed_days = serializers.IntegerField()
    today_status = serializers.CharField()

    class Meta:
        model = UserChallenge
        fields = [
            'id', 'challenge', 'completed_days', 'total_days', 'percent_complete', 'today_status'
        ]

class ChallengeProgressSerializer(serializers.Serializer):
    challenge_id = serializers.IntegerField()
    action = serializers.ChoiceField(choices=[('mark_complete', 'Mark Complete')])
