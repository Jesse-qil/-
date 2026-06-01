from django.db import models
from django.db.models.signals import post_save, post_delete
from django.contrib.auth import get_user_model
from django.contrib.contenttypes.fields import GenericForeignKey, GenericRelation
from django.contrib.contenttypes.models import ContentType

User = get_user_model()

class Comment(models.Model):
    content = models.TextField(verbose_name='评论内容')
    author = models.ForeignKey(User, on_delete=models.CASCADE, related_name='comments', verbose_name='评论者')
    content_type = models.ForeignKey(ContentType, on_delete=models.CASCADE)
    object_id = models.PositiveIntegerField()
    content_object = GenericForeignKey('content_type', 'object_id')  # 支持对不同类型内容评论
    parent = models.ForeignKey('self', on_delete=models.CASCADE, null=True, blank=True, related_name='replies', verbose_name='父评论')
    created_at = models.DateTimeField(auto_now_add=True, verbose_name='创建时间')

    class Meta:
        verbose_name = '评论'
        verbose_name_plural = '评论管理'
        db_table = '内容评论'
        ordering = ['created_at']

    def __str__(self):
        return f"{self.author.username} 评论 {self.content_object}"

class Content(models.Model):
    CONTENT_TYPE_CHOICES = [
        ('blog', '博客'),
        ('post', '帖子'),
        ('question', '问答'),
    ]
    STATUS_CHOICES = [
        ('published', '已发布'),
        ('draft', '草稿'),
        ('deleted', '已删除'),
    ]
    category = models.CharField(max_length=20, choices=[('frontend', '前端'), ('backend', '后端'), ('ai', 'AI'), ('other', '其他')], default='other', verbose_name='分类')
    type = models.CharField(max_length=20, choices=CONTENT_TYPE_CHOICES, verbose_name='内容类型')
    title = models.CharField(max_length=255, verbose_name='标题')
    content = models.TextField(verbose_name='内容')
    author = models.ForeignKey(User, on_delete=models.CASCADE, related_name='contents', verbose_name='作者')
    tags = models.CharField(max_length=255, blank=True, verbose_name='标签')  # 以逗号分隔
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='draft', verbose_name='状态')
    views = models.IntegerField(default=0, verbose_name='浏览量')
    likes_count = models.IntegerField(default=0, verbose_name='点赞数')
    comments_count = models.IntegerField(default=0, verbose_name='评论数')
    created_at = models.DateTimeField(auto_now_add=True, verbose_name='创建时间')
    updated_at = models.DateTimeField(auto_now=True, verbose_name='更新时间')
    comments = GenericRelation(Comment)  # 为Content模型添加GenericRelation字段以支持评论计数

    class Meta:
        verbose_name = '内容'
        verbose_name_plural = '内容管理'
        db_table = '社区内容'
        ordering = ['-created_at']

    def __str__(self):
        return f"{self.type}: {self.title}"

    @property
    def like_count(self):
        return self.liked_by.count()  # 使用Like模型的related_name

    @property
    def comment_count(self):
        return self.comments.count()  # 使用Comment模型的related_name

    @property
    def collect_count(self):
        return self.collected_by.count()  # 使用Collection模型的related_name

class Follow(models.Model):
    follower = models.ForeignKey(User, on_delete=models.CASCADE, related_name='following', verbose_name='关注者')
    followed = models.ForeignKey(User, on_delete=models.CASCADE, related_name='followers', verbose_name='被关注者')
    created_at = models.DateTimeField(auto_now_add=True, verbose_name='关注时间')

    class Meta:
        verbose_name = '关注'
        verbose_name_plural = '关注管理'
        db_table = '用户关注'
        unique_together = ['follower', 'followed']  # 防止重复关注

    def __str__(self):
        return f"{self.follower.username} 关注 {self.followed.username}"

class Collection(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='collections', verbose_name='用户')
    content = models.ForeignKey(Content, on_delete=models.CASCADE, related_name='collected_by', verbose_name='内容')
    created_at = models.DateTimeField(auto_now_add=True, verbose_name='收藏时间')

    class Meta:
        verbose_name = '收藏'
        verbose_name_plural = '收藏管理'
        db_table = '内容收藏'
        unique_together = ['user', 'content']  # 防止重复收藏

    def __str__(self):
        return f"{self.user.username} 收藏 {self.content.title}"

class Like(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='likes', verbose_name='用户')
    content = models.ForeignKey(Content, on_delete=models.CASCADE, related_name='liked_by', verbose_name='内容')
    created_at = models.DateTimeField(auto_now_add=True, verbose_name='点赞时间')

    class Meta:
        verbose_name = '点赞'
        verbose_name_plural = '点赞管理'
        db_table = '内容点赞'
        unique_together = ['user', 'content']  # 防止重复点赞

    def __str__(self):
        return f"{self.user.username} 点赞 {self.content.title}"


# 为Comment模型添加信号处理
def update_content_comment_count(sender, instance, created, **kwargs):
    content = instance.content_object
    if content is not None:
        if created:
            content.comments_count += 1
        else:
            content.comments_count = content.comments.count()
        content.save()



def decrease_content_comment_count(sender, instance, **kwargs):
    content = instance.content_object
    if content is not None:
        content.comments_count -= 1
        content.save()



post_save.connect(update_content_comment_count, sender=Comment)
post_delete.connect(decrease_content_comment_count, sender=Comment)

class Message(models.Model):
    sender = models.ForeignKey(User, on_delete=models.CASCADE, related_name='sent_messages', verbose_name='发送者')
    receiver = models.ForeignKey(User, on_delete=models.CASCADE, related_name='received_messages', verbose_name='接收者')
    content = models.TextField(verbose_name='消息内容')
    is_read = models.BooleanField(default=False, verbose_name='是否已读')
    created_at = models.DateTimeField(auto_now_add=True, verbose_name='发送时间')

    class Meta:
        verbose_name = '私信'
        verbose_name_plural = '私信管理'
        db_table = '私信'
        ordering = ['-created_at']

    def __str__(self):
        return f"{self.sender.username} 发给 {self.receiver.username}"

