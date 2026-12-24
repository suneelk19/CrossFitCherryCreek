
from decimal import Decimal
from django.core.exceptions import ValidationError
from django.core.validators import MaxValueValidator, MinValueValidator
from django.db import models
from django.conf import settings
from django.utils import timezone


class FitnessProgress(models.Model):

    member = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='fitness_progress'
    )

    recorded_date = models.DateField()

    weight = models.DecimalField(
        max_digits=5,
        decimal_places=2,
        validators=[
            MinValueValidator(Decimal('1.00'), message='Weight must be at least 1 kg.'),
            MaxValueValidator(Decimal('500.00'), message='Weight cannot exceed 500 kg.'),
        ],
        help_text='Weight in kilograms'
    )

    body_fat_percentage = models.DecimalField(
        max_digits=5,
        decimal_places=2,
        null=True,
        blank=True,
        validators=[
            MinValueValidator(Decimal('1.00'), message='Body fat percentage must be at least 1%.'),
            MaxValueValidator(Decimal('75.00'), message='Body fat percentage cannot exceed 75%.'),
        ],
        help_text='Optional body fat percentage (1–75%)'
    )

    notes = models.TextField(blank=True)

    created_at = models.DateTimeField(auto_now_add=True)

    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['-recorded_date', '-created_at']

    def clean(self):
        if self.recorded_date and self.recorded_date > timezone.localdate():
            raise ValidationError({'recorded_date': 'Recorded date cannot be in the future.'})

    def __str__(self):
        return f"{self.member.username} - {self.recorded_date}"
