"""
Views for EventHub (the "V" in Model-View-Template).

Three business functionalities (Task 1):
  1. Manage events          - organisers create / edit / publish / delete events
  2. Register for events    - attendees search events and book seats
  3. Manage registrations   - organisers approve / cancel, attendees cancel their own
"""
from django.contrib import messages
from django.contrib.auth import login
from django.contrib.auth.decorators import login_required, user_passes_test
from django.core.exceptions import ValidationError
from django.core.paginator import Paginator
from django.db.models import Q
from django.http import Http404
from django.shortcuts import redirect, render
from django.utils import timezone
from django.views.decorators.http import require_POST

from .forms import EventForm, RegistrationForm, SignUpForm
from .models import Attendee, Event, Registration


# ---------------------------------------------------------------- helpers ---
def get_or_404(model, pk):
    """Fetch by ObjectId string; malformed ids become a 404 instead of a 500."""
    try:
        return model.objects.get(pk=pk)
    except (ValidationError, ValueError, TypeError, model.DoesNotExist):
        raise Http404(f"{model.__name__} not found")


def is_organiser(user):
    return user.is_authenticated and (user.is_staff or user.is_superuser)


organiser_required = user_passes_test(is_organiser, login_url="login")


def can_manage(user, event):
    return user.is_superuser or event.organiser_id == user.pk


# ------------------------------------------------------------------- auth ---
def signup(request):
    if request.user.is_authenticated:
        return redirect("home")
    form = SignUpForm(request.POST or None)
    if request.method == "POST" and form.is_valid():
        user = form.save()
        login(request, user)
        messages.success(request, f"Welcome to EventHub, {user.first_name or user.username}!")
        return redirect("home")
    return render(request, "registration/signup.html", {"form": form})


# ------------------------------------------------- browse (public) events ---
def home(request):
    events = Event.objects.filter(
        status=Event.Status.PUBLISHED, start_datetime__gte=timezone.now()
    ).order_by("start_datetime")

    q = request.GET.get("q", "").strip()
    category = request.GET.get("category", "").strip()
    if q:
        events = events.filter(
            Q(title__icontains=q) | Q(city__icontains=q) | Q(venue__icontains=q)
        )
    if category in Event.Category.values:
        events = events.filter(category=category)

    page = Paginator(events, 6).get_page(request.GET.get("page"))
    return render(
        request,
        "events/event_list.html",
        {
            "page": page,
            "q": q,
            "category": category,
            "categories": Event.Category.choices,
        },
    )


def event_detail(request, pk):
    event = get_or_404(Event, pk)
    if event.status == Event.Status.DRAFT and not (
        request.user.is_authenticated and can_manage(request.user, event)
    ):
        raise Http404("Event not found")

    my_registration = None
    if request.user.is_authenticated:
        my_registration = Registration.objects.filter(
            event=event,
            user=request.user,
            status__in=[Registration.Status.PENDING, Registration.Status.CONFIRMED],
        ).first()
    return render(
        request,
        "events/event_detail.html",
        {
            "event": event,
            "my_registration": my_registration,
            "can_manage": request.user.is_authenticated and can_manage(request.user, event),
        },
    )


# ------------------------------------- functionality 1: manage events -------
@organiser_required
def dashboard(request):
    events = Event.objects.filter(organiser=request.user).order_by("start_datetime")
    rows = []
    totals = {"events": 0, "booked": 0, "pending": 0}
    for event in events:
        pending = event.registrations.filter(status=Registration.Status.PENDING).count()
        rows.append({"event": event, "pending": pending})
        totals["events"] += 1
        totals["booked"] += event.seats_taken
        totals["pending"] += pending
    return render(request, "events/dashboard.html", {"rows": rows, "totals": totals})


@organiser_required
def event_create(request):
    form = EventForm(request.POST or None)
    if request.method == "POST" and form.is_valid():
        event = form.save(commit=False)
        event.organiser = request.user
        event.save()
        messages.success(request, f"Event “{event.title}” was created.")
        return redirect("event_detail", pk=str(event.pk))
    return render(request, "events/event_form.html", {"form": form, "mode": "Create"})


@organiser_required
def event_update(request, pk):
    event = get_or_404(Event, pk)
    if not can_manage(request.user, event):
        messages.error(request, "You can only edit your own events.")
        return redirect("dashboard")
    form = EventForm(request.POST or None, instance=event)
    if request.method == "POST" and form.is_valid():
        form.save()
        messages.success(request, "Event updated.")
        return redirect("event_detail", pk=str(event.pk))
    return render(
        request, "events/event_form.html", {"form": form, "mode": "Edit", "event": event}
    )


@organiser_required
@require_POST
def event_delete(request, pk):
    event = get_or_404(Event, pk)
    if not can_manage(request.user, event):
        messages.error(request, "You can only delete your own events.")
        return redirect("dashboard")
    title = event.title
    event.delete()  # registrations are removed too (on_delete=CASCADE)
    messages.success(request, f"Event “{title}” and its registrations were deleted.")
    return redirect("dashboard")


# ----------------------------- functionality 2: register for an event -------
@login_required
def register_for_event(request, pk):
    event = get_or_404(Event, pk)

    if not event.is_open_for_registration:
        messages.error(request, "Registration is closed for this event.")
        return redirect("event_detail", pk=str(event.pk))

    already = Registration.objects.filter(
        event=event,
        user=request.user,
        status__in=[Registration.Status.PENDING, Registration.Status.CONFIRMED],
    ).exists()
    if already:
        messages.info(request, "You are already registered for this event.")
        return redirect("my_registrations")

    initial = {
        "full_name": request.user.get_full_name() or request.user.username,
        "email": request.user.email,
    }
    form = RegistrationForm(request.POST or None, event=event, initial=initial)
    if request.method == "POST" and form.is_valid():
        data = form.cleaned_data
        status = (
            Registration.Status.PENDING
            if event.requires_approval
            else Registration.Status.CONFIRMED
        )
        Registration.objects.create(
            event=event,
            user=request.user,
            attendee=Attendee(
                full_name=data["full_name"], email=data["email"], phone=data["phone"]
            ),
            tickets=data["tickets"],
            status=status,
        )
        if status == Registration.Status.PENDING:
            messages.info(request, "Request sent. The organiser must approve your registration.")
        else:
            messages.success(request, "You are registered. See you there!")
        return redirect("my_registrations")
    return render(request, "events/register.html", {"form": form, "event": event})


@login_required
def my_registrations(request):
    regs = Registration.objects.filter(user=request.user).order_by("-created_at")
    # Look the events up once instead of once per row.
    events = {e.pk: e for e in Event.objects.filter(pk__in=[r.event_id for r in regs])}
    for reg in regs:
        reg.event_cached = events.get(reg.event_id)
    return render(request, "events/my_registrations.html", {"registrations": regs})


# ----------------------- functionality 3: manage registrations --------------
@organiser_required
def event_registrations(request, pk):
    event = get_or_404(Event, pk)
    if not can_manage(request.user, event):
        messages.error(request, "You can only manage registrations of your own events.")
        return redirect("dashboard")
    status = request.GET.get("status", "")
    regs = event.registrations.all()
    if status in Registration.Status.values:
        regs = regs.filter(status=status)
    return render(
        request,
        "events/event_registrations.html",
        {
            "event": event,
            "registrations": regs,
            "status": status,
            "statuses": Registration.Status.choices,
        },
    )


@organiser_required
@require_POST
def registration_set_status(request, pk, action):
    reg = get_or_404(Registration, pk)
    event = reg.event
    if not can_manage(request.user, event):
        messages.error(request, "You cannot manage this registration.")
        return redirect("dashboard")
    if action == "approve":
        reg.status = Registration.Status.CONFIRMED
        messages.success(request, "Registration approved.")
    elif action == "cancel":
        reg.status = Registration.Status.CANCELLED
        messages.success(request, "Registration cancelled; the seats were released.")
    else:
        raise Http404("Unknown action")
    reg.save(update_fields=["status", "updated_at"])
    return redirect("event_registrations", pk=str(event.pk))


@login_required
@require_POST
def cancel_my_registration(request, pk):
    reg = get_or_404(Registration, pk)
    if reg.user_id != request.user.pk:
        raise Http404("Registration not found")
    reg.status = Registration.Status.CANCELLED
    reg.save(update_fields=["status", "updated_at"])
    messages.success(request, "Your registration was cancelled.")
    return redirect("my_registrations")
