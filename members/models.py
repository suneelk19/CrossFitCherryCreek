from django.core.exceptions import ValidationError
from django.core.validators import RegexValidator
from django.db import models
from django.contrib.auth.models import User
from django.utils import timezone


phone_validator = RegexValidator(
    regex=r'^\+?[0-9\s\-]{7,15}$',
    message='Enter a valid phone number (7–15 digits, optional +, spaces, or hyphens).'
)


class MembershipPlan(models.Model):

    PLAN_CHOICES = [
        ('Monthly', 'Monthly'),
        ('Quarterly', 'Quarterly'),
        ('Half-Yearly', 'Half-Yearly'),
        ('Yearly', 'Yearly'),
    ]

    name = models.CharField(max_length=100)

    plan_type = models.CharField(
        max_length=20,
        choices=PLAN_CHOICES
    )

    duration_days = models.PositiveIntegerField()

    price = models.DecimalField(
        max_digits=10,
        decimal_places=2
    )

    description = models.TextField(blank=True)

    is_active = models.BooleanField(default=True)

    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['duration_days', 'price']

    def clean(self):
        if self.duration_days is not None and self.duration_days < 1:
            raise ValidationError({'duration_days': 'Duration must be at least 1 day.'})
        if self.price is not None and self.price < 0:
            raise ValidationError({'price': 'Price cannot be negative.'})

    def __str__(self):
        return self.name


class MemberProfile(models.Model):

    GENDER_CHOICES = [
        ('Male', 'Male'),
        ('Female', 'Female'),
        ('Other', 'Other'),
    ]

    user = models.OneToOneField(
        User,
        on_delete=models.CASCADE,
        related_name='member_profile'
    )

    phone = models.CharField(
        max_length=15,
        blank=True,
        validators=[phone_validator]
    )

    date_of_birth = models.DateField(
        null=True,
        blank=True
    )

    gender = models.CharField(
        max_length=10,
        choices=GENDER_CHOICES,
        blank=True
    )

    address = models.TextField(blank=True)

    emergency_contact = models.CharField(
        max_length=15,
        blank=True,
        validators=[phone_validator]
    )

    membership_plan = models.ForeignKey(
        MembershipPlan,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='members'
    )

    membership_start = models.DateField(
        null=True,
        blank=True
    )

    membership_end = models.DateField(
        null=True,
        blank=True
    )

    created_at = models.DateTimeField(auto_now_add=True)

    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['user__username']

    def clean(self):
        errors = {}
        if self.date_of_birth and self.date_of_birth > timezone.localdate():
            errors['date_of_birth'] = 'Date of birth cannot be in the future.'
        if self.membership_start and self.membership_end and self.membership_end < self.membership_start:
            errors['membership_end'] = 'Membership end date must be on or after the start date.'
        if errors:
            raise ValidationError(errors)

    @property
    def is_membership_active(self):
        if not self.membership_plan:
            return False
        today = timezone.localdate()
        if self.membership_start and today < self.membership_start:
            return False
        if self.membership_end and today > self.membership_end:
            return False
        return True

    def __str__(self):
        return self.user.username