from django.urls import path
from . import views

urlpatterns = [
    path("", views.group_list, name="group_list"),
    path("new/", views.group_create, name="group_create"),
    path("<int:pk>/", views.group_detail, name="group_detail"),
    path("<int:pk>/edit/", views.group_update, name="group_update"),
    path("<int:pk>/delete/", views.group_delete, name="group_delete"),
    path("<int:pk>/rsvp/", views.rsvp_update, name="rsvp_update"),
    path("<int:pk>/comment/", views.comment_create, name="comment_create"),
]
