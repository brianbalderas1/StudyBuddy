from django.contrib import admin
from .models import Course, Section

class SectionInline(admin.TabularInline):
    model = Section
    extra = 1

@admin.register(Course)
class CourseAdmin(admin.ModelAdmin):
    list_display = ("code", "title", "department")
    search_fields = ("code", "title", "department")
    inlines = [SectionInline]

@admin.register(Section)
class SectionAdmin(admin.ModelAdmin):
    list_display = ("course", "term", "section_number", "instructor")
    list_filter = ("term", "course__department")
    search_fields = ("course__code", "course__title", "instructor")
