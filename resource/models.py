from django.db import models
from user.models import CustomUser

class Tag(models.Model):
    name = models.CharField(max_length=50, unique=True, verbose_name='标签名称')
    create_time = models.DateTimeField(auto_now_add=True, verbose_name='创建时间')
    update_time = models.DateTimeField(auto_now=True, verbose_name='更新时间')
    
    class Meta:
        verbose_name = '标签'
        verbose_name_plural = '标签'
        db_table = '资源标签'
    
    def __str__(self):
        return self.name

class Resource(models.Model):
    CATEGORY_CHOICES = (
        ('technical_article', '技术文章'),
        ('tutorial', '教程'),
        ('tool', '工具'),
        ('code_sample', '代码示例'),
        ('ebook', '电子书'),
        ('other', '其他'),
    )
    
    STATUS_CHOICES = (
        ('pending', '待审核'),
        ('approved', '已通过'),
        ('rejected', '已拒绝'),
    )
    
    title = models.CharField(max_length=200, verbose_name='标题')
    description = models.TextField(verbose_name='描述')
    file = models.FileField(upload_to='resources/', blank=True, verbose_name='文件')
    file_size = models.IntegerField(default=0, verbose_name='文件大小(字节)')
    file_type = models.CharField(max_length=50, blank=True, default='', verbose_name='文件类型')
    category = models.CharField(max_length=50, choices=CATEGORY_CHOICES, verbose_name='分类')
    tags = models.ManyToManyField(Tag, related_name='resources', verbose_name='标签', blank=True)
    uploader = models.ForeignKey(CustomUser, on_delete=models.CASCADE, related_name='uploaded_resources', verbose_name='上传者')
    upload_time = models.DateTimeField(auto_now_add=True, verbose_name='上传时间')
    update_time = models.DateTimeField(auto_now=True, verbose_name='更新时间')
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='pending', verbose_name='审核状态')
    download_count = models.IntegerField(default=0, verbose_name='下载次数')
    views = models.IntegerField(default=0, verbose_name='浏览量')
    required_integral = models.IntegerField(default=0, verbose_name='所需积分')
    
    class Meta:
        verbose_name = '资源'
        verbose_name_plural = '资源'
        db_table = '学习资源'
    
    def __str__(self):
        return self.title
    
    def save(self, *args, **kwargs):
        # 自动计算并存储文件大小
        if self.file:
            self.file_size = self.file.size
            # 自动提取文件类型（扩展名）
            self.file_type = self.file.name.split('.')[-1] if '.' in self.file.name else ''
        super().save(*args, **kwargs)

class ImageExtractor(models.Model):
    resource = models.ForeignKey(Resource, on_delete=models.CASCADE, related_name='images', verbose_name='关联资源')
    image = models.ImageField(upload_to='extracted_images/', verbose_name='提取的图片')
    page_number = models.IntegerField(default=1, verbose_name='页码')
    image_index = models.IntegerField(default=0, verbose_name='图片索引')
    created_at = models.DateTimeField(auto_now_add=True, verbose_name='创建时间')
    updated_at = models.DateTimeField(auto_now=True, verbose_name='更新时间')
    
    class Meta:
        verbose_name = '提取图片'
        verbose_name_plural = '提取图片'
        db_table = '资源提取图片'
    
    def __str__(self):
        return f"{self.resource.title} - 第{self.page_number}页 - 图{self.image_index}"
