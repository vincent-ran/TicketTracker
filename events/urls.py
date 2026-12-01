from django.urls import path
from . import views

urlpatterns = [
    path('', views.home, name='home'),
    path("track-event/", views.track_event, name="track_event"),
    path("tracked_events/",views.tracked_events, name="tracked_events"),
    path("edit-event/<int:event_id>/",views.edit_event,name="edit_event"),
    path("delete-event/<int:event_id>/", views.delete_event, name="delete_event"),
    path("untrack-event/<str:event_id>/",views.untrack_event, name="untrack_event"),
]