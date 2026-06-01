from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.http import HttpResponse, Http404, JsonResponse
from django.db.models import Q, F
from django.core.paginator import Paginator
from django.db import transaction
from wsgiref.util import FileWrapper
import os
import fitz  # PyMuPDF
from PIL import Image
import io
import uuid
from django.conf import settings
from .models import Resource, ImageExtractor, Tag
from .forms import ResourceForm
from user.models import CustomUser, IntegralTransaction

# 资源上传视图
@login_required
def resource_upload(request):
    if request.method == 'POST':
        form = ResourceForm(request.POST, request.FILES)
        if form.is_valid():
            resource = form.save(commit=False)
            resource.uploader = request.user
            resource.save()
            
            # 上传资源奖励积分（例如奖励5积分）- 使用 F() 表達式和事務確保數據一致性
            with transaction.atomic():
                CustomUser.objects.filter(pk=request.user.pk).update(integral=F('integral') + 5)
                request.user.refresh_from_db()
                # 记录积分变动
                IntegralTransaction.objects.create(
                    user=request.user,
                    amount=5,
                    transaction_type='earn',
                    reason='resource_upload',
                    related_id=resource.id,
                    related_model='Resource'
                )
            
            messages.success(request, '资源上传成功，正在等待管理员审核')
            return redirect('resource:resource_list')
    else:
        form = ResourceForm()
    return render(request, 'resource/upload.html', {'form': form})

# 资源列表视图
def resource_list(request):
    # 優化查詢：預加載上傳者信息
    resources = Resource.objects.filter(status='approved').select_related('uploader').prefetch_related('tags').order_by('-upload_time')
    search_query = request.GET.get('q', '')
    category = request.GET.get('category')
    min_integral = request.GET.get('min_integral')
    max_integral = request.GET.get('max_integral')

    # 搜索功能
    if search_query:
        resources = resources.filter(Q(title__icontains=search_query) | Q(description__icontains=search_query) | Q(tags__name__icontains=search_query)).distinct()

    # 分类筛选
    if category:
        resources = resources.filter(category=category)

    # 积分范围筛选
    if min_integral:
        try:
            resources = resources.filter(required_integral__gte=int(min_integral))
        except ValueError:
            pass  # 如果输入不是整数，忽略该筛选条件
    if max_integral:
        try:
            resources = resources.filter(required_integral__lte=int(max_integral))
        except ValueError:
            pass  # 如果输入不是整数，忽略该筛选条件

    # 获取所有分类选项，用于模板中的下拉菜单
    category_choices = Resource._meta.get_field('category').choices

    # 添加分页功能，每页显示12个资源
    paginator = Paginator(resources, 12)
    page_number = request.GET.get('page', 1)
    page_obj = paginator.get_page(page_number)

    return render(request, 'resource/list.html', {'page_obj': page_obj, 'search_query': search_query, 'category_choices': category_choices, 'selected_category': category, 'min_integral': min_integral, 'max_integral': max_integral})

# 资源下载视图
@login_required
def resource_download(request, resource_id):
    resource = get_object_or_404(Resource, id=resource_id, status='approved')
    
    # 检查用户积分是否足够
    if request.user.integral < resource.required_integral:
        messages.error(request, f'积分不足，需要{resource.required_integral}积分才能下载该资源')
        return redirect('resource:resource_list')
    
    # 使用事務和 F() 表達式確保數據一致性
    with transaction.atomic():
        # 扣除积分
        CustomUser.objects.filter(pk=request.user.pk).update(integral=F('integral') - resource.required_integral)
        request.user.refresh_from_db()
        # 记录积分变动
        IntegralTransaction.objects.create(
            user=request.user,
            amount=-resource.required_integral,
            transaction_type='spend',
            reason='resource_download',
            related_id=resource.id,
            related_model='Resource'
        )
        # 增加下载次数
        Resource.objects.filter(pk=resource.pk).update(download_count=F('download_count') + 1)
        resource.refresh_from_db()
    
    # 构建实际文件路径并提供下载
    file_path = os.path.join(settings.MEDIA_ROOT, str(resource.file))
    
    # 检查文件是否存在
    if not os.path.exists(file_path) or not os.path.isfile(file_path):
        messages.error(request, '文件不存在或已被删除')
        return redirect('resource:resource_list')
    
    # 读取文件内容
    with open(file_path, 'rb') as f:
        content = f.read()
    
    # 根据文件扩展名设置content_type
    ext = os.path.splitext(file_path)[1].lower()
    content_type = 'application/octet-stream'  # 默认类型
    
    # 常见文件类型的content_type映射
    content_types = {
        '.txt': 'text/plain',
        '.pdf': 'application/pdf',
        '.doc': 'application/msword',
        '.docx': 'application/vnd.openxmlformats-officedocument.wordprocessingml.document',
        '.xls': 'application/vnd.ms-excel',
        '.xlsx': 'application/vnd.openxmlformats-officedocument.spreadsheetml.sheet',
        '.jpg': 'image/jpeg',
        '.jpeg': 'image/jpeg',
        '.png': 'image/png',
        '.gif': 'image/gif',
        '.svg': 'image/svg+xml',
    }
    
    if ext in content_types:
        content_type = content_types[ext]
    
    # 创建响应
    response = HttpResponse(content, content_type=content_type)
    response['Content-Disposition'] = f'attachment; filename="{os.path.basename(file_path)}"'
    
    return response

# 资源详情视图
def resource_detail(request, resource_id):
    # 優化查詢：預加載上傳者和標籤
    resource = get_object_or_404(Resource.objects.select_related('uploader').prefetch_related('tags'), id=resource_id, status='approved')
    # 使用 F() 表達式優化視圖計數更新
    Resource.objects.filter(pk=resource.pk).update(views=F('views') + 1)
    resource.refresh_from_db()
    # 優化相關資源查詢
    related_resources = Resource.objects.filter(
        category=resource.category, 
        status='approved'
    ).exclude(id=resource.id).select_related('uploader')[:5]
    return render(request, 'resource/detail.html', {'resource': resource, 'related_resources': related_resources})

# 资源审核视图（仅管理员可用）
@login_required
def resource_approval(request):
    if request.user.role != 'admin':
        messages.error(request, '您没有权限访问此页面')
        return redirect('home:index')
    
    # 優化查詢：預加載上傳者信息
    resources = Resource.objects.filter(status='pending').select_related('uploader').order_by('-upload_time')
    return render(request, 'resource/approval.html', {'resources': resources})

# 从PDF中提取图片并保存到数据库
def extract_images_from_pdf(resource):
    if resource.file_type.lower() != 'pdf':
        return False
    
    file_path = os.path.join(settings.MEDIA_ROOT, str(resource.file))
    
    try:
        # 打开PDF文件
        pdf_document = fitz.open(file_path)
        
        # 遍历每一页
        for page_number in range(len(pdf_document)):
            page = pdf_document[page_number]
            
            # 获取页面上的所有图片
            images = page.get_images(full=True)
            
            # 遍历每个图片
            for image_index, img in enumerate(images):
                xref = img[0]
                base_image = pdf_document.extract_image(xref)
                image_bytes = base_image["image"]
                image_ext = base_image["ext"]
                
                # 将图片转换为PIL格式以确保兼容性
                image = Image.open(io.BytesIO(image_bytes))
                
                # 创建一个临时IO对象来保存图片
                image_io = io.BytesIO()
                image.save(image_io, format=image_ext.upper())
                image_io.seek(0)
                
                # 创建唯一的文件名
                filename = f"{uuid.uuid4()}.{image_ext}"
                
                # 创建ImageExtractor对象并保存
                image_extractor = ImageExtractor(
                    resource=resource,
                    page_number=page_number + 1,  # 页码从1开始
                    image_index=image_index + 1   # 图片索引从1开始
                )
                image_extractor.image.save(filename, image_io)
        
        pdf_document.close()
        return True
    except Exception as e:
        print(f"提取图片失败: {e}")
        return False

# 审核通过视图（仅管理员可用）
@login_required
def resource_approve(request, resource_id):
    if request.user.role != 'admin':
        messages.error(request, '您没有权限执行此操作')
        return redirect('home:index')
    
    resource = get_object_or_404(Resource, id=resource_id)
    resource.status = 'approved'
    resource.save()
    
    # 提取图片（如果是PDF文件）
    if resource.file_type.lower() == 'pdf':
        extract_images_from_pdf(resource)
    
    messages.success(request, '资源审核通过')
    return redirect('resource:resource_approval')

# 审核拒绝视图（仅管理员可用）
@login_required
def resource_reject(request, resource_id):
    if request.user.role != 'admin':
        messages.error(request, '您没有权限执行此操作')
        return redirect('resource:resource_approval')
    
    resource = get_object_or_404(Resource, id=resource_id)
    resource.status = 'rejected'
    resource.save()
    
    messages.success(request, '资源审核拒绝')
    return redirect('resource:resource_approval')


# 标签创建视图
@login_required
def tag_create(request):
    if request.method == 'POST':
        name = request.POST.get('name', '').strip()
        if name:
            tag, created = Tag.objects.get_or_create(name=name)
            return JsonResponse({
                'id': tag.id,
                'name': tag.name,
                'created': created
            })
        else:
            return JsonResponse({'error': '标签名称不能为空'}, status=400)
    return JsonResponse({'error': '无效请求'}, status=400)


