from django.contrib import admin
from .models import Project, ProjectMember, Task, TaskSubmission

admin.site.register(Project)
admin.site.register(ProjectMember)
admin.site.register(Task)
admin.site.register(TaskSubmission)
# Register your models here.
