from django.core.exceptions import ValidationError
from django.core.validators import MinValueValidator
from django.db import models
from django.utils import timezone


class ClassSchedule(models.Model):

    class_name = models.CharField(max_length=150)

    program = models.ForeignKey(
        'programs.FitnessProgram',
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='class_schedules'
    )

    trainer = models.ForeignKey(
        'trainers.Trainer',
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='class_schedules'
    )

    instructor_name = models.CharField(
        max_length=150,
        blank=True,
        help_text='Auto-filled from assigned trainer when left blank.'
    )

    class_date = models.DateField()

    start_time = models.TimeField()

    end_time = models.TimeField()

    capacity = models.PositiveIntegerField(
        default=20,
        validators=[MinValueValidator(1)]
    )

    description = models.TextField(blank=True)

    is_active = models.BooleanField(default=True)

    created_at = models.DateTimeField(auto_now_add=True)

    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['class_date', 'start_time']
        verbose_name = 'Class Schedule'
        verbose_name_plural = 'Class Schedules'

    def clean(self):
        errors = {}
        if self.start_time and self.end_time and self.end_time <= self.start_time:
            errors['end_time'] = 'End time must be after start time.'
        if self.capacity is not None and self.capacity < 1:
            errors['capacity'] = 'Capacity must be at least 1.'
        if not self.trainer and not (self.instructor_name or '').strip():
            errors['instructor_name'] = 'Assign a trainer or enter an instructor name.'
        if errors:
            raise ValidationError(errors)

    def save(self, *args, **kwargs):
        if self.trainer and not (self.instructor_name or '').strip():
            self.instructor_name = self.trainer.trainer_name
        super().save(*args, **kwargs)

    @property
    def display_instructor(self):
        return self.trainer.trainer_name if self.trainer else self.instructor_name

    @property
    def is_past(self):
        now = timezone.localtime()
        if self.class_date < now.date():
            return True
        if self.class_date == now.date() and self.end_time <= now.time():
            return True
        return False

    def __str__(self):
        return f"{self.class_name} - {self.class_date}"