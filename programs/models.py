
from django.conf import settings
from django.core.validators import MinValueValidator
from django.db import models


class FitnessProgram(models.Model):

    DIFFICULTY_CHOICES = [
        ('Beginner', 'Beginner'),
        ('Intermediate', 'Intermediate'),
        ('Advanced', 'Advanced'),
    ]

    title = models.CharField(max_length=200)

    description = models.TextField()

    duration_weeks = models.PositiveIntegerField(
        validators=[MinValueValidator(1)],
        help_text="Duration of the program in weeks"
    )

    difficulty = models.CharField(
        max_length=20,
        choices=DIFFICULTY_CHOICES,
        default='Beginner'
    )

    is_active = models.BooleanField(default=True)

    created_at = models.DateTimeField(auto_now_add=True)

    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['title']
        verbose_name = 'Fitness Program'
        verbose_name_plural = 'Fitness Programs'

    def __str__(self):
        return self.title


class WorkoutPlan(models.Model):

    DIFFICULTY_CHOICES = FitnessProgram.DIFFICULTY_CHOICES

    title = models.CharField(max_length=200)

    description = models.TextField()

    program = models.ForeignKey(
        FitnessProgram,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='workout_plans'
    )

    trainer = models.ForeignKey(
        'trainers.Trainer',
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='workout_plans'
    )

    member = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        null=True,
        blank=True,
        related_name='workout_plans',
        help_text='Leave blank to make this a general workout plan visible to all members.'
    )

    difficulty = models.CharField(
        max_length=20,
        choices=DIFFICULTY_CHOICES,
        default='Beginner'
    )

    duration_minutes = models.PositiveIntegerField(
        default=45,
        validators=[MinValueValidator(5)],
        help_text='Estimated session duration in minutes.'
    )

    scheduled_date = models.DateField(null=True, blank=True)

    is_active = models.BooleanField(default=True)

    created_at = models.DateTimeField(auto_now_add=True)

    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['-created_at']
        verbose_name = 'Workout Plan'
        verbose_name_plural = 'Workout Plans'

    def __str__(self):
        if self.member:
            return f"{self.title} ({self.member.username})"
        return f"{self.title} (General)"


class WorkoutExercise(models.Model):

    workout_plan = models.ForeignKey(
        WorkoutPlan,
        on_delete=models.CASCADE,
        related_name='exercises'
    )

    exercise_name = models.CharField(max_length=150)

    sets = models.PositiveIntegerField(
        default=3,
        validators=[MinValueValidator(1)]
    )

    reps = models.CharField(
        max_length=50,
        help_text='e.g., 10, 8-12, 30 sec, AMRAP'
    )

    rest_seconds = models.PositiveIntegerField(
        null=True,
        blank=True,
        help_text='Optional rest interval in seconds.'
    )

    notes = models.CharField(max_length=255, blank=True)

    order = models.PositiveIntegerField(default=1)

    class Meta:
        ordering = ['order', 'id']
        verbose_name = 'Workout Exercise'
        verbose_name_plural = 'Workout Exercises'

    def __str__(self):
        return f"{self.exercise_name} ({self.sets} x {self.reps})"
