from django.contrib.auth import get_user_model
from django.test import TestCase
from django.urls import reverse
from members.models import MemberProfile

User = get_user_model()


class AccountsTests(TestCase):
    def test_registration_creates_profile_and_shows_success_on_home(self):
        resp = self.client.post(reverse('register'), {
            'first_name': 'Jane',
            'last_name': 'Doe',
            'email': 'jane@example.com',
            'username': 'janedoe',
            'password1': 'StrongPass123!',
            'password2': 'StrongPass123!',
        }, follow=True)
        self.assertEqual(resp.status_code, 200)
        self.assertTrue(User.objects.filter(username='janedoe').exists())
        self.assertTrue(MemberProfile.objects.filter(user__username='janedoe').exists())
        self.assertContains(resp, 'Your account has been created successfully!')

    def test_duplicate_email_case_insensitive_rejected(self):
        User.objects.create_user('first', 'dup@example.com', 'StrongPass123!')
        resp = self.client.post(reverse('register'), {
            'first_name': 'Second',
            'last_name': 'User',
            'email': 'DUP@example.com',
            'username': 'seconduser',
            'password1': 'StrongPass123!',
            'password2': 'StrongPass123!',
        })
        self.assertEqual(resp.status_code, 200)
        self.assertFalse(User.objects.filter(username='seconduser').exists())
        self.assertContains(resp, 'This email address is already registered.')

    def test_login_logout_and_password_change_views(self):
        user = User.objects.create_user('tester', 't@example.com', 'OldPass1234!')
        login_resp = self.client.post(reverse('login'), {
            'username': 'tester',
            'password': 'OldPass1234!',
        })
        self.assertRedirects(login_resp, reverse('home'))
        self.assertEqual(self.client.get(reverse('password_change')).status_code, 200)
        logout_resp = self.client.post(reverse('logout'))
        self.assertRedirects(logout_resp, reverse('home'))
        self.assertEqual(self.client.get(reverse('password_change')).status_code, 302)
