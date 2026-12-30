from django.urls import path
from . import views

urlpatterns = [
    path('home/', views.chat_view, name="chats"),

]
