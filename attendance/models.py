
from django.db import models
from django.conf import settings


class Attendance(models.Model):

    STATUS_CHOICES = [
        ('Present', 'Present'),
        ('Absent', 'Absent'),
    ]

    member = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='attendance_records'
    )

    class_schedule = models.ForeignKey(
        'schedules.ClassSchedule',
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='attendance_records'
    )

    marked_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='marked_attendance_records'
    )

    attendance_date = models.DateField()

    check_in_time = models.TimeField(
        null=True,
        blank=True
    )

    status = models.CharField(
        max_length=10,
        choices=STATUS_CHOICES,
        default='Present'
    )

    notes = models.TextField(blank=True)

    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-attendance_date', '-check_in_time']
        constraints = [
            models.UniqueConstraint(
                fields=['member', 'attendance_date'],
                name='unique_member_attendance_per_day'
            )
        ]

    def __str__(self):
        return f"{self.member.username} - {self.attendance_date} - {self.status}"
