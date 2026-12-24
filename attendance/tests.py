import datetime
from django.contrib.auth import get_user_model
from django.db import IntegrityError
from django.test import TestCase
from django.urls import reverse
from django.utils import timezone

from .models import Attendance

User = get_user_model()


class AttendanceTests(TestCase):
    def setUp(self):
        self.u1 = User.objects.create_user('alice', 'alice@example.com', 'StrongPass123!')
        self.u2 = User.objects.create_user('bob', 'bob@example.com', 'StrongPass123!')
        today = timezone.localdate()
        Attendance.objects.create(member=self.u1, attendance_date=today, status='Present')
        Attendance.objects.create(
            member=self.u1, attendance_date=today - datetime.timedelta(days=1), status='Absent'
        )
        Attendance.objects.create(member=self.u2, attendance_date=today, status='Present', notes='Bob private note')

    def test_duplicate_attendance_per_day_blocked(self):
        with self.assertRaises(IntegrityError):
            Attendance.objects.create(member=self.u1, attendance_date=timezone.localdate(), status='Present')

    def test_member_sees_only_own_attendance_and_rate(self):
        self.client.force_login(self.u1)
        resp = self.client.get(reverse('my_attendance'))
        self.assertEqual(resp.status_code, 200)
        self.assertContains(resp, '50.0%')
        self.assertNotContains(resp, 'Bob private note')
