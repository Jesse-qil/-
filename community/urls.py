from django.urls import path
from . import views

app_name = 'community'

urlpatterns = [
    path('content/list/', views.ContentListView.as_view(), name='content_list'),
    path('content/create/', views.ContentCreateView.as_view(), name='content_create'),
    path('content/edit/<int:pk>/', views.ContentEditView.as_view(), name='content_edit'),
    path('content/<int:pk>/', views.ContentDetailView.as_view(), name='content_detail'),
    path('content/delete/<int:pk>/', views.content_delete, name='content_delete'),
    path('content/publish/<int:pk>/', views.content_publish, name='content_publish'),
    path('content/like/<int:pk>/', views.content_like, name='content_like'),
    path('content/collect/<int:pk>/', views.content_collect, name='content_collect'),
    path('content/comment/<int:pk>/', views.content_comment, name='content_comment'),
    path('content/comment/delete/<int:pk>/', views.content_comment_delete, name='content_comment_delete'),
    path('drafts/', views.draft_list, name='draft_list'),
    path('follow/<int:user_id>/', views.follow_user, name='follow_user'),
    path('user/<str:username>/content/', views.UserContentListView.as_view(), name='user_content_list'),
]
