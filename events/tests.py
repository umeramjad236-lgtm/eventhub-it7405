from datetime import timedelta
from decimal import Decimal

from django.contrib.auth import get_user_model
from django.test import TestCase
from django.urls import reverse
from django.utils import timezone

from .models import Attendee, Event, Registration

User = get_user_model()


class EventHubTests(TestCase):
    def setUp(self):
        self.organiser = User.objects.create_user("org", "o@example.com", "pw12345!", is_staff=True)
        self.attendee = User.objects.create_user("att", "a@example.com", "pw12345!")
        start = timezone.now() + timedelta(days=5)
        self.event = Event.objects.create(
            title="Test Event", description="Desc", category="technology",
            venue="Hall", city="Manama", start_datetime=start,
            end_datetime=start + timedelta(hours=2), capacity=5,
            price=Decimal("0"), tags=["a"], organiser=self.organiser,
        )

    def _register(self, tickets, status=Registration.Status.CONFIRMED):
        return Registration.objects.create(
            event=self.event, user=self.attendee,
            attendee=Attendee(full_name="A", email="a@example.com"),
            tickets=tickets, status=status,
        )

    # ---- model logic --------------------------------------------------------
    def test_seats_left_counts_active_registrations_only(self):
        self._register(2)
        self._register(1, status=Registration.Status.CANCELLED)
        self.assertEqual(self.event.seats_taken, 2)
        self.assertEqual(self.event.seats_left, 3)

    def test_embedded_attendee_is_saved_inside_registration(self):
        reg = self._register(1)
        reg.refresh_from_db()
        self.assertEqual(reg.attendee.email, "a@example.com")

    # ---- views --------------------------------------------------------------
    def test_home_lists_published_events(self):
        response = self.client.get(reverse("home"))
        self.assertContains(response, "Test Event")

    def test_malformed_id_returns_404(self):
        response = self.client.get(reverse("event_detail", args=["not-an-object-id"]))
        self.assertEqual(response.status_code, 404)

    def test_register_requires_login(self):
        response = self.client.get(reverse("register_for_event", args=[str(self.event.pk)]))
        self.assertEqual(response.status_code, 302)

    def test_registration_cannot_exceed_capacity(self):
        self.client.login(username="att", password="pw12345!")
        response = self.client.post(
            reverse("register_for_event", args=[str(self.event.pk)]),
            {"full_name": "A", "email": "a@example.com", "phone": "", "tickets": 6},
        )
        self.assertEqual(response.status_code, 200)  # form re-rendered with an error
        self.assertEqual(Registration.objects.count(), 0)

    def test_successful_registration(self):
        self.client.login(username="att", password="pw12345!")
        self.client.post(
            reverse("register_for_event", args=[str(self.event.pk)]),
            {"full_name": "A", "email": "a@example.com", "phone": "", "tickets": 2},
        )
        self.assertEqual(Registration.objects.count(), 1)
        self.assertEqual(self.event.seats_taken, 2)

    def test_attendee_cannot_open_organiser_dashboard(self):
        self.client.login(username="att", password="pw12345!")
        response = self.client.get(reverse("dashboard"))
        self.assertEqual(response.status_code, 302)

    def test_organiser_can_approve_pending_registration(self):
        reg = self._register(1, status=Registration.Status.PENDING)
        self.client.login(username="org", password="pw12345!")
        self.client.post(reverse("registration_set_status", args=[str(reg.pk), "approve"]))
        reg.refresh_from_db()
        self.assertEqual(reg.status, Registration.Status.CONFIRMED)
