from django.contrib import messages
from django.contrib.auth import login
from django.contrib.auth.decorators import login_required
from django.contrib.auth.forms import UserCreationForm
from django.shortcuts import get_object_or_404, redirect, render
from django.urls import reverse

from .models import Profile


def signup(request):
    if request.method == "POST":
        form = UserCreationForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)
            messages.success(request, "Welcome to StudyBuddy!")
            return redirect("group_list")
    else:
        form = UserCreationForm()
    return render(request, "registration/signup.html", {"form": form})


@login_required
def profile_detail(request):
    profile = get_object_or_404(Profile, user=request.user)
    return render(request, "profiles/profile_detail.html", {"profile": profile})


@login_required
def profile_update(request):
    profile = get_object_or_404(Profile, user=request.user)
    if request.method == "POST":
        profile.display_name = request.POST.get("display_name", profile.display_name)
        profile.major = request.POST.get("major", profile.major)
        profile.bio = request.POST.get("bio", profile.bio)
        grad_year = request.POST.get("grad_year") or None
        profile.grad_year = int(grad_year) if grad_year else None
        profile.save()
        messages.success(request, "Profile updated.")
        return redirect("profile_detail")
    return render(request, "profiles/profile_form.html", {"profile": profile})
