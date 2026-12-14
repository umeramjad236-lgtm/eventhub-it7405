from django.urls import path

from . import views

urlpatterns = [
    path("", views.home, name="home"),
    path("signup/", views.signup, name="signup"),
    path("events/<str:pk>/", views.event_detail, name="event_detail"),
    path("events/<str:pk>/register/", views.register_for_event, name="register_for_event"),
    path("my-registrations/", views.my_registrations, name="my_registrations"),
    path("my-registrations/<str:pk>/cancel/", views.cancel_my_registration, name="cancel_my_registration"),
    # organiser area
    path("organiser/", views.dashboard, name="dashboard"),
    path("organiser/events/new/", views.event_create, name="event_create"),
    path("organiser/events/<str:pk>/edit/", views.event_update, name="event_update"),
    path("organiser/events/<str:pk>/delete/", views.event_delete, name="event_delete"),
    path("organiser/events/<str:pk>/registrations/", views.event_registrations, name="event_registrations"),
    path(
        "organiser/registrations/<str:pk>/<str:action>/",
        views.registration_set_status,
        name="registration_set_status",
    ),
]
