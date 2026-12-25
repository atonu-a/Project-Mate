from django.contrib import admin
from django.urls import path
from accounts import views
from accounts.forms import PasswordResetForm
from django.contrib.auth import views as auth_views

urlpatterns = [
    path('profile/<str:username>/reviews/', views.profile, {'show_reviews': True}, name="profile_reviews"),
    path('profile/<str:username>/create-review/', views.profile_review, name="rate"),
    path('profile/<str:username>/', views.profile, name="profile"),
    path('profile/<str:username>/', views.profile, name="public_profile"),
    path('signin/', views.signin, name="signin"),
    path("signout/", views.signout, name="signout"),
    path('signup/', views.signup, name="signup"),
    path('google-signup/', views.google_signup, name="google_signup"),
    path('edit-profile/', views.edit_profile, name="edit_profile"),
    path('complete-profile/', views.complete_profile, name="complete_profile"),
    path('change-privacy/', views.change_privacy, name="change_privacy"),
    path('dashboard/', views.dashboard, name="dashboard"),
    path('reset-password/', auth_views.PasswordResetView.as_view(
        template_name='password_reset_form.html',
        email_template_name='password_reset_email.txt',
        html_email_template_name='password_reset_email.html',
        subject_template_name='password_reset_subject.txt',
        form_class=PasswordResetForm,
    ), name='password_reset'),
    path('password-reset-done/', auth_views.PasswordResetDoneView.as_view(template_name='password_reset_done.html'), name='password_reset_done'),
    path('password-reset-confirm/<uidb64>/<token>/', auth_views.PasswordResetConfirmView.as_view(
        template_name='password_reset_confirm.html',
        success_url='/signin/',
    ), name='password_reset_confirm'),
    path('password-reset-complete/', auth_views.PasswordResetCompleteView.as_view(template_name='password_reset_complete.html',), name="password_reset_complete")
    
]
