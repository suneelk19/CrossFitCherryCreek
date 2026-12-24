import datetime
from django.contrib.auth import get_user_model
from django.test import TestCase
from django.urls import reverse
from django.utils import timezone

from .forms import FitnessProgressForm
from .models import FitnessProgress

User = get_user_model()


class FitnessProgressTests(TestCase):
    def setUp(self):
        self.u1 = User.objects.create_user('alice', 'alice@example.com', 'StrongPass123!')
        self.u2 = User.objects.create_user('bob', 'bob@example.com', 'StrongPass123!')
        self.today = timezone.localdate()
        self.record = FitnessProgress.objects.create(
            member=self.u1, recorded_date=self.today, weight='70.00', body_fat_percentage='20.00'
        )

    def test_form_rejects_out_of_range_and_future_values(self):
        bad_range = FitnessProgressForm(data={
            'recorded_date': str(self.today), 'weight': '-50', 'body_fat_percentage': '150', 'notes': ''
        })
        self.assertFalse(bad_range.is_valid())
        self.assertIn('weight', bad_range.errors)
        self.assertIn('body_fat_percentage', bad_range.errors)

        future = FitnessProgressForm(data={
            'recorded_date': str(self.today + datetime.timedelta(days=2)),
            'weight': '70', 'body_fat_percentage': '20', 'notes': ''
        })
        self.assertFalse(future.is_valid())
        self.assertIn('recorded_date', future.errors)

    def test_edit_and_delete_own_progress_and_block_idor(self):
        self.client.force_login(self.u2)
        self.assertEqual(self.client.get(reverse('edit_progress', args=[self.record.pk])).status_code, 404)
        self.assertEqual(self.client.post(reverse('delete_progress', args=[self.record.pk])).status_code, 404)

        self.client.force_login(self.u1)
        edit_resp = self.client.post(reverse('edit_progress', args=[self.record.pk]), {
            'recorded_date': str(self.today),
            'weight': '68.50',
            'body_fat_percentage': '18.50',
            'notes': 'Updated',
        })
        self.assertRedirects(edit_resp, reverse('progress_list'))
        self.record.refresh_from_db()
        self.assertEqual(str(self.record.weight), '68.50')

        del_resp = self.client.post(reverse('delete_progress', args=[self.record.pk]))
        self.assertRedirects(del_resp, reverse('progress_list'))
        self.assertFalse(FitnessProgress.objects.filter(pk=self.record.pk).exists())
