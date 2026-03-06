from rest_framework import viewsets, permissions, status, filters
from rest_framework.decorators import action
from rest_framework.response import Response
from django.utils import timezone
from django.db.models import Avg, Count, Sum, F, ExpressionWrapper, fields
from django.db.models.functions import TruncDate

from .models import FocusAssessment, FocusExercise, FocusSession, FocusTrainingPlan, PlanExercise
from .serializers import (
    FocusAssessmentSerializer, FocusExerciseSerializer, FocusSessionSerializer,
    FocusTrainingPlanSerializer, PlanExerciseSerializer,
    FocusTrainingPlanCreateSerializer, FocusSessionCreateSerializer, FocusAssessmentCreateSerializer
)


class IsOwnerOrReadOnly(permissions.BasePermission):
    """
    Custom permission to only allow owners of an object to edit it.
    """
    def has_object_permission(self, request, view, obj):
        # Read permissions are allowed to any request
        if request.method in permissions.SAFE_METHODS:
            return True
        
        # Write permissions are only allowed to the owner
        return obj.user == request.user


class FocusAssessmentViewSet(viewsets.ModelViewSet):
    """
    API endpoint for focus assessments.
    """
    serializer_class = FocusAssessmentSerializer
    permission_classes = [permissions.IsAuthenticated, IsOwnerOrReadOnly]
    filter_backends = [filters.OrderingFilter]
    ordering_fields = ['date_taken']
    ordering = ['-date_taken']
    
    def get_queryset(self):
        return FocusAssessment.objects.filter(user=self.request.user)
    
    def get_serializer_class(self):
        if self.action == 'create':
            return FocusAssessmentCreateSerializer
        return FocusAssessmentSerializer
    
    def perform_create(self, serializer):
        serializer.save(user=self.request.user)
    
    @action(detail=False, methods=['get'])
    def latest(self, request):
        """
        Get the user's latest focus assessment.
        """
        assessment = self.get_queryset().first()
        if assessment:
            serializer = self.get_serializer(assessment)
            return Response(serializer.data)
        return Response({"detail": "No assessments found."}, status=status.HTTP_404_NOT_FOUND)


class FocusExerciseViewSet(viewsets.ReadOnlyModelViewSet):
    """
    API endpoint for focus exercises (read-only).
    """
    queryset = FocusExercise.objects.all()
    serializer_class = FocusExerciseSerializer
    permission_classes = [permissions.IsAuthenticated]
    filter_backends = [filters.SearchFilter, filters.OrderingFilter]
    search_fields = ['title', 'description', 'exercise_type']
    ordering_fields = ['title', 'difficulty_level', 'duration_minutes']
    
    @action(detail=False, methods=['get'])
    def by_type(self, request):
        """
        Get exercises grouped by type.
        """
        exercise_types = FocusExercise.objects.values_list('exercise_type', flat=True).distinct()
        result = {}
        
        for ex_type in exercise_types:
            exercises = FocusExercise.objects.filter(exercise_type=ex_type)
            serializer = self.get_serializer(exercises, many=True)
            result[ex_type] = serializer.data
        
        return Response(result)
    
    @action(detail=False, methods=['get'])
    def by_difficulty(self, request):
        """
        Get exercises grouped by difficulty level.
        """
        difficulty_levels = FocusExercise.objects.values_list('difficulty_level', flat=True).distinct()
        result = {}
        
        for level in difficulty_levels:
            exercises = FocusExercise.objects.filter(difficulty_level=level)
            serializer = self.get_serializer(exercises, many=True)
            result[level] = serializer.data
        
        return Response(result)
    
    @action(detail=False, methods=['get'])
    def recommended(self, request):
        """
        Get recommended exercises based on user's latest assessment.
        """
        user = request.user
        latest_assessment = FocusAssessment.objects.filter(user=user).order_by('-date_taken').first()
        
        if not latest_assessment:
            # If no assessment, return beginner exercises
            beginner_exercises = FocusExercise.objects.filter(difficulty_level=1)[:5]
            serializer = self.get_serializer(beginner_exercises, many=True)
            return Response(serializer.data)
        
        # Determine areas that need improvement (scores below 5)
        areas_to_improve = []
        if latest_assessment.distractibility_score > 5:  # Higher score means more distractible
            areas_to_improve.append('improves_distractibility')
        if latest_assessment.attention_span_score < 5:
            areas_to_improve.append('improves_attention_span')
        if latest_assessment.multitasking_score < 5:
            areas_to_improve.append('improves_multitasking')
        if latest_assessment.focus_recovery_score < 5:
            areas_to_improve.append('improves_focus_recovery')
        
        # If no specific areas to improve, recommend general exercises
        if not areas_to_improve:
            recommended = FocusExercise.objects.all()[:5]
        else:
            # Filter exercises that improve at least one of the areas
            filter_args = {area: True for area in areas_to_improve}
            recommended = FocusExercise.objects.filter(**filter_args)[:5]
        
        serializer = self.get_serializer(recommended, many=True)
        return Response(serializer.data)


class FocusSessionViewSet(viewsets.ModelViewSet):
    """
    API endpoint for focus sessions.
    """
    serializer_class = FocusSessionSerializer
    permission_classes = [permissions.IsAuthenticated, IsOwnerOrReadOnly]
    filter_backends = [filters.OrderingFilter]
    ordering_fields = ['start_time', 'end_time']
    ordering = ['-start_time']
    
    def get_queryset(self):
        return FocusSession.objects.filter(user=self.request.user)
    
    def get_serializer_class(self):
        if self.action == 'create':
            return FocusSessionCreateSerializer
        return FocusSessionSerializer
    
    def perform_create(self, serializer):
        serializer.save(user=self.request.user)
    
    @action(detail=True, methods=['post'])
    def complete(self, request, pk=None):
        """
        Mark a session as completed and set the end time.
        """
        session = self.get_object()
        
        if session.completed:
            return Response({"detail": "Session is already completed."}, status=status.HTTP_400_BAD_REQUEST)
        
        # Update session with end time and completion status
        session.end_time = timezone.now()
        session.completed = True
        
        # Update with feedback if provided
        effectiveness = request.data.get('effectiveness_rating')
        if effectiveness is not None:
            session.effectiveness_rating = effectiveness
        
        difficulty = request.data.get('difficulty_rating')
        if difficulty is not None:
            session.difficulty_rating = difficulty
        
        notes = request.data.get('notes')
        if notes:
            session.notes = notes
        
        session.save()
        serializer = self.get_serializer(session)
        return Response(serializer.data)
    
    @action(detail=False, methods=['get'])
    def stats(self, request):
        """
        Get statistics about the user's focus sessions.
        """
        user = request.user
        sessions = FocusSession.objects.filter(user=user, completed=True)
        
        if not sessions.exists():
            return Response({"detail": "No completed sessions found."}, status=status.HTTP_404_NOT_FOUND)
        
        # Calculate statistics
        total_sessions = sessions.count()
        total_minutes = sum(session.duration_minutes() or 0 for session in sessions)
        avg_duration = total_minutes / total_sessions if total_sessions > 0 else 0
        
        # Sessions by exercise type
        sessions_by_type = {}
        for session in sessions:
            ex_type = session.exercise.get_exercise_type_display()
            if ex_type in sessions_by_type:
                sessions_by_type[ex_type] += 1
            else:
                sessions_by_type[ex_type] = 1
        
        # Sessions by day (last 30 days)
        thirty_days_ago = timezone.now() - timezone.timedelta(days=30)
        recent_sessions = sessions.filter(start_time__gte=thirty_days_ago)
        sessions_by_day = {}
        
        for session in recent_sessions:
            day = session.start_time.date().isoformat()
            if day in sessions_by_day:
                sessions_by_day[day] += 1
            else:
                sessions_by_day[day] = 1
        
        return Response({
            "total_sessions": total_sessions,
            "total_minutes": total_minutes,
            "average_duration": avg_duration,
            "sessions_by_type": sessions_by_type,
            "sessions_by_day": sessions_by_day
        })


class FocusTrainingPlanViewSet(viewsets.ModelViewSet):
    """
    API endpoint for focus training plans.
    """
    serializer_class = FocusTrainingPlanSerializer
    permission_classes = [permissions.IsAuthenticated, IsOwnerOrReadOnly]
    filter_backends = [filters.OrderingFilter]
    ordering_fields = ['created_at', 'start_date', 'end_date']
    ordering = ['-created_at']
    
    def get_queryset(self):
        return FocusTrainingPlan.objects.filter(user=self.request.user)
    
    def get_serializer_class(self):
        if self.action == 'create':
            return FocusTrainingPlanCreateSerializer
        return FocusTrainingPlanSerializer
    
    def perform_create(self, serializer):
        serializer.save(user=self.request.user)
    
    @action(detail=True, methods=['post'])
    def add_exercise(self, request, pk=None):
        """
        Add an exercise to a training plan.
        """
        plan = self.get_object()
        
        # Validate input
        exercise_id = request.data.get('exercise_id')
        day_number = request.data.get('day_number')
        order = request.data.get('order')
        custom_instructions = request.data.get('custom_instructions', '')
        
        if not all([exercise_id, day_number, order]):
            return Response(
                {"detail": "exercise_id, day_number, and order are required."},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        try:
            exercise = FocusExercise.objects.get(pk=exercise_id)
        except FocusExercise.DoesNotExist:
            return Response(
                {"detail": "Exercise not found."},
                status=status.HTTP_404_NOT_FOUND
            )
        
        # Check if there's already an exercise at this position
        existing = PlanExercise.objects.filter(
            plan=plan,
            day_number=day_number,
            order=order
        ).first()
        
        if existing:
            return Response(
                {"detail": f"There is already an exercise at day {day_number}, order {order}."},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        # Create the plan exercise
        plan_exercise = PlanExercise.objects.create(
            plan=plan,
            exercise=exercise,
            day_number=day_number,
            order=order,
            custom_instructions=custom_instructions
        )
        
        serializer = PlanExerciseSerializer(plan_exercise)
        return Response(serializer.data, status=status.HTTP_201_CREATED)
    
    @action(detail=True, methods=['delete'])
    def remove_exercise(self, request, pk=None):
        """
        Remove an exercise from a training plan.
        """
        plan = self.get_object()
        
        # Validate input
        plan_exercise_id = request.data.get('plan_exercise_id')
        
        if not plan_exercise_id:
            return Response(
                {"detail": "plan_exercise_id is required."},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        try:
            plan_exercise = PlanExercise.objects.get(pk=plan_exercise_id, plan=plan)
        except PlanExercise.DoesNotExist:
            return Response(
                {"detail": "Plan exercise not found."},
                status=status.HTTP_404_NOT_FOUND
            )
        
        plan_exercise.delete()
        return Response(status=status.HTTP_204_NO_CONTENT)
    
    @action(detail=True, methods=['post'])
    def update_status(self, request, pk=None):
        """
        Update the status of a training plan.
        """
        plan = self.get_object()
        
        # Validate input
        status_value = request.data.get('status')
        
        if not status_value:
            return Response(
                {"detail": "status is required."},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        if status_value not in dict(FocusTrainingPlan.STATUS_CHOICES):
            return Response(
                {"detail": f"Invalid status. Must be one of: {', '.join(dict(FocusTrainingPlan.STATUS_CHOICES).keys())}"},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        plan.status = status_value
        plan.save()
        
        serializer = self.get_serializer(plan)
        return Response(serializer.data)
    
    @action(detail=False, methods=['get'])
    def active(self, request):
        """
        Get the user's active training plans.
        """
        active_plans = self.get_queryset().filter(status='in_progress')
        serializer = self.get_serializer(active_plans, many=True)
        return Response(serializer.data)
    
    @action(detail=False, methods=['get'])
    def generate_plan(self, request):
        """
        Generate a personalized training plan based on the user's latest assessment.
        """
        user = request.user
        latest_assessment = FocusAssessment.objects.filter(user=user).order_by('-date_taken').first()
        
        if not latest_assessment:
            return Response(
                {"detail": "Please complete a focus assessment first."},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        # Determine areas that need improvement (scores below 5)
        areas_to_improve = []
        if latest_assessment.distractibility_score > 5:  # Higher score means more distractible
            areas_to_improve.append('improves_distractibility')
        if latest_assessment.attention_span_score < 5:
            areas_to_improve.append('improves_attention_span')
        if latest_assessment.multitasking_score < 5:
            areas_to_improve.append('improves_multitasking')
        if latest_assessment.focus_recovery_score < 5:
            areas_to_improve.append('improves_focus_recovery')
        
        # Create a new plan
        plan = FocusTrainingPlan.objects.create(
            user=user,
            title="Personalized Focus Training Plan",
            description=f"Based on your assessment from {latest_assessment.date_taken.strftime('%Y-%m-%d')}",
            start_date=timezone.now().date(),
            end_date=timezone.now().date() + timezone.timedelta(days=14),  # 2-week plan
            status='not_started'
        )
        
        # Add exercises to the plan
        if areas_to_improve:
            # Get exercises that improve the areas that need improvement
            filter_args = {}
            for area in areas_to_improve:
                filter_args[area] = True
            
            exercises = FocusExercise.objects.filter(**filter_args)
        else:
            # If no specific areas to improve, use general exercises
            exercises = FocusExercise.objects.all()
        
        # Limit to 10 exercises and sort by difficulty
        exercises = exercises.order_by('difficulty_level')[:10]
        
        # Add exercises to the plan (2 per day for 5 days)
        for i, exercise in enumerate(exercises):
            day_number = (i // 2) + 1  # 2 exercises per day
            order = (i % 2) + 1  # Exercise 1 or 2 for the day
            
            PlanExercise.objects.create(
                plan=plan,
                exercise=exercise,
                day_number=day_number,
                order=order
            )
        
        serializer = self.get_serializer(plan)
        return Response(serializer.data, status=status.HTTP_201_CREATED)