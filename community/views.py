from django.shortcuts import render, redirect, get_object_or_404
from django.views.generic import (ListView, DetailView, CreateView, UpdateView)
from django.contrib.auth.mixins import LoginRequiredMixin
from django.contrib.auth.decorators import login_required
from django.contrib.auth import get_user_model
from django.db.models import Q, F, Count, Prefetch
from django.http import HttpResponseForbidden
from django.contrib.contenttypes.models import ContentType
from .models import Content, Like, Comment, Collection
from .forms import ContentForm
from Qi.recommendation import record_user_behavior


class ContentCreateView(LoginRequiredMixin, CreateView):
    model = Content
    form_class = ContentForm
    template_name = 'community/content_edit.html'
    success_url = '/community/content/list/'

    def form_valid(self, form):
        form.instance.author = self.request.user
        return super().form_valid(form)


class ContentEditView(LoginRequiredMixin, UpdateView):
    model = Content
    form_class = ContentForm
    template_name = 'community/content_edit.html'
    success_url = '/community/content/list/'

    def get_queryset(self):
        return Content.objects.filter(author=self.request.user)


class ContentListView(ListView):
    model = Content
    template_name = 'community/content_list.html'
    context_object_name = 'contents'  # 确保模板中使用'contents'变量
    paginate_by = 10

    def get_queryset(self):
        # 使用 select_related 優化外鍵查詢，prefetch_related 優化多對多和反向關係
        queryset = Content.objects.filter(status='published').select_related('author').prefetch_related('likes', 'collections').order_by('-created_at')

        # Category filter
        category = self.request.GET.get('category')
        if category:
            queryset = queryset.filter(category=category)

        # Tag filter
        tag = self.request.GET.get('tag')
        if tag:
            queryset = queryset.filter(tags__icontains=tag)

        # Search filter
        search_query = self.request.GET.get('search')
        if search_query:
            queryset = queryset.filter(Q(title__icontains=search_query) | Q(content__icontains=search_query))

        return queryset

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        # Get all unique categories for filter
        context['categories'] = Content.objects.values_list('category', flat=True).distinct()
        # Get all unique tags for filter
        all_tags = Content.objects.values_list('tags', flat=True)
        tags = set()
        for tag_list in all_tags:
            if tag_list:
                tags.update([tag.strip() for tag in tag_list.split(',')])
        context['tags'] = sorted(tags)
        return context


class ContentDetailView(DetailView):
    model = Content
    template_name = 'community/content_detail.html'
    context_object_name = 'content'

    def get_queryset(self):
        # 優化查詢：預加載作者和評論
        return Content.objects.select_related('author').prefetch_related(
            Prefetch('comments', queryset=Comment.objects.select_related('author').filter(parent=None))
        )

    def get_object(self, queryset=None):
        obj = super().get_object(queryset)
        # 使用 F() 表達式優化視圖計數更新，避免競態條件
        Content.objects.filter(pk=obj.pk).update(views=F('views') + 1)
        obj.refresh_from_db()
        # Record user view behavior
        if self.request.user.is_authenticated:
            record_user_behavior(self.request.user, obj, 'view')
        return obj

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        # Get comments for this content (已通過 prefetch_related 優化)
        content_type = ContentType.objects.get_for_model(Content)
        context['comments'] = Comment.objects.filter(
            content_type=content_type,
            object_id=self.object.id,
            parent=None
        ).select_related('author').prefetch_related('replies__author')
        
        # Check if current user has liked the content
        if self.request.user.is_authenticated:
            context['is_liked'] = Like.objects.filter(user=self.request.user, content=self.object).exists()
            context['is_collected'] = Collection.objects.filter(user=self.request.user, content=self.object).exists()
        else:
            context['is_liked'] = False
            context['is_collected'] = False
        return context


@login_required
def draft_list(request):
    # 優化查詢：預加載相關數據
    drafts = Content.objects.filter(author=request.user, status='draft').select_related('author').order_by('-created_at')
    return render(request, 'community/draft_list.html', {'drafts': drafts})


@login_required
def content_publish(request, pk):
    content = get_object_or_404(Content, pk=pk)
    if content.author != request.user:
        return HttpResponseForbidden("You don't have permission to publish this content.")
    content.status = 'published'
    content.save()
    return redirect('community:content_detail', pk=pk)


@login_required
def content_delete(request, pk):
    content = get_object_or_404(Content, pk=pk)
    if content.author != request.user:
        return HttpResponseForbidden("You don't have permission to delete this content.")
    content.delete()
    return redirect('community:content_list')


@login_required
def content_collect(request, pk):
    content = get_object_or_404(Content, pk=pk)
    collection, created = Collection.objects.get_or_create(user=request.user, content=content)
    if not created:
        collection.delete()
    return redirect('community:content_detail', pk=pk)


@login_required
def content_like(request, pk):
    content = get_object_or_404(Content, pk=pk)
    like, created = Like.objects.get_or_create(user=request.user, content=content)
    if not created:
        like.delete()
    return redirect('community:content_detail', pk=pk)


@login_required
def content_comment(request, pk):
    content = get_object_or_404(Content, pk=pk)
    if request.method == 'POST':
        content_text = request.POST.get('content')
        parent_id = request.POST.get('parent_id')
        if content_text:
            comment_kwargs = {
                'content': content_text,
                'author': request.user,
                'content_type': ContentType.objects.get_for_model(Content),
                'object_id': pk
            }
            if parent_id:
                comment_kwargs['parent'] = get_object_or_404(Comment, pk=parent_id)
            Comment.objects.create(**comment_kwargs)
    return redirect('community:content_detail', pk=pk)


@login_required
def content_comment_delete(request, pk):
    comment = get_object_or_404(Comment, pk=pk)
    if comment.author == request.user:
        content_id = comment.object_id
        comment.delete()
        return redirect('community:content_detail', pk=content_id)
    return HttpResponseForbidden("You don't have permission to delete this comment.")


@login_required
def follow_user(request, user_id):
    """关注或取消关注用户"""
    user_to_follow = get_object_or_404(get_user_model(), pk=user_id)
    follow_relation, created = Follow.objects.get_or_create(
        follower=request.user, followed=user_to_follow
    )
    if not created:
        follow_relation.delete()
    # 可以根据需要重定向到不同的页面
    return redirect('user:profile', username=user_to_follow.username)


class UserContentListView(ListView):
    """显示特定用户发布的所有内容"""
    model = Content
    template_name = 'community/user_content_list.html'
    context_object_name = 'contents'
    paginate_by = 10  # 每页显示10条内容

    def get_queryset(self):
        username = self.kwargs.get('username')
        # 優化查詢：預加載作者信息
        return Content.objects.filter(author__username=username, status='published').select_related('author').order_by('-created_at')

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        username = self.kwargs.get('username')
        context['viewed_user'] = get_object_or_404(get_user_model(), username=username)
        return context
