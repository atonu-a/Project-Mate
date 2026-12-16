from django.contrib import admin
from django.urls import path
from home import views

urlpatterns = [
    path('', views.home, name="home"),
    path('feed/', views.discover, name="discover"),
    path('get-started/', views.landing_page, name="overview"),
    path('search/', views.search_results, name="search_results"),
    path('about/', views.about, name="about"),
    path('messages/', views.chats_view, name="messages"),
    path('settings/', views.settings, name="settings")
    
    
    
]
