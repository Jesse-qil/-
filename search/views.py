from django.shortcuts import render
from django.db.models import Q, Count, F
from django.core.paginator import Paginator
from search.models import SearchIndex


def search_view(request):
    query = request.GET.get('q', '')
    search_type = request.GET.get('type', 'all')  # 默认搜索所有类型
    sort_by = request.GET.get('sort', 'relevance')  # 默认按相关度排序
    page = request.GET.get('page', 1)
    per_page = 10

    # 初始化结果字典
    results = {
        'content': [],
        'user': [],
        'resource': [],
        'total': 0
    }

    if query:
        # 基础查询条件
        base_query = Q(title__icontains=query) | Q(content__icontains=query) | Q(tags__icontains=query)

        # 内容搜索
        if search_type in ['all', 'content']:
            content_indexes = SearchIndex.objects.filter(base_query, type='content').select_related('author', 'content_type')
            # 根据排序条件排序
            if sort_by == 'publish_time':
                content_indexes = content_indexes.order_by('-created_at')
            elif sort_by == 'popularity':
                content_indexes = content_indexes.order_by('-likes', '-comments', '-views', '-created_at')
            else:  # relevance
                # 基于标题、标签、内容的相关度排序
                content_indexes = content_indexes.annotate(
                    title_match=Q(title__icontains=query),
                    tag_match=Q(tags__icontains=query),
                    content_match=Q(content__icontains=query)
                ).order_by('-title_match', '-tag_match', '-content_match', '-created_at')
            # 限制結果數量，避免加載過多數據
            results['content'] = [index.content_object for index in content_indexes[:100]]

        # 用户搜索
        if search_type in ['all', 'user']:
            user_indexes = SearchIndex.objects.filter(base_query, type='user').select_related('author', 'content_type')
            # 根据排序条件排序
            if sort_by == 'publish_time':
                user_indexes = user_indexes.order_by('-created_at')
            elif sort_by == 'popularity':
                user_indexes = user_indexes.order_by('-followers_count', '-created_at')
            else:  # relevance
                # 基于名称、标签、内容的相关度排序
                user_indexes = user_indexes.annotate(
                    name_match=Q(title__icontains=query),  # title 包含用户名和昵称
                    tag_match=Q(tags__icontains=query),
                    content_match=Q(content__icontains=query)  # content 包含用户简介等信息
                ).order_by('-name_match', '-tag_match', '-content_match', '-created_at')
            # 限制結果數量
            results['user'] = [index.content_object for index in user_indexes[:100]]

        # 资源搜索
        if search_type in ['all', 'resource']:
            resource_indexes = SearchIndex.objects.filter(base_query, type='resource').select_related('author', 'content_type')
            # 根据排序条件排序
            if sort_by == 'publish_time':
                resource_indexes = resource_indexes.order_by('-created_at')
            elif sort_by == 'popularity':
                resource_indexes = resource_indexes.order_by('-downloads_count', '-likes', '-views', '-created_at')
            else:  # relevance
                # 基于标题、标签、内容的相关度排序
                resource_indexes = resource_indexes.annotate(
                    title_match=Q(title__icontains=query),
                    tag_match=Q(tags__icontains=query),
                    content_match=Q(content__icontains=query)
                ).order_by('-title_match', '-tag_match', '-content_match', '-created_at')
            # 限制結果數量
            results['resource'] = [index.content_object for index in resource_indexes[:100]]

        # 计算总结果数
        results['total'] = len(results['content']) + len(results['user']) + len(results['resource'])

    # 分页处理
    paginated_results = {}
    for key, value in results.items():
        if key != 'total' and value:
            paginator = Paginator(value, per_page)
            paginated_results[key] = paginator.get_page(page)
        elif key != 'total':
            paginated_results[key] = []
        else:
            paginated_results[key] = value

    # 上下文数据
    context = {
        'query': query,
        'search_type': search_type,
        'sort_by': sort_by,
        'results': paginated_results,
        'page': page,
        'per_page': per_page
    }

    return render(request, 'search/results.html', context)

