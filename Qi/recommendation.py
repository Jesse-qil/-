from django.contrib.auth import get_user_model
from django.contrib.contenttypes.models import ContentType
from django.db.models import F, Sum
from community.models import Content
from notification.models import UserBehavior
import collections

User = get_user_model()


def get_content_recommendations(user, num_recommendations=10):
    """
    基于用户浏览历史推荐内容
    """
    # 获取用户的浏览历史
    view_behavior = UserBehavior.objects.filter(user=user, type='view').order_by('-created_at')
    
    # 如果没有浏览历史，返回热门内容
    if not view_behavior.exists():
        return get_hot_content(num_recommendations)
    
    # 统计用户浏览内容的标签
    tag_counter = collections.defaultdict(int)
    for behavior in view_behavior:
        content = behavior.content_object
        if hasattr(content, 'tags') and content.tags:
            tags = content.tags.split(',')
            for tag in tags:
                tag_counter[tag.strip()] += 1
    
    # 如果没有标签信息，返回热门内容
    if not tag_counter:
        return get_hot_content(num_recommendations)
    
    # 基于标签推荐内容
    recommended_content = set()
    for tag, count in tag_counter.most_common():
        if len(recommended_content) >= num_recommendations:
            break
        
        # 查找包含该标签且用户未浏览过的内容
        content_query = Content.objects.filter(tags__icontains=tag, status='published')
        
        # 排除用户已浏览过的内容
        viewed_content_ids = [behavior.object_id for behavior in view_behavior]
        content_query = content_query.exclude(id__in=viewed_content_ids)
        
        for content in content_query[:num_recommendations - len(recommended_content)]:
            recommended_content.add(content)
    
    # 如果推荐内容不足，补充热门内容
    if len(recommended_content) < num_recommendations:
        hot_content = get_hot_content(num_recommendations - len(recommended_content))
        recommended_content.update(hot_content)
    
    return list(recommended_content)[:num_recommendations]


def get_creator_recommendations(user, num_recommendations=10):
    """
    基于关注领域的创作者推荐
    """
    # 获取用户关注的创作者
    following_users = user.following.all()
    following_ids = [f.followed.id for f in following_users]
    
    # 获取用户浏览内容的标签
    view_behavior = UserBehavior.objects.filter(user=user, type='view').order_by('-created_at')
    tag_counter = collections.defaultdict(int)
    for behavior in view_behavior:
        content = behavior.content_object
        if hasattr(content, 'tags') and content.tags:
            tags = content.tags.split(',')
            for tag in tags:
                tag_counter[tag.strip()] += 1
    
    # 基于标签推荐创作者
    recommended_creators = set()
    
    # 如果有标签信息
    if tag_counter:
        for tag, count in tag_counter.most_common():
            if len(recommended_creators) >= num_recommendations:
                break
            
            # 查找发布过包含该标签内容的创作者
            content_query = Content.objects.filter(tags__icontains=tag, status='published')
            creator_ids = content_query.values_list('author_id', flat=True).distinct()
            
            # 排除用户已关注的创作者
            creator_ids = [cid for cid in creator_ids if cid not in following_ids]
            
            for cid in creator_ids[:num_recommendations - len(recommended_creators)]:
                creator = User.objects.get(id=cid)
                recommended_creators.add(creator)
    
    # 如果推荐创作者不足，补充热门创作者
    if len(recommended_creators) < num_recommendations:
        hot_creators = get_hot_creators(num_recommendations - len(recommended_creators))
        recommended_creators.update(hot_creators)
    
    return list(recommended_creators)[:num_recommendations]


def get_hot_content(num_recommendations=10):
    """
    获取热门内容（按点赞数、浏览量、评论数多维度排序）
    """
    return list(Content.objects.filter(status='published')
               .annotate(score=2*F('likes_count') + F('views') + 5*F('comments_count'))
               .order_by('-score', '-created_at')[:num_recommendations])


def get_hot_creators(num_recommendations=10):
    """
    获取热门创作者（按发布内容的点赞数、浏览量、评论数多维度排序）
    """
    # 基于创作者发布内容的总点赞数、浏览量、评论数计算热度
    return list(User.objects.annotate(
               total_score=2*Sum('contents__likes_count') + Sum('contents__views') + 5*Sum('contents__comments_count'))
               .order_by('-total_score')[:num_recommendations])


def record_user_behavior(user, content_object, behavior_type):
    """
    记录用户行为
    """
    content_type = ContentType.objects.get_for_model(content_object)
    UserBehavior.objects.create(
        user=user,
        type=behavior_type,
        content_type=content_type,
        object_id=content_object.id
    )