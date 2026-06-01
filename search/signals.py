from django.db.models.signals import post_save, post_delete
from django.dispatch import receiver
from django.contrib.contenttypes.models import ContentType
from community.models import Content
from resource.models import Resource
from user.models import CustomUser
from .models import SearchIndex


@receiver(post_save, sender=Content)
def update_content_search_index(sender, instance, created, **kwargs):
    """更新内容的搜索索引"""
    if instance.status != 'published':
        # 如果内容不是已发布状态，删除索引（如果存在）
        if not created:
            SearchIndex.objects.filter(
                content_type=ContentType.objects.get_for_model(instance),
                object_id=str(instance.id)
            ).delete()
        return

    # 构建或更新搜索索引
    index_data = {
        'title': instance.title,
        'content': instance.content,
        'summary': instance.content[:200] + '...' if len(instance.content) > 200 else instance.content,
        'type': 'content',
        'category': instance.category,
        'tags': instance.tags,
        'author': instance.author,
        'username': instance.author.username,
        'views': instance.views,
        'likes': instance.likes_count,
        'comments': instance.comments_count,
        'is_active': True,
        'is_deleted': False
    }

    SearchIndex.objects.update_or_create(
        content_type=ContentType.objects.get_for_model(instance),
        object_id=str(instance.id),
        defaults=index_data
    )


@receiver(post_delete, sender=Content)
def delete_content_search_index(sender, instance, **kwargs):
    """删除内容的搜索索引"""
    SearchIndex.objects.filter(
        content_type=ContentType.objects.get_for_model(instance),
        object_id=str(instance.id)
    ).delete()


@receiver(post_save, sender=Resource)
def update_resource_search_index(sender, instance, created, **kwargs):
    """更新资源的搜索索引"""
    if instance.status != 'approved':
        # 如果资源不是已通过状态，删除索引（如果存在）
        if not created:
            SearchIndex.objects.filter(
                content_type=ContentType.objects.get_for_model(instance),
                object_id=str(instance.id)
            ).delete()
        return

    # 构建或更新搜索索引
    index_data = {
        'title': instance.title,
        'content': instance.description,
        'summary': instance.description[:200] + '...' if len(instance.description) > 200 else instance.description,
        'type': 'resource',
        'category': instance.category,
        'tags': ','.join([tag.name for tag in instance.tags.all()]),
        'author': instance.uploader,
        'username': instance.uploader.username,
        'views': instance.views,
        'likes': 0,  # Resource模型目前没有likes字段，需要根据实际情况调整
        'comments': 0,  # Resource模型目前没有comments字段，需要根据实际情况调整
        'is_active': True,
        'is_deleted': False
    }

    SearchIndex.objects.update_or_create(
        content_type=ContentType.objects.get_for_model(instance),
        object_id=str(instance.id),
        defaults=index_data
    )


@receiver(post_delete, sender=Resource)
def delete_resource_search_index(sender, instance, **kwargs):
    """删除资源的搜索索引"""
    SearchIndex.objects.filter(
        content_type=ContentType.objects.get_for_model(instance),
        object_id=str(instance.id)
    ).delete()


@receiver(post_save, sender=CustomUser)
def update_user_search_index(sender, instance, created, **kwargs):
    """更新用户的搜索索引"""
    # 构建或更新搜索索引
    index_data = {
        'title': instance.username,
        'username': instance.username,
        'content': instance.bio or '',
        'summary': instance.bio[:200] + '...' if instance.bio and len(instance.bio) > 200 else instance.bio or '',
        'type': 'user',
        'author': instance,
        'is_active': True,
        'is_deleted': False
    }

    SearchIndex.objects.update_or_create(
        content_type=ContentType.objects.get_for_model(instance),
        object_id=str(instance.id),
        defaults=index_data
    )


@receiver(post_delete, sender=CustomUser)
def delete_user_search_index(sender, instance, **kwargs):
    """删除用户的搜索索引"""
    SearchIndex.objects.filter(
        content_type=ContentType.objects.get_for_model(instance),
        object_id=str(instance.id)
    ).delete()
