from django.urls import path
from . import views

urlpatterns = [
    path("me/", views.profile_detail, name="profile_detail"),
    path("edit/", views.profile_update, name="profile_update"),
    path("signup/", views.signup, name="signup"),
]
