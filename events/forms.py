from django import forms
from django.contrib.auth import get_user_model
from django.contrib.auth.forms import UserCreationForm
from django.utils import timezone

from .models import Event

User = get_user_model()

DATETIME_LOCAL = "%Y-%m-%dT%H:%M"


class BootstrapFormMixin:
    """Adds Bootstrap 5 classes to every widget in the form."""

    def _apply_bootstrap(self):
        for field in self.fields.values():
            widget = field.widget
            if isinstance(widget, forms.CheckboxInput):
                css = "form-check-input"
            elif isinstance(widget, forms.Select):
                css = "form-select"
            else:
                css = "form-control"
            widget.attrs["class"] = f"{widget.attrs.get('class', '')} {css}".strip()


class SignUpForm(BootstrapFormMixin, UserCreationForm):
    email = forms.EmailField(required=True)

    class Meta(UserCreationForm.Meta):
        model = User
        fields = ("username", "email", "first_name", "last_name")

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self._apply_bootstrap()

    def clean_email(self):
        email = self.cleaned_data["email"].lower()
        if User.objects.filter(email__iexact=email).exists():
            raise forms.ValidationError("An account with this email already exists.")
        return email


class EventForm(BootstrapFormMixin, forms.ModelForm):
    start_datetime = forms.DateTimeField(
        widget=forms.DateTimeInput(attrs={"type": "datetime-local"}, format=DATETIME_LOCAL),
        input_formats=[DATETIME_LOCAL],
    )
    end_datetime = forms.DateTimeField(
        widget=forms.DateTimeInput(attrs={"type": "datetime-local"}, format=DATETIME_LOCAL),
        input_formats=[DATETIME_LOCAL],
    )

    class Meta:
        model = Event
        fields = [
            "title", "description", "category", "venue", "city",
            "start_datetime", "end_datetime", "capacity", "price",
            "tags", "requires_approval", "status",
        ]
        widgets = {"description": forms.Textarea(attrs={"rows": 5})}

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self._apply_bootstrap()

    def clean(self):
        cleaned = super().clean()
        start, end = cleaned.get("start_datetime"), cleaned.get("end_datetime")
        if start and end and end <= start:
            self.add_error("end_datetime", "The end time must be after the start time.")
        if start and not self.instance.pk and start < timezone.now():
            self.add_error("start_datetime", "A new event must start in the future.")
        return cleaned

    def clean_capacity(self):
        capacity = self.cleaned_data["capacity"]
        # Never allow shrinking an event below the seats already booked.
        if self.instance.pk and capacity < self.instance.seats_taken:
            raise forms.ValidationError(
                f"{self.instance.seats_taken} seats are already booked; "
                "capacity cannot be lower than that."
            )
        return capacity


class RegistrationForm(BootstrapFormMixin, forms.Form):
    """Collects attendee details; saved as an embedded document."""

    full_name = forms.CharField(max_length=120)
    email = forms.EmailField()
    phone = forms.CharField(max_length=30, required=False)
    tickets = forms.IntegerField(min_value=1, max_value=10, initial=1)

    def __init__(self, *args, event=None, **kwargs):
        self.event = event
        super().__init__(*args, **kwargs)
        self._apply_bootstrap()

    def clean_tickets(self):
        tickets = self.cleaned_data["tickets"]
        if self.event is not None and tickets > self.event.seats_left:
            raise forms.ValidationError(
                f"Only {self.event.seats_left} seat(s) left for this event."
            )
        return tickets
