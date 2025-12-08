from django.contrib import admin
from .models import StudyGroup, RSVP, Comment

class RSVPInline(admin.TabularInline):
    model = RSVP
    extra = 0
    autocomplete_fields = ("user",)

class CommentInline(admin.TabularInline):
    model = Comment
    extra = 0
    readonly_fields = ("created_at",)

@admin.register(StudyGroup)
class StudyGroupAdmin(admin.ModelAdmin):
    list_display = ("title", "course", "section", "host", "modality", "starts_at", "capacity", "is_public")
    list_filter = ("modality", "is_public", "course__department", "starts_at")
    search_fields = ("title", "course__code", "course__title", "host__username", "location")
    date_hierarchy = "starts_at"
    inlines = [RSVPInline, CommentInline]

@admin.register(RSVP)
class RSVPAdmin(admin.ModelAdmin):
    list_display = ("group", "user", "status", "created_at")
    list_filter = ("status", "created_at")
    search_fields = ("group__title", "group__course__code", "user__username")

@admin.register(Comment)
class CommentAdmin(admin.ModelAdmin):
    list_display = ("group", "author", "created_at")
    list_filter = ("created_at",)
    search_fields = ("group__title", "author__username", "body")
    date_hierarchy = "created_at"
