from django.contrib import admin

from .models import Event, Registration


@admin.register(Event)
class EventAdmin(admin.ModelAdmin):
    list_display = ("title", "category", "city", "start_datetime", "capacity", "status", "organiser")
    list_filter = ("status", "category", "city")
    search_fields = ("title", "venue", "city")
    ordering = ("start_datetime",)


@admin.register(Registration)
class RegistrationAdmin(admin.ModelAdmin):
    list_display = ("attendee_name", "event", "tickets", "status", "created_at")
    list_filter = ("status",)
    # The embedded Attendee document is written by the public registration
    # form, so it is hidden from the admin edit form.
    exclude = ("attendee",)
    actions = ["approve_selected", "cancel_selected"]

    @admin.display(description="Attendee")
    def attendee_name(self, obj):
        return obj.attendee.full_name if obj.attendee else "-"

    @admin.action(description="Approve selected registrations")
    def approve_selected(self, request, queryset):
        updated = queryset.update(status=Registration.Status.CONFIRMED)
        self.message_user(request, f"{updated} registration(s) approved.")

    @admin.action(description="Cancel selected registrations")
    def cancel_selected(self, request, queryset):
        updated = queryset.update(status=Registration.Status.CANCELLED)
        self.message_user(request, f"{updated} registration(s) cancelled.")
