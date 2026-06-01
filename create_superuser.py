import os
import sys
sys.path.append(os.path.dirname(os.path.abspath(__file__)))
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'core.settings')
import django
django.setup()

from user.models import CustomUser
# 创建管理员账号
if not CustomUser.objects.filter(username='root').exists():
    CustomUser.objects.create_superuser(username='root', email='root@example.com', password='******')
    print("管理员账号root创建成功！")
else:
    print("管理员账号root已存在！")

# 创建测试用户
username = 'admin'
email = 'admin@example.com'
if not CustomUser.objects.filter(username=username).exists():
    CustomUser.objects.create_user(username=username, email=email, password='***')
    print(f"测试用户{username}创建成功！")
else:
    print(f"测试用户{username}已存在！")