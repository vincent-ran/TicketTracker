from django.db import models
from django.contrib.auth.models import User

class TrackedEvent(models.Model):
    user = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
    )

    created_at = models.DateTimeField(auto_now_add=True)

    event_id = models.CharField(max_length=200)

    name = models.CharField(max_length=200)

    venue = models.CharField(max_length=200)

    city = models.CharField(max_length=100)

    state = models.CharField(max_length=50)

    address = models.CharField(max_length=200)

    date = models.DateField()

    time = models.TimeField(
        null=True,
        blank=True
    )

    image_url = models.URLField()

    ticket_url = models.URLField()

    notes = models.TextField(
        blank=True,
        default=""
    )

    def __str__(self):
        return self.name