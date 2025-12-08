from django.conf import settings
from django.db import models
from courses.models import Course, Section


class StudyGroup(models.Model):
    MODALITY_CHOICES = [
        ("in_person", "In Person"),
        ("online", "Online"),
        ("hybrid", "Hybrid"),
    ]

    host = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="hosted_groups",
    )
    course = models.ForeignKey(
        Course, on_delete=models.CASCADE, related_name="study_groups"
    )
    section = models.ForeignKey(
        Section,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="study_groups",
    )
    title = models.CharField(max_length=120)
    description = models.TextField(blank=True)
    modality = models.CharField(
        max_length=10, choices=MODALITY_CHOICES, default="in_person"
    )
    location = models.CharField(max_length=200, blank=True)
    starts_at = models.DateTimeField()
    ends_at = models.DateTimeField()
    capacity = models.PositiveIntegerField(default=8)
    is_public = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-starts_at"]

    def __str__(self):
        return f"{self.title} ({self.course.code})"

    @property
    def seats_remaining(self):
        going = self.rsvps.filter(status="going").count()
        return max(self.capacity - going, 0)


class RSVP(models.Model):
    STATUS_CHOICES = [
        ("going", "Going"),
        ("waitlist", "Waitlist"),
        ("declined", "Declined"),
    ]
    group = models.ForeignKey(
        StudyGroup, on_delete=models.CASCADE, related_name="rsvps"
    )
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="rsvps",
    )
    status = models.CharField(max_length=8, choices=STATUS_CHOICES, default="going")
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        unique_together = ("group", "user")

    def __str__(self):
        return f"{self.user} -> {self.group} ({self.status})"


class Comment(models.Model):
    group = models.ForeignKey(
        StudyGroup, on_delete=models.CASCADE, related_name="comments"
    )
    author = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE)
    body = models.TextField()
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ("-created_at",)

    def __str__(self):
        return f"Comment by {self.author} on {self.group}"
