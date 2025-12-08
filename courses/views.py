from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.shortcuts import get_object_or_404, redirect, render
from django.urls import reverse

from .models import Course, Section


def course_list(request):
    courses = Course.objects.prefetch_related("sections").order_by("code")
    return render(request, "courses/course_list.html", {"courses": courses})


def course_detail(request, pk):
    course = get_object_or_404(Course, pk=pk)
    sections = course.sections.all()
    return render(
        request,
        "courses/course_detail.html",
        {"course": course, "sections": sections},
    )


@login_required
def course_create(request):
    if request.method == "POST":
        code = request.POST.get("code", "").strip()
        title = request.POST.get("title", "").strip()
        department = request.POST.get("department", "").strip()
        if code and title:
            course = Course.objects.create(
                code=code, title=title, department=department
            )
            messages.success(request, "Course created.")
            return redirect("course_detail", pk=course.pk)
        messages.error(request, "Code and title are required.")
    return render(request, "courses/course_form.html")


@login_required
def course_update(request, pk):
    course = get_object_or_404(Course, pk=pk)
    if request.method == "POST":
        course.code = request.POST.get("code", course.code).strip()
        course.title = request.POST.get("title", course.title).strip()
        course.department = request.POST.get("department", course.department).strip()
        if course.code and course.title:
            course.save()
            messages.success(request, "Course updated.")
            return redirect("course_detail", pk=course.pk)
        messages.error(request, "Code and title are required.")
    return render(request, "courses/course_form.html", {"course": course})


@login_required
def course_delete(request, pk):
    course = get_object_or_404(Course, pk=pk)
    if request.method == "POST":
        course.delete()
        messages.success(request, "Course deleted.")
        return redirect("course_list")
    return render(request, "courses/course_confirm_delete.html", {"course": course})


@login_required
def section_create(request, course_id):
    course = get_object_or_404(Course, pk=course_id)
    if request.method == "POST":
        term = request.POST.get("term", "").strip()
        section_number = request.POST.get("section_number", "").strip()
        instructor = request.POST.get("instructor", "").strip()
        if term and section_number:
            Section.objects.create(
                course=course,
                term=term,
                section_number=section_number,
                instructor=instructor,
            )
            messages.success(request, "Section added.")
            return redirect("course_detail", pk=course.pk)
        messages.error(request, "Term and section code are required.")
    return render(request, "courses/section_form.html", {"course": course})
