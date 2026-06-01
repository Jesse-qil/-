import os
import sys
sys.path.append(os.path.dirname(os.path.abspath(__file__)))
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'core.settings')
import django
django.setup()

from resource.models import Tag, Resource
from user.models import CustomUser
from datetime import datetime

# 初始化标签
def init_tags():
    tags = [
        'Python', 'Django', '前端', 'React', 'Vue', 'JavaScript', 'HTML/CSS',
        '后端', '数据库', 'MySQL', 'PostgreSQL', 'Redis', '算法', '数据结构',
        '人工智能', '机器学习', '深度学习', '大数据', 'DevOps', 'Docker', 'Kubernetes',
        'Linux', 'Git', 'GitHub', '测试', '自动化', '性能优化', '安全'
    ]
    for tag_name in tags:
        Tag.objects.get_or_create(name=tag_name)
    print('标签初始化完成！')

# 初始化资源
def init_resources():
    try:
        # 获取上传者（假设admin用户已存在）
        uploader = CustomUser.objects.get(username='admin')
        
        # 创建测试资源
        resources = [
            {
                'title': 'Python入门教程',
                'description': 'Python编程语言的基础入门教程，适合初学者学习。',
                'file': '',  # 这里需要替换为实际文件路径
                'category': 'tutorial',
                'tags': ['Python', '教程'],
                'required_integral': 0
            },
            {
                'title': 'Django项目实战',
                'description': '基于Django框架的Web项目实战，从0到1构建完整应用。',
                'file': '',  # 这里需要替换为实际文件路径
                'category': 'tutorial',
                'tags': ['Django', 'Python', '后端'],
                'required_integral': 5
            },
            {
                'title': '前端开发最佳实践',
                'description': '前端开发中的最佳实践和常见问题解决方案。',
                'file': '',  # 这里需要替换为实际文件路径
                'category': 'technical_article',
                'tags': ['前端', 'React', 'Vue', 'JavaScript'],
                'required_integral': 3
            }
        ]
        
        for resource_data in resources:
            # 创建资源对象
            resource = Resource(
                title=resource_data['title'],
                description=resource_data['description'],
                # file=resource_data['file'],  # 文件字段需要实际文件
                category=resource_data['category'],
                uploader=uploader,
                status='approved',  # 设置为已通过审核
                required_integral=resource_data['required_integral']
            )
            resource.save()
            
            # 添加标签
            for tag_name in resource_data['tags']:
                tag, _ = Tag.objects.get_or_create(name=tag_name)
                resource.tags.add(tag)
        
        print('资源初始化完成！')
    except CustomUser.DoesNotExist:
        print('admin用户不存在，请先创建超级用户！')

# 主函数
def main():
    init_tags()
    init_resources()

if __name__ == '__main__':
    main()
