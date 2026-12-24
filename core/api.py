from django.db.models import Q
from django.utils import timezone
from rest_framework import permissions, serializers, viewsets

from attendance.models import Attendance
from programs.models import FitnessProgram, WorkoutExercise, WorkoutPlan
from progress.models import FitnessProgress
from reservations.models import Reservation
from schedules.models import ClassSchedule
from trainers.models import Trainer


class FitnessProgramSerializer(serializers.ModelSerializer):
    class Meta:
        model = FitnessProgram
        fields = ['id', 'title', 'description', 'duration_weeks', 'difficulty', 'is_active']


class TrainerSerializer(serializers.ModelSerializer):
    class Meta:
        model = Trainer
        fields = ['id', 'trainer_name', 'specialization', 'experience_years', 'bio', 'is_active']


class ClassScheduleSerializer(serializers.ModelSerializer):
    display_instructor = serializers.CharField(read_only=True)

    class Meta:
        model = ClassSchedule
        fields = [
            'id', 'class_name', 'program', 'trainer', 'display_instructor',
            'class_date', 'start_time', 'end_time', 'capacity', 'description', 'is_active'
        ]


class WorkoutExerciseSerializer(serializers.ModelSerializer):
    class Meta:
        model = WorkoutExercise
        fields = ['id', 'order', 'exercise_name', 'sets', 'reps', 'rest_seconds', 'notes']


class WorkoutPlanSerializer(serializers.ModelSerializer):
    exercises = WorkoutExerciseSerializer(many=True, read_only=True)

    class Meta:
        model = WorkoutPlan
        fields = [
            'id', 'title', 'description', 'program', 'trainer', 'difficulty',
            'duration_minutes', 'scheduled_date', 'is_active', 'exercises'
        ]


class ReservationSerializer(serializers.ModelSerializer):
    class_name = serializers.CharField(source='class_schedule.class_name', read_only=True)
    class_date = serializers.DateField(source='class_schedule.class_date', read_only=True)

    class Meta:
        model = Reservation
        fields = ['id', 'class_schedule', 'class_name', 'class_date', 'status', 'booking_date', 'updated_at']
        read_only_fields = ['status', 'booking_date', 'updated_at']


class AttendanceSerializer(serializers.ModelSerializer):
    class Meta:
        model = Attendance
        fields = ['id', 'class_schedule', 'attendance_date', 'check_in_time', 'status', 'notes']


class FitnessProgressSerializer(serializers.ModelSerializer):
    class Meta:
        model = FitnessProgress
        fields = ['id', 'recorded_date', 'weight', 'body_fat_percentage', 'notes', 'created_at', 'updated_at']
        read_only_fields = ['created_at', 'updated_at']


class FitnessProgramViewSet(viewsets.ReadOnlyModelViewSet):
    queryset = FitnessProgram.objects.filter(is_active=True)
    serializer_class = FitnessProgramSerializer
    permission_classes = [permissions.AllowAny]


class TrainerViewSet(viewsets.ReadOnlyModelViewSet):
    queryset = Trainer.objects.filter(is_active=True)
    serializer_class = TrainerSerializer
    permission_classes = [permissions.AllowAny]


class ClassScheduleViewSet(viewsets.ReadOnlyModelViewSet):
    serializer_class = ClassScheduleSerializer
    permission_classes = [permissions.AllowAny]

    def get_queryset(self):
        now = timezone.localtime()
        return ClassSchedule.objects.filter(is_active=True).filter(
            Q(class_date__gt=now.date()) |
            Q(class_date=now.date(), end_time__gt=now.time())
        ).select_related('trainer', 'program').order_by('class_date', 'start_time')


class WorkoutPlanViewSet(viewsets.ReadOnlyModelViewSet):
    serializer_class = WorkoutPlanSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        user = self.request.user
        trainer = getattr(user, 'trainer_profile', None)
        if user.is_staff:
            return WorkoutPlan.objects.all().prefetch_related('exercises')
        if trainer and trainer.is_active:
            return WorkoutPlan.objects.filter(
                Q(trainer=trainer) | Q(member__isnull=True, is_active=True)
            ).prefetch_related('exercises').distinct()
        return WorkoutPlan.objects.filter(
            is_active=True
        ).filter(
            Q(member=user) | Q(member__isnull=True)
        ).prefetch_related('exercises')


class ReservationViewSet(viewsets.ReadOnlyModelViewSet):
    serializer_class = ReservationSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        return Reservation.objects.filter(member=self.request.user).select_related('class_schedule')


class AttendanceViewSet(viewsets.ReadOnlyModelViewSet):
    serializer_class = AttendanceSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        return Attendance.objects.filter(member=self.request.user).select_related('class_schedule')


class FitnessProgressViewSet(viewsets.ModelViewSet):
    serializer_class = FitnessProgressSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        return FitnessProgress.objects.filter(member=self.request.user)

    def perform_create(self, serializer):
        serializer.save(member=self.request.user)

