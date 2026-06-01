from django.core.management.base import BaseCommand
from django.contrib.contenttypes.models import ContentType
from community.models import Content
from resource.models import Resource
from user.models import CustomUser
from search.models import SearchIndex


class Command(BaseCommand):
    help = 'Populate the search index with existing data'

    def handle(self, *args, **kwargs):
        # 清空现有索引
        self.stdout.write(self.style.WARNING('Clearing existing search index...'))
        SearchIndex.objects.all().delete()
        self.stdout.write(self.style.SUCCESS('Existing search index cleared.'))

        # 填充内容索引
        self.stdout.write(self.style.WARNING('Populating content search index...'))
        content_count = 0
        for content in Content.objects.filter(status='published'):
            SearchIndex.objects.create(
                content_type=ContentType.objects.get_for_model(content),
                object_id=str(content.id),
                title=content.title,
                content=content.content,
                summary=content.content[:200] + '...' if len(content.content) > 200 else content.content,
                type='content',
                category=content.category,
                tags=content.tags,
                author=content.author,
                username=content.author.username,
                views=content.views,
                likes=content.likes_count,
                comments=content.comments_count,
                is_active=True,
                is_deleted=False
            )
            content_count += 1
        self.stdout.write(self.style.SUCCESS(f'Content search index populated: {content_count} items.'))

        # 填充资源索引
        self.stdout.write(self.style.WARNING('Populating resource search index...'))
        resource_count = 0
        for resource in Resource.objects.filter(status='approved'):
            SearchIndex.objects.create(
                content_type=ContentType.objects.get_for_model(resource),
                object_id=str(resource.id),
                title=resource.title,
                content=resource.description,
                summary=resource.description[:200] + '...' if len(resource.description) > 200 else resource.description,
                type='resource',
                category=resource.category,
                tags=','.join([tag.name for tag in resource.tags.all()]),
                author=resource.uploader,
                username=resource.uploader.username,
                views=resource.views,
                likes=0,
                comments=0,
                is_active=True,
                is_deleted=False
            )
            resource_count += 1
        self.stdout.write(self.style.SUCCESS(f'Resource search index populated: {resource_count} items.'))

        # 填充用户索引
        self.stdout.write(self.style.WARNING('Populating user search index...'))
        user_count = 0
        for user in CustomUser.objects.all():
            SearchIndex.objects.create(
                content_type=ContentType.objects.get_for_model(user),
                object_id=str(user.id),
                title=user.username,
                username=user.username,
                content=user.bio or '',
                summary=user.bio[:200] + '...' if user.bio and len(user.bio) > 200 else user.bio or '',
                type='user',
                author=user,
                is_active=True,
                is_deleted=False
            )
            user_count += 1
        self.stdout.write(self.style.SUCCESS(f'User search index populated: {user_count} items.'))

        # 总结
        total_count = content_count + resource_count + user_count
        self.stdout.write(self.style.SUCCESS(f'Total search index populated: {total_count} items.'))
        self.stdout.write(self.style.SUCCESS('Search index population completed successfully!'))
