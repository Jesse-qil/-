from django.contrib import admin
from resource.models import Resource, Tag, ImageExtractor

# 注册资源模型
admin.site.register(Resource)

# 注册标签模型
admin.site.register(Tag)

# 注册图片提取模型
admin.site.register(ImageExtractor)
