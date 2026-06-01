from django.db import models
from django.contrib.auth import get_user_model
from django.contrib.contenttypes.models import ContentType
from django.contrib.contenttypes.fields import GenericForeignKey

User = get_user_model()

class Notification(models.Model):
    """通知模型"""
    
    # 通知类型
    TYPE_CHOICES = (
        # 互动通知
        ('like', '点赞'),
        ('comment', '评论'),
        ('reply', '回复'),
        ('follow', '关注'),
        # 系统与运营通知
        ('system', '系统通知'),
        ('activity', '活动公告'),
        ('audit', '审核结果'),
    )
    
    # 接收通知的用户
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='notifications', verbose_name='接收用户')
    
    # 通知类型
    type = models.CharField(max_length=20, choices=TYPE_CHOICES, verbose_name='通知类型')
    
    # 关联内容（通用外键）
    content_type = models.ForeignKey(ContentType, on_delete=models.CASCADE)
    object_id = models.PositiveIntegerField()
    content_object = GenericForeignKey('content_type', 'object_id')
    
    # 发送者（可选，如关注、点赞等操作的发起者）
    sender = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True, related_name='sent_notifications', verbose_name='发送者')
    
    # 通知内容
    message = models.TextField(verbose_name='通知内容')
    
    # 通知状态
    is_read = models.BooleanField(default=False, verbose_name='是否已读')
    
    # 额外数据
    extra_data = models.JSONField(null=True, blank=True, verbose_name='额外数据')
    
    # 时间信息
    created_at = models.DateTimeField(auto_now_add=True, verbose_name='创建时间')
    updated_at = models.DateTimeField(auto_now=True, verbose_name='更新时间')
    
    class Meta:
        verbose_name = '通知'
        verbose_name_plural = '通知'
        db_table = '用户通知'
        ordering = ['-created_at']
    
    def __str__(self):
        return f"{self.get_type_display()} - {self.user.username}"


class UserBehavior(models.Model):
    """用户行为记录模型"""
    
    # 行为类型
    BEHAVIOR_TYPE_CHOICES = (
        ('view', '浏览'),
        ('like', '点赞'),
        ('dislike', '踩'),
        ('comment', '评论'),
        ('share', '分享'),
        ('follow', '关注'),
        ('download', '下载'),
        ('upload', '上传'),
        ('search', '搜索'),
        ('click', '点击'),
    )
    
    # 用户
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='behaviors', verbose_name='用户')
    
    # 行为类型
    type = models.CharField(max_length=20, choices=BEHAVIOR_TYPE_CHOICES, verbose_name='行为类型')
    
    # 关联内容（通用外键）
    content_type = models.ForeignKey(ContentType, on_delete=models.CASCADE)
    object_id = models.PositiveIntegerField()
    content_object = GenericForeignKey('content_type', 'object_id')
    
    # 额外数据
    extra_data = models.JSONField(null=True, blank=True, verbose_name='额外数据')
    
    # 时间信息
    created_at = models.DateTimeField(auto_now_add=True, verbose_name='创建时间')
    
    class Meta:
        verbose_name = '用户行为记录'
        verbose_name_plural = '用户行为记录'
        db_table = '用户行为日志'
        ordering = ['-created_at']
    
    def __str__(self):
        return f"{self.user.username} - {self.get_type_display()} - {self.content_type.model}"
