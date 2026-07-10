from django.contrib import admin
from .models import Task


@admin.register(Task)
class TaskAdmin(admin.ModelAdmin):
    list_display = ['task_summary', 'user', 'task_status', 'task_deadline', 'created_at']
    list_filter = ['task_status', 'user']
    search_fields = ['task_summary', 'task_detail']
    ordering = ['-created_at']
