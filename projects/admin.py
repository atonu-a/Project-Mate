from django.contrib import admin
from .models import Project, ProjectMember, Task, TaskSubmission, TaskFeedBack

admin.site.register(Project)
admin.site.register(ProjectMember)
admin.site.register(Task)
admin.site.register(TaskSubmission)
admin.site.register(TaskFeedBack)
# Register your models here.
