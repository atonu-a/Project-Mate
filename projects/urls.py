from django.contrib import admin
from django.urls import path
from projects import views

urlpatterns = [
    path('create/', views.create_project, name="create"),
    path('my-projects/', views.my_projects, name="my_projects"),
    path('<str:slug>/edit', views.edit_project, name="edit_project"),
    path("<str:slug>/delete", views.delete_project, name="delete_project"),
    path('task-management/', views.task_view, name="task_view"),
    path('task-management/create/', views.task_assign, name="task_assign"),
    path('task-management/<int:task_id>/submit/', views.task_submit, name="task_submit"),
    path('task-management/<int:submission_id>/feedback/', views.create_feedback, name="feedback"),
    path('create-task/', views.task_assign, name="create_task"),
    path('<str:slug>/', views.project_detail, name='project_detail'),   
]
