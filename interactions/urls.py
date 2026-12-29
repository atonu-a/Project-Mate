from django.contrib import admin
from django.urls import path
from . import views


urlpatterns = [   
    path("project/<str:slug>/send-join-request/", views.send_request, name="send_request"),
    path("project/<str:slug>/<int:id>/cancel-join-request/", views.cancel_request, name="cancel_request"),
    path("<int:request_id>/accept/", views.accept_request, name = "accept_request"),
    path("<int:request_id>/reject/", views.reject_request, name = "reject_request"),
    path('requests/', views.join_requests, name="requests"),
    path("<str:slug>/leave/", views.leave_project, name="leave"),
    path("<str:slug>/remove/<str:username>/", views.remove_member, name="remove"),
    path("<str:slug>/save/", views.save_project, name="save_project"),
    path("<str:username>/profile/saved-projects/", views.saved_page, name="saved"),
    path("profile/<str:username>/follow/", views.toggle_follow, name="follow"),
    path("project/<str:slug>/comment/", views.create_comment, name="comment"),
    path("project/<str:slug>/comment/<int:id>/delete", views.delete_comment, name="delete_comment"),
    path("project/<str:slug>/comment/<int:id>/edit", views.edit_comment, name="edit_comment"),
    path("comment/<int:comment_id>/like", views.like_comment, name="like_comment"),
    path("project/<str:slug>/comment/<int:id>/reply", views.create_reply, name="reply"),
    path("project/<str:slug>/like", views.like_project, name="like_project"),
    path("profile/<str:username>/connections/", views.connections, name="connections"),
    
]
