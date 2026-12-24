import datetime
from django.contrib.auth import get_user_model
from django.test import TestCase
from django.urls import reverse
from django.utils import timezone

from programs.models import FitnessProgram
from progress.models import FitnessProgress
from schedules.models import ClassSchedule
from trainers.models import Trainer

User = get_user_model()


class CoreAndApiTests(TestCase):
    def setUp(self):
        self.user = User.objects.create_user('member1', 'm1@example.com', 'StrongPass123!')
        self.other = User.objects.create_user('member2', 'm2@example.com', 'StrongPass123!')
        self.program = FitnessProgram.objects.create(
            title='Strength 101', description='Build base strength', duration_weeks=8, difficulty='Beginner'
        )
        self.trainer = Trainer.objects.create(
            trainer_name='Coach Alex', email='alex@example.com', phone='5551234567',
            specialization='Strength', experience_years=6
        )
        self.schedule = ClassSchedule.objects.create(
            class_name='Morning WOD', program=self.program, trainer=self.trainer,
            class_date=timezone.localdate() + datetime.timedelta(days=1),
            start_time=datetime.time(9, 0), end_time=datetime.time(10, 0), capacity=10
        )

    def test_homepage_renders_live_counts_and_navbar_links(self):
        resp = self.client.get(reverse('home'))
        self.assertEqual(resp.status_code, 200)
        self.assertContains(resp, 'Strength 101')
        self.assertContains(resp, 'Coach Alex')
        self.assertContains(resp, 'Morning WOD')

        self.client.force_login(self.user)
        auth_resp = self.client.get(reverse('home'))
        self.assertContains(auth_resp, 'Our Trainers')
        self.assertContains(auth_resp, 'My Attendance')
        self.assertContains(auth_resp, 'My Progress')
        self.assertContains(auth_resp, 'My Workouts')

    def test_public_api_endpoints(self):
        self.assertEqual(self.client.get('/api/programs/').status_code, 200)
        self.assertEqual(self.client.get('/api/trainers/').status_code, 200)
        self.assertEqual(self.client.get('/api/schedules/').status_code, 200)

    def test_private_api_requires_auth_and_scopes_to_user(self):
        self.assertIn(self.client.get('/api/reservations/').status_code, (401, 403))
        self.assertIn(self.client.get('/api/attendance/').status_code, (401, 403))
        self.assertIn(self.client.get('/api/progress/').status_code, (401, 403))

        FitnessProgress.objects.create(member=self.other, recorded_date=timezone.localdate(), weight=88)
        self.client.force_login(self.user)
        resp = self.client.get('/api/progress/')
        self.assertEqual(resp.status_code, 200)
        self.assertEqual(len(resp.json()), 0)
