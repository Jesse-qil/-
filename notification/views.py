from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.db.models import Q
from .models import Notification


@login_required
def notification_list(request):
    """
    通知列表（消息中心）
    """
    # 获取所有未读通知
    unread_notifications = Notification.objects.filter(user=request.user, is_read=False).order_by('-created_at')
    # 获取所有已读通知
    read_notifications = Notification.objects.filter(user=request.user, is_read=True).order_by('-created_at')
    
    return render(request, 'notification/notification_list.html', {
        'unread_notifications': unread_notifications,
        'read_notifications': read_notifications
    })


@login_required
def notification_mark_read(request, notification_id):
    """
    标记单个通知为已读
    """
    notification = get_object_or_404(Notification, id=notification_id, user=request.user)
    notification.is_read = True
    notification.save()
    
    # 返回原页面
    return redirect(request.META.get('HTTP_REFERER', 'notification:notification_list'))


@login_required
def notification_mark_all_read(request):
    """
    标记所有通知为已读
    """
    Notification.objects.filter(user=request.user, is_read=False).update(is_read=True)
    
    return redirect('notification:notification_list')


@login_required
def notification_delete(request, notification_id):
    """
    删除单个通知
    """
    notification = get_object_or_404(Notification, id=notification_id, user=request.user)
    notification.delete()
    
    return redirect(request.META.get('HTTP_REFERER', 'notification:notification_list'))


@login_required
def notification_delete_all(request):
    """
    删除所有通知
    """
    Notification.objects.filter(user=request.user).delete()
    
    return redirect('notification:notification_list')