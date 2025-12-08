from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.contrib.auth.mixins import LoginRequiredMixin, UserPassesTestMixin
from django.shortcuts import get_object_or_404, redirect, render
from django.urls import reverse
from django.utils import timezone
from django.utils.dateparse import parse_datetime
from django.views.generic import DeleteView, DetailView, ListView, UpdateView

from courses.models import Course, Section
from profiles.models import Profile
from .models import Comment, RSVP, StudyGroup


class StudyGroupListView(ListView):
    model = StudyGroup
    template_name = "meetups/group_list.html"
    context_object_name = "groups"

    def get_queryset(self):
        qs = (
            StudyGroup.objects.select_related("course", "section", "host")
            .prefetch_related("rsvps")
            .order_by("starts_at")
        )
        if not self.request.user.is_authenticated:
            qs = qs.filter(is_public=True)
        return qs


class StudyGroupDetailView(DetailView):
    model = StudyGroup
    template_name = "meetups/group_detail.html"
    context_object_name = "group"

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        group = self.object
        context["rsvps"] = group.rsvps.select_related("user", "user__profile")
        context["comments"] = group.comments.select_related("author").order_by(
            "-created_at"
        )
        if self.request.user.is_authenticated:
            context["existing_rsvp"] = group.rsvps.filter(
                user=self.request.user
            ).first()
        return context


class HostRequiredMixin(UserPassesTestMixin):
    def test_func(self):
        return self.get_object().host == self.request.user

    def handle_no_permission(self):
        messages.error(self.request, "Only the host can update this study group.")
        return redirect("group_detail", pk=self.get_object().pk)


class StudyGroupUpdateView(HostRequiredMixin, LoginRequiredMixin, UpdateView):
    model = StudyGroup
    fields = [
        "title",
        "description",
        "course",
        "section",
        "modality",
        "location",
        "starts_at",
        "ends_at",
        "capacity",
        "is_public",
    ]
    template_name = "meetups/group_form.html"

    def get_success_url(self):
        messages.success(self.request, "Study group updated.")
        return reverse("group_detail", kwargs={"pk": self.object.pk})

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["courses"] = Course.objects.all().order_by("code")
        context["sections"] = Section.objects.select_related("course").order_by(
            "course__code"
        )
        return context


class StudyGroupDeleteView(HostRequiredMixin, LoginRequiredMixin, DeleteView):
    model = StudyGroup
    template_name = "meetups/group_confirm_delete.html"

    def get_success_url(self):
        messages.success(self.request, "Study group deleted.")
        return reverse("group_list")


def group_list(request):
    return StudyGroupListView.as_view()(request)


def group_detail(request, pk):
    return StudyGroupDetailView.as_view()(request, pk=pk)


@login_required
def group_create(request):
    courses = Course.objects.all().order_by("code")
    sections = Section.objects.select_related("course").order_by("course__code")
    blank_group = StudyGroup(modality="in_person", is_public=True, capacity=8)
    if request.method == "POST":
        data = request.POST
        course_id = data.get("course")
        course = Course.objects.filter(pk=course_id).first()
        if not course:
            messages.error(request, "Please pick a valid course before creating a group.")
            form_group = StudyGroup(
                title=data.get("title", "").strip(),
                description=data.get("description", "").strip(),
                modality=data.get("modality", "in_person"),
                location=data.get("location", "").strip(),
                capacity=int(data.get("capacity") or 8),
                is_public=bool(data.get("is_public")),
            )
            return render(
                request,
                "meetups/group_form.html",
                {"courses": courses, "sections": sections, "object": form_group},
            )
        section_id = data.get("section") or None
        section = (
            get_object_or_404(Section, pk=section_id) if section_id else None
        )
        starts_at = parse_datetime(data.get("starts_at"))
        ends_at = parse_datetime(data.get("ends_at"))
        if starts_at and timezone.is_naive(starts_at):
            starts_at = timezone.make_aware(starts_at)
        if ends_at and timezone.is_naive(ends_at):
            ends_at = timezone.make_aware(ends_at)
        group = StudyGroup.objects.create(
            host=request.user,
            course=course,
            section=section,
            title=data.get("title", "").strip(),
            description=data.get("description", "").strip(),
            modality=data.get("modality", "in_person"),
            location=data.get("location", "").strip(),
            starts_at=starts_at,
            ends_at=ends_at,
            capacity=int(data.get("capacity") or 8),
            is_public=bool(data.get("is_public")),
        )
        messages.success(request, "Study group created.")
        return redirect("group_detail", pk=group.pk)
    return render(
        request,
        "meetups/group_form.html",
        {"courses": courses, "sections": sections, "object": blank_group},
    )


@login_required
def group_update(request, pk):
    return StudyGroupUpdateView.as_view()(request, pk=pk)


@login_required
def group_delete(request, pk):
    return StudyGroupDeleteView.as_view()(request, pk=pk)


@login_required
def rsvp_update(request, pk):
    group = get_object_or_404(StudyGroup, pk=pk)
    status = request.POST.get("status", "going")
    if status == "going" and group.seats_remaining <= 0:
        status = "waitlist"
        messages.warning(request, "Group is full; you were added to the waitlist.")
    rsvp, _ = RSVP.objects.update_or_create(
        group=group,
        user=request.user,
        defaults={"status": status},
    )
    messages.success(request, f"RSVP updated to {rsvp.get_status_display()}.")
    return redirect("group_detail", pk=pk)


@login_required
def comment_create(request, pk):
    group = get_object_or_404(StudyGroup, pk=pk)
    body = request.POST.get("body", "").strip()
    if not body:
        messages.error(request, "Comment cannot be empty.")
        return redirect("group_detail", pk=pk)
    Comment.objects.create(group=group, author=request.user, body=body)
    messages.success(request, "Comment posted.")
    return redirect("group_detail", pk=pk)
