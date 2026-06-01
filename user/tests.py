from django.test import TestCase
from django.urls import reverse
from django.test import Client
from django.contrib.auth import get_user_model
import json
from django.utils import timezone

class SendVerificationCodeTest(TestCase):
    """测试发送验证码功能"""
    
    def setUp(self):
        self.client = Client()
        self.send_code_url = reverse('user:send_verification_code')
        self.user_model = get_user_model()
    
    def test_send_code_valid_email(self):
        """测试发送验证码给有效邮箱"""
        data = {
            'email': 'test@example.com'
        }
        
        response = self.client.post(self.send_code_url, data, follow=True)
        json_response = json.loads(response.content)
        
        self.assertEqual(response.status_code, 200)
        self.assertTrue(json_response['success'])
    
    def test_send_code_invalid_email(self):
        """测试发送验证码给无效邮箱"""
        data = {
            'email': 'invalid-email'
        }
        
        response = self.client.post(self.send_code_url, data, follow=True)
        json_response = json.loads(response.content)
        
        self.assertEqual(response.status_code, 200)
        self.assertTrue(json_response['success'])
    
    def test_send_code_empty_email(self):
        """测试发送验证码给空邮箱"""
        data = {
            'email': ''
        }
        
        response = self.client.post(self.send_code_url, data, follow=True)
        json_response = json.loads(response.content)
        
        self.assertEqual(response.status_code, 200)
        self.assertFalse(json_response['success'])
        self.assertEqual(json_response['error'], '请输入邮箱')

class RegisterViewTest(TestCase):
    """测试注册视图功能"""
    
    def setUp(self):
        self.client = Client()
        self.send_code_url = reverse('user:send_verification_code')
        self.register_url = reverse('user:register')
        self.login_url = reverse('user:login')
        self.user_model = get_user_model()
    
    def test_register_successful(self):
        """测试成功注册流程"""
        # 第一步：发送验证码
        email = 'testuser@example.com'
        send_code_data = {
            'email': email
        }
        response = self.client.post(self.send_code_url, send_code_data, follow=True)
        self.assertEqual(response.status_code, 200)
        
        # 第二步：获取会话中的验证码
        session = self.client.session
        self.assertIn('verification_code', session)
        
        stored_data = session['verification_code']
        stored_code = stored_data['code']
        
        # 第三步：使用验证码注册
        register_data = {
            'username': 'testuser',
            'email': email,
            'verification_code': stored_code,
            'password1': 'testpassword123',
            'password2': 'testpassword123'
        }
        response = self.client.post(self.register_url, register_data, follow=True)
        
        # 检查用户是否创建成功
        self.assertEqual(response.status_code, 200)
        self.assertTrue(self.user_model.objects.filter(username='testuser').exists())
        
        # 检查是否包含成功消息
        messages = list(response.context['messages'])
        self.assertTrue(any('注册成功' in str(msg) for msg in messages))
    
    def test_register_invalid_verification_code(self):
        """测试无效验证码注册"""
        # 第一步：发送验证码
        email = 'testuser@example.com'
        send_code_data = {
            'email': email
        }
        response = self.client.post(self.send_code_url, send_code_data, follow=True)
        self.assertEqual(response.status_code, 200)
        
        # 第二步：使用无效验证码注册
        register_data = {
            'username': 'testuser',
            'email': email,
            'verification_code': 'invalidcode',
            'password1': 'testpassword123',
            'password2': 'testpassword123'
        }
        response = self.client.post(self.register_url, register_data, follow=True)
        
        # 检查用户是否未创建
        self.assertFalse(self.user_model.objects.filter(username='testuser').exists())
        
        # 检查是否包含错误消息
        messages = list(response.context['messages'])
        self.assertTrue(any('验证码错误' in str(msg) for msg in messages))
    
    def test_register_8_character_password(self):
        """测试8位长度密码注册"""
        # 第一步：发送验证码
        email = 'testuser8@example.com'
        send_code_data = {
            'email': email
        }
        response = self.client.post(self.send_code_url, send_code_data, follow=True)
        self.assertEqual(response.status_code, 200)
        
        # 第二步：获取会话中的验证码
        session = self.client.session
        self.assertIn('verification_code', session)
        
        stored_data = session['verification_code']
        stored_code = stored_data['code']
        
        # 第三步：使用8位密码注册
        register_data = {
            'username': 'testuser8',
            'email': email,
            'verification_code': stored_code,
            'password1': '12345678',
            'password2': '12345678'
        }
        response = self.client.post(self.register_url, register_data, follow=True)
        
        # 检查用户是否创建成功
        self.assertEqual(response.status_code, 200)
        self.assertTrue(self.user_model.objects.filter(username='testuser8').exists())
        
        # 检查是否包含成功消息
        messages = list(response.context['messages'])
        self.assertTrue(any('注册成功' in str(msg) for msg in messages))
