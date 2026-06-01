from django.urls import path
from . import views

app_name = 'resource'

urlpatterns = [
    path('upload/', views.resource_upload, name='resource_upload'),
    path('list/', views.resource_list, name='resource_list'),
    path('detail/<int:resource_id>/', views.resource_detail, name='resource_detail'),
    path('download/<int:resource_id>/', views.resource_download, name='resource_download'),
    path('approval/', views.resource_approval, name='resource_approval'),
    path('approve/<int:resource_id>/', views.resource_approve, name='resource_approve'),
    path('reject/<int:resource_id>/', views.resource_reject, name='resource_reject'),
    path('tag/create/', views.tag_create, name='tag_create'),
]
