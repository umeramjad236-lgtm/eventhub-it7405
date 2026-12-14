"""
Data model for EventHub.

Data-modelling decisions (see report, Task 2):

* ``Attendee``      - EMBEDDED document inside ``Registration`` (one-to-one).
                      The attendee's contact details are always read together
                      with the registration, so they live in the same document.
* ``Event``         - top-level document. ``tags`` is an ARRAY of strings.
* ``Registration``  - top-level document that REFERENCES ``Event`` and the
                      user (one event -> many registrations, i.e. one-to-many).
                      Registrations are not embedded in the event because the
                      list is unbounded and changes constantly.
"""
from django.conf import settings
from django.core.validators import MaxValueValidator, MinValueValidator
from django.db import models
from django.db.models import Sum
from django.urls import reverse
from django.utils import timezone
from django_mongodb_backend.fields import ArrayField, EmbeddedModelField
from django_mongodb_backend.models import EmbeddedModel


class Attendee(EmbeddedModel):
    """Contact details stored *inside* a registration document."""

    full_name = models.CharField(max_length=120)
    email = models.EmailField()
    phone = models.CharField(max_length=30, blank=True)

    def __str__(self):
        return f"{self.full_name} <{self.email}>"


class Event(models.Model):
    class Category(models.TextChoices):
        TECH = "technology", "Technology"
        BUSINESS = "business", "Business"
        ARTS = "arts", "Arts & Culture"
        SPORTS = "sports", "Sports & Wellness"
        EDUCATION = "education", "Education"
        SOCIAL = "social", "Social"

    class Status(models.TextChoices):
        DRAFT = "draft", "Draft"
        PUBLISHED = "published", "Published"
        CANCELLED = "cancelled", "Cancelled"

    title = models.CharField(max_length=150)
    description = models.TextField()
    category = models.CharField(max_length=20, choices=Category.choices)
    venue = models.CharField(max_length=150)
    city = models.CharField(max_length=80)
    start_datetime = models.DateTimeField()
    end_datetime = models.DateTimeField()
    capacity = models.PositiveIntegerField(
        validators=[MinValueValidator(1), MaxValueValidator(100000)]
    )
    price = models.DecimalField(max_digits=8, decimal_places=2, default=0)
    tags = ArrayField(
        models.CharField(max_length=30),
        blank=True,
        default=list,
        help_text="Comma-separated keywords, e.g. python, workshop, beginners",
    )
    requires_approval = models.BooleanField(
        default=False,
        help_text="If ticked, registrations stay Pending until the organiser approves them.",
    )
    status = models.CharField(
        max_length=12, choices=Status.choices, default=Status.PUBLISHED
    )
    organiser = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="events"
    )
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["start_datetime"]
        indexes = [
            # Supports: browse published events by category, soonest first.
            models.Index(
                fields=["status", "category", "start_datetime"],
                name="event_status_cat_start_idx",
            ),
        ]

    def __str__(self):
        return self.title

    def get_absolute_url(self):
        return reverse("event_detail", args=[str(self.pk)])

    # ---- capacity helpers --------------------------------------------------
    @property
    def seats_taken(self):
        """Tickets held by Pending + Confirmed registrations."""
        total = self.registrations.filter(
            status__in=[Registration.Status.PENDING, Registration.Status.CONFIRMED]
        ).aggregate(total=Sum("tickets"))["total"]
        return total or 0

    @property
    def seats_left(self):
        return max(self.capacity - self.seats_taken, 0)

    @property
    def is_full(self):
        return self.seats_left == 0

    @property
    def percent_full(self):
        return min(round(self.seats_taken * 100 / self.capacity), 100)

    @property
    def is_upcoming(self):
        return self.start_datetime >= timezone.now()

    @property
    def is_open_for_registration(self):
        return (
            self.status == self.Status.PUBLISHED
            and self.is_upcoming
            and not self.is_full
        )


class Registration(models.Model):
    class Status(models.TextChoices):
        PENDING = "pending", "Pending approval"
        CONFIRMED = "confirmed", "Confirmed"
        CANCELLED = "cancelled", "Cancelled"

    event = models.ForeignKey(
        Event, on_delete=models.CASCADE, related_name="registrations"
    )
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="registrations"
    )
    attendee = EmbeddedModelField(Attendee, null=True, blank=True)
    tickets = models.PositiveSmallIntegerField(
        default=1, validators=[MinValueValidator(1), MaxValueValidator(10)]
    )
    status = models.CharField(
        max_length=12, choices=Status.choices, default=Status.CONFIRMED
    )
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["-created_at"]
        indexes = [
            # Supports: list the registrations of one event filtered by status.
            models.Index(fields=["event", "status"], name="reg_event_status_idx"),
            models.Index(fields=["user", "-created_at"], name="reg_user_created_idx"),
        ]

    def __str__(self):
        return f"{self.attendee.full_name if self.attendee else self.user} -> {self.event}"

    @property
    def is_active(self):
        return self.status in (self.Status.PENDING, self.Status.CONFIRMED)

    @property
    def total_price(self):
        return self.event.price * self.tickets
