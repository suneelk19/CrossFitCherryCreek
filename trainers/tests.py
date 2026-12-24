import datetime
from django.contrib.auth import get_user_model
from django.test import TestCase
from django.urls import reverse
from django.utils import timezone

from attendance.models import Attendance
from programs.models import WorkoutPlan
from progress.models import FitnessProgress
from reservations.models import Reservation
from schedules.models import ClassSchedule
from .models import Trainer

User = get_user_model()


class TrainerRoleAndDashboardTests(TestCase):
    def setUp(self):
        self.trainer_user = User.objects.create_user('coach1', 'c1@example.com', 'StrongPass123!')
        self.other_member = User.objects.create_user('outsider', 'out@example.com', 'StrongPass123!')
        self.assigned_member = User.objects.create_user('athlete', 'ath@example.com', 'StrongPass123!')
        self.trainer = Trainer.objects.create(
            user=self.trainer_user,
            trainer_name='Coach Maya',
            email='maya@example.com',
            phone='5551112222',
            specialization='HIIT',
            experience_years=5,
        )
        self.schedule = ClassSchedule.objects.create(
            class_name='HIIT Burn', trainer=self.trainer,
            class_date=timezone.localdate() + datetime.timedelta(days=1),
            start_time=datetime.time(17, 0), end_time=datetime.time(18, 0), capacity=15
        )
        Reservation.objects.create(member=self.assigned_member, class_schedule=self.schedule, status='Confirmed')
        FitnessProgress.objects.create(member=self.assigned_member, recorded_date=timezone.localdate(), weight=72)
        WorkoutPlan.objects.create(
            title='HIIT Plan', description='Fast intervals', trainer=self.trainer, member=self.assigned_member
        )

    def test_member_cannot_access_trainer_dashboard(self):
        self.client.force_login(self.other_member)
        self.assertEqual(self.client.get(reverse('trainer_dashboard')).status_code, 403)

    def test_trainer_can_access_dashboard_and_assigned_member_performance(self):
        self.client.force_login(self.trainer_user)
        self.assertContains(self.client.get(reverse('trainer_dashboard')), 'HIIT Burn')
        perf_resp = self.client.get(reverse('trainer_member_performance', args=[self.assigned_member.id]))
        self.assertEqual(perf_resp.status_code, 200)
        self.assertContains(perf_resp, '72.00')

    def test_trainer_cannot_view_unassigned_member_performance(self):
        self.client.force_login(self.trainer_user)
        resp = self.client.get(reverse('trainer_member_performance', args=[self.other_member.id]))
        self.assertEqual(resp.status_code, 403)

    def test_trainer_can_mark_attendance_for_own_schedule(self):
        self.client.force_login(self.trainer_user)
        url = reverse('manage_schedule_attendance', args=[self.schedule.id])
        resp = self.client.post(url, {
            f'status_{self.assigned_member.id}': 'Present',
            f'notes_{self.assigned_member.id}': 'Great form',
        })
        self.assertRedirects(resp, url)
        att = Attendance.objects.get(member=self.assigned_member, attendance_date=self.schedule.class_date)
        self.assertEqual(att.status, 'Present')
        self.assertEqual(att.class_schedule, self.schedule)
