from django.urls import path
from . import views

app_name = 'user'

urlpatterns = [
    path('login/', views.login_view, name='login'),
    path('admin/login/', views.admin_login_view, name='admin_login'),
    path('register/', views.register_view, name='register'),
    path('send-verification-code/', views.send_verification_code, name='send_verification_code'),
    path('logout/', views.logout_view, name='logout'),
    path('profile/', views.profile_view, name='profile'),
    path('profile/<str:username>/', views.profile_view, name='profile'),
    path('profile/<str:username>/follow/', views.follow_user, name='follow_user'),
    path('profile/<str:username>/following/', views.following_list_view, name='following_list'),
    path('profile/<str:username>/followers/', views.followers_list_view, name='followers_list'),
    path('profile/edit/', views.profile_edit_view, name='profile_edit'),
    path('password-reset/', views.password_reset_view, name='password_reset'),
    path('password-reset/confirm/<uidb64>/<token>/', views.password_reset_confirm_view, name='password_reset_confirm'),
    path('verify/', views.verify_view, name='verify'),
    path('social/login/<str:provider>/', views.social_login_view, name='social_login'),
    path('social/callback/<str:provider>/', views.social_callback_view, name='social_callback'),
]