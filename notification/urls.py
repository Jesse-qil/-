from django.urls import path
from . import views

app_name = 'notification'

urlpatterns = [
    path('list/', views.notification_list, name='notification_list'),
    path('mark-read/<int:notification_id>/', views.notification_mark_read, name='notification_mark_read'),
    path('mark-all-read/', views.notification_mark_all_read, name='notification_mark_all_read'),
    path('delete/<int:notification_id>/', views.notification_delete, name='notification_delete'),
    path('delete-all/', views.notification_delete_all, name='notification_delete_all'),
]