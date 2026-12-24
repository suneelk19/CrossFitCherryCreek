import datetime
from django.core.exceptions import ValidationError
from django.test import TestCase
from django.urls import reverse
from django.utils import timezone

from trainers.models import Trainer
from .models import ClassSchedule


class ClassScheduleTests(TestCase):
    def setUp(self):
        self.trainer = Trainer.objects.create(
            trainer_name='Coach Lee', email='lee@example.com', phone='5553334444',
            specialization='CrossFit', experience_years=4
        )
        self.future_class = ClassSchedule.objects.create(
            class_name='Tomorrow WOD', trainer=self.trainer,
            class_date=timezone.localdate() + datetime.timedelta(days=1),
            start_time=datetime.time(8, 0), end_time=datetime.time(9, 0), capacity=15
        )
        self.past_class = ClassSchedule.objects.create(
            class_name='Yesterday WOD', trainer=self.trainer,
            class_date=timezone.localdate() - datetime.timedelta(days=1),
            start_time=datetime.time(8, 0), end_time=datetime.time(9, 0), capacity=15
        )

    def test_schedule_list_filters_past_classes_and_shows_upcoming(self):
        resp = self.client.get(reverse('schedule_list'))
        self.assertEqual(resp.status_code, 200)
        self.assertContains(resp, 'Tomorrow WOD')
        self.assertNotContains(resp, 'Yesterday WOD')
        self.assertContains(resp, 'Coach Lee')

    def test_schedule_clean_rejects_invalid_time_range(self):
        bad = ClassSchedule(
            class_name='Bad Time', trainer=self.trainer,
            class_date=timezone.localdate() + datetime.timedelta(days=2),
            start_time=datetime.time(10, 0), end_time=datetime.time(9, 0), capacity=10
        )
        with self.assertRaises(ValidationError):
            bad.full_clean()

    def test_schedule_detail_renders(self):
        resp = self.client.get(reverse('schedule_detail', args=[self.future_class.pk]))
        self.assertEqual(resp.status_code, 200)
        self.assertContains(resp, '15 of 15 remaining')
