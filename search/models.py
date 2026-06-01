from django.db import models
from django.contrib.auth import get_user_model
from django.contrib.contenttypes.models import ContentType
from django.contrib.contenttypes.fields import GenericForeignKey
from django.utils.text import slugify

# 获取用户模型
User = get_user_model()


class SearchIndex(models.Model):
    """
    搜索索引模型，用于存储可搜索的内容、用户和资源信息
    """
    # 通用关系字段
    content_type = models.ForeignKey(ContentType, on_delete=models.CASCADE, related_name='search_indexes')
    object_id = models.CharField(max_length=255)
    content_object = GenericForeignKey('content_type', 'object_id')

    # 搜索基本信息
    title = models.CharField(max_length=255, blank=True, null=True, verbose_name='标题')
    content = models.TextField(blank=True, null=True, verbose_name='内容')
    summary = models.TextField(blank=True, null=True, verbose_name='摘要')

    # 分类信息
    type = models.CharField(max_length=20, choices=[
        ('content', '内容'),
        ('user', '用户'),
        ('resource', '资源'),
    ], verbose_name='类型')
    category = models.CharField(max_length=50, blank=True, null=True, verbose_name='分类')
    tags = models.TextField(blank=True, null=True, verbose_name='标签')

    # 用户信息
    author = models.ForeignKey(User, on_delete=models.CASCADE, related_name='created_search_indexes', blank=True, null=True, verbose_name='作者/上传者')
    username = models.CharField(max_length=150, blank=True, null=True, verbose_name='用户名')
    bio = models.TextField(blank=True, null=True, verbose_name='个人简介')

    # 元数据
    slug = models.SlugField(max_length=255, blank=True, null=True, verbose_name='Slug')
    created_at = models.DateTimeField(auto_now_add=True, verbose_name='创建时间')
    updated_at = models.DateTimeField(auto_now=True, verbose_name='更新时间')
    views = models.PositiveIntegerField(default=0, verbose_name='浏览量')
    likes = models.PositiveIntegerField(default=0, verbose_name='点赞数')
    comments = models.PositiveIntegerField(default=0, verbose_name='评论数')

    # 状态字段
    is_active = models.BooleanField(default=True, verbose_name='是否活跃')
    is_deleted = models.BooleanField(default=False, verbose_name='是否删除')

    class Meta:
        verbose_name = '搜索索引'
        verbose_name_plural = '搜索索引'
        db_table = '全文搜索索引'
        ordering = ['-updated_at']

    def __str__(self):
        return f"{self.type}: {self.title or self.username or 'Unnamed'}"

    def save(self, *args, **kwargs):
        # 自动生成slug
        if not self.slug and self.title:
            self.slug = slugify(self.title)
        elif not self.slug and self.username:
            self.slug = slugify(self.username)
        super().save(*args, **kwargs)

    def get_absolute_url(self):
        """
        获取搜索结果的绝对URL
        """
        if self.type == 'content':
            return f'/community/content/{self.object_id}/'
        elif self.type == 'user':
            return f'/user/profile/{self.object_id}/'
        elif self.type == 'resource':
            return f'/resource/{self.object_id}/'
        return '#'