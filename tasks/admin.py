from django.contrib import admin

from .models import Task


@admin.register(Task)
class TaskAdmin(admin.ModelAdmin):
    list_display = ("title", "owner", "status", "priority", "due_date", "updated_at")
    list_filter = ("status", "priority", "due_date")
    search_fields = ("title", "description", "owner__username", "owner__email")
    readonly_fields = ("created_at", "updated_at", "completed_at")
