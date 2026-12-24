from rest_framework.routers import DefaultRouter
from .api import (
    AttendanceViewSet,
    ClassScheduleViewSet,
    FitnessProgramViewSet,
    FitnessProgressViewSet,
    ReservationViewSet,
    TrainerViewSet,
    WorkoutPlanViewSet,
)

router = DefaultRouter()
router.register('programs', FitnessProgramViewSet, basename='api-programs')
router.register('trainers', TrainerViewSet, basename='api-trainers')
router.register('schedules', ClassScheduleViewSet, basename='api-schedules')
router.register('workouts', WorkoutPlanViewSet, basename='api-workouts')
router.register('reservations', ReservationViewSet, basename='api-reservations')
router.register('attendance', AttendanceViewSet, basename='api-attendance')
router.register('progress', FitnessProgressViewSet, basename='api-progress')

urlpatterns = router.urls

