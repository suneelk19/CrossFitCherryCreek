import datetime
from django.contrib.auth import get_user_model
from django.test import TestCase
from django.urls import reverse
from django.utils import timezone

from schedules.models import ClassSchedule
from .models import Reservation

User = get_user_model()


class ReservationsTests(TestCase):
    def setUp(self):
        self.u1 = User.objects.create_user('alice', 'alice@example.com', 'StrongPass123!')
        self.u2 = User.objects.create_user('bob', 'bob@example.com', 'StrongPass123!')
        self.schedule = ClassSchedule.objects.create(
            class_name='MetCon', instructor_name='Coach Sam',
            class_date=timezone.localdate() + datetime.timedelta(days=1),
            start_time=datetime.time(18, 0), end_time=datetime.time(19, 0), capacity=1
        )

    def test_unauthenticated_redirects_to_valid_login_url(self):
        for url in [
            reverse('reservation_list'),
            reverse('my_reservations'),
        ]:
            resp = self.client.get(url)
            self.assertRedirects(resp, f'/accounts/login/?next={url}')

        book_url = reverse('book_class', args=[self.schedule.id])
        self.assertRedirects(self.client.post(book_url), f'/accounts/login/?next={book_url}')

    def test_booking_duplicate_capacity_cancel_rebook_and_idor(self):
        self.client.force_login(self.u1)
        book_url = reverse('book_class', args=[self.schedule.id])

        # Book once
        self.assertRedirects(self.client.post(book_url), reverse('my_reservations'))
        self.assertEqual(Reservation.objects.count(), 1)

        # Duplicate prevented
        dup_resp = self.client.post(book_url, follow=True)
        self.assertContains(dup_resp, 'already booked')

        # Capacity enforced for Bob & Bob cannot cancel Alice's booking
        res = Reservation.objects.first()
        self.client.force_login(self.u2)
        full_resp = self.client.post(book_url, follow=True)
        self.assertContains(full_resp, 'Sorry, this class is full.')
        self.assertContains(full_resp, 'alert-danger')
        self.assertEqual(self.client.post(reverse('cancel_reservation', args=[res.id])).status_code, 404)

        # Alice cancels and rebooks same row
        self.client.force_login(self.u1)
        self.assertRedirects(
            self.client.post(reverse('cancel_reservation', args=[res.id])),
            reverse('my_reservations')
        )
        res.refresh_from_db()
        self.assertEqual(res.status, 'Cancelled')
        self.client.post(book_url)
        res.refresh_from_db()
        self.assertEqual(res.status, 'Confirmed')
        self.assertEqual(Reservation.objects.count(), 1)

    def test_get_requests_rejected_on_booking_and_cancel(self):
        self.client.force_login(self.u1)
        self.assertEqual(self.client.get(reverse('book_class', args=[self.schedule.id])).status_code, 405)
        self.assertEqual(self.client.get(reverse('cancel_reservation', args=[1])).status_code, 405)
