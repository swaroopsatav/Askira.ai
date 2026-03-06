from django.urls import path, include
from rest_framework.routers import DefaultRouter
from . import views

router = DefaultRouter()
router.register(r'assessments', views.FocusAssessmentViewSet, basename='focus-assessment')
router.register(r'exercises', views.FocusExerciseViewSet, basename='focus-exercise')
router.register(r'sessions', views.FocusSessionViewSet, basename='focus-session')
router.register(r'plans', views.FocusTrainingPlanViewSet, basename='focus-training-plan')

urlpatterns = [
    path('', include(router.urls)),
]