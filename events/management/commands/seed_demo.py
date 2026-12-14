"""
Populate the database with demo users, events and registrations.

    python manage.py seed_demo          # add demo data (safe to re-run)
    python manage.py seed_demo --reset  # wipe events/registrations first
"""
from datetime import timedelta
from decimal import Decimal

from django.contrib.auth import get_user_model
from django.core.management.base import BaseCommand
from django.utils import timezone

from events.models import Attendee, Event, Registration

User = get_user_model()

EVENTS = [
    ("Python for Data Analysis Workshop", "technology", "Bahrain Polytechnic", "Isa Town", 7, 3, 40, "0", ["python", "data", "workshop"], False),
    ("Startup Pitch Night", "business", "Bahrain Bay Hub", "Manama", 10, 2, 120, "5.000", ["startup", "networking"], True),
    ("Gulf Calligraphy Exhibition", "arts", "National Museum", "Manama", 14, 5, 200, "0", ["art", "exhibition"], False),
    ("Sunrise 10K Fun Run", "sports", "Bahrain International Circuit", "Sakhir", 18, 3, 300, "3.000", ["running", "health"], False),
    ("Intro to MongoDB Meetup", "technology", "Innovation Lab", "Manama", 5, 2, 25, "0", ["mongodb", "nosql", "meetup"], False),
    ("Career Skills Seminar", "education", "University Auditorium", "Sakhir", 21, 2, 150, "0", ["career", "students"], False),
    ("Community Iftar Social", "social", "Al Fateh Garden", "Manama", 25, 3, 80, "2.000", ["community", "food"], True),
    ("AI in Business Summit", "business", "Four Seasons Ballroom", "Manama", 30, 8, 250, "25.000", ["ai", "summit"], True),
    ("Django Web Dev Bootcamp", "technology", "Tech Park", "Muharraq", 12, 6, 30, "15.000", ["django", "bootstrap", "python"], False),
    ("Photography Walk: Old Muharraq", "arts", "Bu Maher Fort", "Muharraq", 9, 3, 20, "0", ["photography", "walk"], False),
    ("Yoga by the Sea", "sports", "Marassi Beach", "Diyar Al Muharraq", 16, 1, 35, "4.000", ["yoga", "wellness"], False),
    ("Women in Tech Panel", "technology", "Tamkeen Auditorium", "Manama", 35, 2, 100, "0", ["community", "panel"], False),
]


class Command(BaseCommand):
    help = "Create demo users, events and registrations."

    def add_arguments(self, parser):
        parser.add_argument("--reset", action="store_true", help="Delete events and registrations first.")

    def handle(self, *args, **options):
        if options["reset"]:
            Registration.objects.all().delete()
            Event.objects.all().delete()
            self.stdout.write("Existing events and registrations deleted.")

        organiser, created = User.objects.get_or_create(
            username="organiser",
            defaults={"email": "organiser@example.com", "first_name": "Olivia", "last_name": "Organiser", "is_staff": True},
        )
        if created:
            organiser.set_password("Organiser@123")
            organiser.save()

        attendees = []
        for name, first in (("sara", "Sara"), ("ahmed", "Ahmed"), ("fatima", "Fatima")):
            user, made = User.objects.get_or_create(
                username=name, defaults={"email": f"{name}@example.com", "first_name": first}
            )
            if made:
                user.set_password("Attendee@123")
                user.save()
            attendees.append(user)

        now = timezone.now()
        new_events = []
        for title, cat, venue, city, days, hours, cap, price, tags, approval in EVENTS:
            if Event.objects.filter(title=title).exists():
                continue
            start = (now + timedelta(days=days)).replace(minute=0, second=0, microsecond=0)
            new_events.append(
                Event.objects.create(
                    title=title,
                    description=(
                        f"Join us for {title}. Meet like-minded people, learn something new "
                        "and make the most of the day. Registration is required because seats are limited."
                    ),
                    category=cat, venue=venue, city=city,
                    start_datetime=start, end_datetime=start + timedelta(hours=hours),
                    capacity=cap, price=Decimal(price), tags=tags,
                    requires_approval=approval, status=Event.Status.PUBLISHED,
                    organiser=organiser,
                )
            )

        # A few sample registrations on the first events.
        for event in new_events[:6]:
            for i, user in enumerate(attendees):
                status = (
                    Registration.Status.PENDING
                    if event.requires_approval
                    else Registration.Status.CONFIRMED
                )
                Registration.objects.create(
                    event=event, user=user,
                    attendee=Attendee(full_name=user.first_name, email=user.email, phone=f"+9733{i}00{i}1234"),
                    tickets=i + 1, status=status,
                )

        self.stdout.write(self.style.SUCCESS(
            f"Seeded {len(new_events)} events. Organiser login: organiser / Organiser@123; "
            "attendees: sara, ahmed, fatima / Attendee@123"
        ))
