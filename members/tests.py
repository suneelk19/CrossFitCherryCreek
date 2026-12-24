import datetime
from django.contrib.auth import get_user_model
from django.core.exceptions import ValidationError
from django.test import TestCase
from django.urls import reverse
from django.utils import timezone

from .models import MemberProfile, MembershipPlan

User = get_user_model()


class MemberProfileTests(TestCase):
    def setUp(self):
        self.user = User.objects.create_user('alice', 'alice@example.com', 'StrongPass123!')
        self.plan = MembershipPlan.objects.create(
            name='Gold Monthly', plan_type='Monthly', duration_days=30, price='99.00'
        )
        self.profile = MemberProfile.objects.create(
            user=self.user,
            membership_plan=self.plan,
            membership_start=timezone.localdate(),
            membership_end=timezone.localdate() + datetime.timedelta(days=30),
        )

    def test_profile_requires_login(self):
        resp = self.client.get(reverse('member_profile'))
        self.assertRedirects(resp, f"/accounts/login/?next={reverse('member_profile')}")

    def test_profile_displays_membership_plan_and_updates_user_and_profile(self):
        self.client.force_login(self.user)
        get_resp = self.client.get(reverse('member_profile'))
        self.assertContains(get_resp, 'Gold Monthly')
        self.assertContains(get_resp, 'Active')

        post_resp = self.client.post(reverse('member_profile'), {
            'first_name': 'Alice',
            'last_name': 'Smith',
            'email': 'alice.smith@example.com',
            'phone': '+1 555-123-4567',
            'gender': 'Female',
            'address': '123 Cherry Creek',
            'emergency_contact': '5559876543',
        })
        self.assertRedirects(post_resp, reverse('member_profile'))
        self.user.refresh_from_db()
        self.profile.refresh_from_db()
        self.assertEqual(self.user.first_name, 'Alice')
        self.assertEqual(self.profile.phone, '+1 555-123-4567')

    def test_profile_validation_rejects_invalid_dates_and_phone(self):
        self.profile.phone = 'not-a-phone'
        self.profile.date_of_birth = timezone.localdate() + datetime.timedelta(days=1)
        self.profile.membership_end = self.profile.membership_start - datetime.timedelta(days=1)
        with self.assertRaises(ValidationError):
            self.profile.full_clean()
