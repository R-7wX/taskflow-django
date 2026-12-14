from django.contrib import admin

from .models import Task


@admin.register(Task)
class TaskAdmin(admin.ModelAdmin):
    list_display = ("title", "user", "priority", "is_completed", "due_date", "created_at")
    list_filter = ("is_completed", "priority", "created_at")
    search_fields = ("title", "description", "user__username")
    list_select_related = ("user",)
