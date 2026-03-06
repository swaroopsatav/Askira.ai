from django.test import TestCase
from django.contrib.auth import get_user_model
from django.utils import timezone
from datetime import timedelta
from .models import FocusAssessment, FocusExercise, FocusSession, FocusTrainingPlan, PlanExercise

User = get_user_model()


class FocusTrainingModelsTestCase(TestCase):
    def setUp(self):
        # Create a test user
        self.user = User.objects.create_user(
            username='testuser',
            email='test@example.com',
            password='testpassword'
        )
        
        # Create a test exercise
        self.exercise = FocusExercise.objects.create(
            title='Test Exercise',
            description='A test exercise for focus training',
            duration_minutes=15,
            difficulty_level=1,
            exercise_type='meditation',
            improves_distractibility=True,
            improves_attention_span=True,
            instructions='Follow these test instructions',
            tips='Test tips'
        )
        
        # Create a test assessment
        self.assessment = FocusAssessment.objects.create(
            user=self.user,
            distractibility_score=7,
            attention_span_score=4,
            multitasking_score=5,
            focus_recovery_score=3,
            noise_sensitivity=8,
            visual_sensitivity=6,
            preferred_study_time='morning'
        )
        
        # Create a test session
        self.session = FocusSession.objects.create(
            user=self.user,
            exercise=self.exercise,
            start_time=timezone.now() - timedelta(hours=1),
            end_time=timezone.now(),
            completed=True,
            effectiveness_rating=8,
            difficulty_rating=3,
            notes='Test session notes'
        )
        
        # Create a test training plan
        self.plan = FocusTrainingPlan.objects.create(
            user=self.user,
            title='Test Training Plan',
            description='A test training plan',
            start_date=timezone.now().date(),
            end_date=timezone.now().date() + timedelta(days=14),
            status='not_started'
        )
        
        # Add the exercise to the plan
        self.plan_exercise = PlanExercise.objects.create(
            plan=self.plan,
            exercise=self.exercise,
            day_number=1,
            order=1,
            custom_instructions='Test custom instructions'
        )

    def test_focus_assessment_creation(self):
        """Test that a focus assessment can be created"""
        self.assertEqual(self.assessment.user, self.user)
        self.assertEqual(self.assessment.distractibility_score, 7)
        self.assertEqual(self.assessment.attention_span_score, 4)
        self.assertEqual(self.assessment.preferred_study_time, 'morning')

    def test_focus_exercise_creation(self):
        """Test that a focus exercise can be created"""
        self.assertEqual(self.exercise.title, 'Test Exercise')
        self.assertEqual(self.exercise.duration_minutes, 15)
        self.assertEqual(self.exercise.exercise_type, 'meditation')
        self.assertTrue(self.exercise.improves_distractibility)
        self.assertTrue(self.exercise.improves_attention_span)

    def test_focus_session_creation(self):
        """Test that a focus session can be created"""
        self.assertEqual(self.session.user, self.user)
        self.assertEqual(self.session.exercise, self.exercise)
        self.assertTrue(self.session.completed)
        self.assertEqual(self.session.effectiveness_rating, 8)
        self.assertEqual(self.session.difficulty_rating, 3)

    def test_focus_session_duration(self):
        """Test that the duration_minutes method works correctly"""
        # The session was created with a 1-hour difference between start and end
        self.assertEqual(self.session.duration_minutes(), 60)

    def test_focus_training_plan_creation(self):
        """Test that a focus training plan can be created"""
        self.assertEqual(self.plan.user, self.user)
        self.assertEqual(self.plan.title, 'Test Training Plan')
        self.assertEqual(self.plan.status, 'not_started')
        self.assertEqual((self.plan.end_date - self.plan.start_date).days, 14)

    def test_plan_exercise_creation(self):
        """Test that a plan exercise can be created"""
        self.assertEqual(self.plan_exercise.plan, self.plan)
        self.assertEqual(self.plan_exercise.exercise, self.exercise)
        self.assertEqual(self.plan_exercise.day_number, 1)
        self.assertEqual(self.plan_exercise.order, 1)
        self.assertEqual(self.plan_exercise.custom_instructions, 'Test custom instructions')

    def test_plan_exercise_relationship(self):
        """Test the relationship between plan and exercises"""
        self.assertEqual(self.plan.exercises.count(), 1)
        self.assertEqual(self.plan.exercises.first(), self.exercise)