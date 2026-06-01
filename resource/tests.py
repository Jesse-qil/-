from django.test import TestCase, Client
from user.models import CustomUser
from django.urls import reverse
from resource.models import Resource
import os
from django.conf import settings

class ResourceViewTests(TestCase):
    def setUp(self):
        # 创建测试用户
        self.user = CustomUser.objects.create_user(username='testuser', password='123456', email='test@example.com')
        # 设置用户为工作人员，以便访问审核功能
        self.user.is_staff = True
        self.user.save()
        self.admin_user = CustomUser.objects.create_user(username='admin', password='123456', email='admin@example.com', is_staff=True, role='admin')
        
        # 创建媒体目录
        if not os.path.exists(settings.MEDIA_ROOT):
            os.makedirs(settings.MEDIA_ROOT)
        
        # 创建测试文件
        self.test_file_path = os.path.join(settings.MEDIA_ROOT, 'test_file.txt')
        with open(self.test_file_path, 'w') as f:
            f.write('测试内容')
        
        # 创建测试资源
        self.resource = Resource.objects.create(
            title='测试资源',
            description='这是一个测试资源',
            file='test_file.txt',  # 相对于media目录的路径
            file_size=100,
            file_type='txt',
            category='technical_article',
            uploader=self.user,
            status='approved',
            required_integral=0
        )
        
        # 客户端
        self.client = Client()
        # 登录用户以访问需要权限的视图
        self.client.login(username='testuser', password='123456')
    
    def test_resource_list(self):
        """测试资源列表视图"""
        response = self.client.get(reverse('resource:resource_list'))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, '测试资源')
    
    def test_resource_detail(self):
        """测试资源详情视图"""
        response = self.client.get(reverse('resource:resource_detail', args=[self.resource.id]))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, '测试资源')
        self.assertContains(response, '这是一个测试资源')
    
    def test_resource_upload(self):
        """测试资源上传视图"""
        self.client.login(username='testuser', password='123456')
        response = self.client.get(reverse('resource:resource_upload'))
        self.assertEqual(response.status_code, 200)
        
        # 测试上传资源
        test_file_path = os.path.join(settings.BASE_DIR, 'resource/tests/test_file.txt')
        with open(test_file_path, 'w') as f:
            f.write('测试内容')
        
        response = self.client.post(
            reverse('resource:resource_upload'),
            {
                'title': '新测试资源',
                'description': '新的测试资源描述',
                'file': open(test_file_path, 'rb'),
                'category': 'technical_article',
                'required_integral': 0
            }
        )
        
        # 检查是否成功提交
        self.assertEqual(response.status_code, 302)
        self.assertRedirects(response, reverse('resource:resource_list'))
        
        # 检查资源是否创建（状态应为pending）
        self.assertTrue(Resource.objects.filter(title='新测试资源', status='pending').exists())
        
        # 清理测试文件
        os.remove(test_file_path)
    
    def test_resource_download(self):
        """测试资源下载视图"""
        self.client.login(username='testuser', password='123456')
        response = self.client.get(reverse('resource:resource_download', args=[self.resource.id]))
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response['Content-Type'], 'application/octet-stream')
    
    def test_resource_approval(self):
        """测试资源审核列表视图"""
        # 创建一个待审核的资源
        pending_resource = Resource.objects.create(
            title='待审核资源',
            description='这是一个待审核的资源',
            file='test_file.txt',
            file_size=100,
            file_type='txt',
            category='technical_article',
            uploader=self.user,
            status='pending',
            required_integral=0
        )
        
        # 使用管理员账户登录访问审核列表
        self.client.login(username='admin', password='123456')
        response = self.client.get(reverse('resource:resource_approval'))
        self.assertEqual(response.status_code, 200)
    
    def test_resource_approve(self):
        """测试资源审核通过功能"""
        # 创建待审核资源的测试文件
        pending_file_path = os.path.join(settings.MEDIA_ROOT, 'pending_file.txt')
        with open(pending_file_path, 'w') as f:
            f.write('待审核资源内容')
        
        # 创建一个待审核的资源
        pending_resource = Resource.objects.create(
            title='待审核资源',
            description='这是一个待审核的资源',
            file='pending_file.txt',
            file_size=100,
            file_type='txt',
            category='technical_article',
            uploader=self.user,
            status='pending',
            required_integral=0
        )
        
        # 使用管理员用户登录
        self.client.login(username='admin', password='123456')
        response = self.client.get(reverse('resource:resource_approve', args=[pending_resource.id]))
        
        # 检查是否成功跳转到审核列表
        self.assertEqual(response.status_code, 302)
        self.assertRedirects(response, reverse('resource:resource_approval'))
        
        # 检查资源状态是否已改为approved
        pending_resource.refresh_from_db()
        self.assertEqual(pending_resource.status, 'approved')
        
        # 清理测试文件
        if os.path.exists(pending_file_path):
            os.remove(pending_file_path)
    
    def test_resource_reject(self):
        """测试资源审核拒绝功能"""
        # 创建待审核资源的测试文件
        pending_file_path = os.path.join(settings.MEDIA_ROOT, 'pending_file.txt')
        with open(pending_file_path, 'w') as f:
            f.write('待审核资源内容')
        
        # 创建一个待审核的资源
        pending_resource = Resource.objects.create(
            title='待审核资源',
            description='这是一个待审核的资源',
            file='pending_file.txt',
            file_size=100,
            file_type='txt',
            category='technical_article',
            uploader=self.user,
            status='pending',
            required_integral=0
        )
        
        # 使用管理员用户登录
        self.client.login(username='admin', password='123456')
        response = self.client.get(reverse('resource:resource_reject', args=[pending_resource.id]))
        
        # 检查是否成功跳转到审核列表
        self.assertEqual(response.status_code, 302)
        self.assertRedirects(response, reverse('resource:resource_approval'))
        
        # 检查资源状态是否已改为rejected
        pending_resource.refresh_from_db()
        self.assertEqual(pending_resource.status, 'rejected')
        
        # 清理测试文件
        if os.path.exists(pending_file_path):
            os.remove(pending_file_path)
