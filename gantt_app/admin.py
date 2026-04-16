from django.contrib import admin
from .models import Project, Task, Sprint

@admin.register(Project)
class ProjectAdmin(admin.ModelAdmin):
    list_display = ('name', 'product_owner', 'scrum_master', 'created_at')
    search_fields = ('name',)

@admin.register(Sprint)
class SprintAdmin(admin.ModelAdmin):
    list_display = ('name', 'project', 'start_date', 'end_date')

@admin.register(Task)
class TaskAdmin(admin.ModelAdmin):
    list_display = ('name', 'project', 'assigned_to', 'status', 'duration_estimation', 'progress', 'start_date', 'end_date')
    list_filter = ('project', 'status', 'sprint', 'assigned_to')
    search_fields = ('name', 'project__name')
