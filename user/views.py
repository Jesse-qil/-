from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.forms import UserCreationForm, AuthenticationForm
from django.contrib.auth.decorators import login_required
from django.contrib.auth import get_user_model
from django.contrib import messages
from django.utils.http import urlsafe_base64_encode, urlsafe_base64_decode
from django.utils.encoding import force_bytes, force_str
from django.contrib.auth.tokens import default_token_generator
from django.core.mail import send_mail
from django.conf import settings
from django.utils.timezone import now
from django.db.models import Q, Count
import random
import string
from datetime import timedelta
from django.http import JsonResponse
from .forms import CustomUserCreationForm, UserProfileForm, LoginForm, PasswordResetForm
from .models import CustomUser
from community.models import Follow


# 普通用户登录视图
def login_view(request):
    if request.method == 'POST':
        form = LoginForm(request, data=request.POST)
        if form.is_valid():
            # 手动调用authenticate以确保使用正确的后端
            username = form.cleaned_data.get('username')
            password = form.cleaned_data.get('password')
            user = authenticate(request, username=username, password=password)
            if user:
                login(request, user)
                messages.success(request, '登录成功！')
                return redirect('community:content_list')
            else:
                messages.error(request, '登录失败，请检查邮箱/用户名和密码。')
        else:
            messages.error(request, '登录失败，请检查邮箱/用户名和密码。')
    else:
        form = LoginForm()
    # 移除不必要的查詢：登錄頁面不需要顯示所有用戶
    return render(request, 'user/login.html', {'form': form})

# 管理员登录视图
def admin_login_view(request):
    if request.method == 'POST':
        form = LoginForm(request, data=request.POST)
        if form.is_valid():
            username = form.cleaned_data.get('username')
            password = form.cleaned_data.get('password')
            user = authenticate(request, username=username, password=password)
            if user and user.role == 'admin':
                login(request, user)
                messages.success(request, '管理员登录成功！')
                return redirect('community:content_list')
            else:
                messages.error(request, '登录失败，请检查管理员账号和密码。')
        else:
            messages.error(request, '登录失败，请检查管理员账号和密码。')
    else:
        form = LoginForm()
    return render(request, 'user/admin_login.html', {'form': form})


# 发送验证码视图
def send_verification_code(request):
    if request.method == 'POST':
        email = request.POST.get('email')
        if not email:
            return JsonResponse({'success': False, 'error': '请输入邮箱'})
        
        # 生成6位随机验证码
        code = ''.join(random.choices(string.digits, k=6))
        
        # 将验证码存储在会话中，有效期15分钟
        request.session['verification_code'] = {
            'email': email,
            'code': code,
            'expiry': (now() + timedelta(minutes=15)).isoformat()
        }
        
        # 根据请求类型确定邮件主题
        request_type = request.POST.get('type', 'register')
        if request_type == 'password_reset':
            subject = '【Qi System】密码重置验证码'
            message = f'您的密码重置验证码是：{code}，验证码15分钟内有效。'
        else:
            subject = '【Qi System】注册验证码'
            message = f'您的注册验证码是：{code}，验证码15分钟内有效。'
            
        from_email = settings.DEFAULT_FROM_EMAIL
        recipient_list = [email]
        
        try:
            send_mail(subject, message, from_email, recipient_list, fail_silently=False)
            return JsonResponse({'success': True, 'message': '验证码发送成功'})
        except Exception as e:
            return JsonResponse({'success': False, 'error': f'发送验证码失败：{str(e)}'})
    return JsonResponse({'success': False, 'error': '无效请求'})

# 注册视图
def register_view(request):
    if request.method == 'POST':
        form = CustomUserCreationForm(request.POST)
        verification_code = request.POST.get('verification_code')
        
        if form.is_valid():
            email = form.cleaned_data['email']
            
            # 从会话中获取验证码
            stored_data = request.session.get('verification_code')
            if not stored_data:
                messages.error(request, '请先发送验证码')
                return render(request, 'user/register.html', {'form': form})
            
            # 验证会话中的验证码
            stored_email = stored_data['email']
            stored_code = stored_data['code']
            stored_expiry = now().fromisoformat(stored_data['expiry'])
            
            if email != stored_email:
                messages.error(request, '邮箱不匹配')
                return render(request, 'user/register.html', {'form': form})
            
            if now() > stored_expiry:
                messages.error(request, '验证码已过期')
                return render(request, 'user/register.html', {'form': form})
            
            if verification_code != stored_code:
                messages.error(request, '验证码错误')
                return render(request, 'user/register.html', {'form': form})
            
            # 保存用户并标记为已验证
            user = form.save(commit=False)
            user.is_verified = True
            user.save()
            
            # 清除会话中的验证码
            del request.session['verification_code']
            
            messages.success(request, '注册成功！请登录。')
            return redirect('user:login')
    else:
        form = CustomUserCreationForm()
    return render(request, 'user/register.html', {'form': form})


# 注销视图
def logout_view(request):
    logout(request)
    messages.success(request, '已成功注销。')
    return redirect('user:login')


# 个人主页视图
@login_required
def profile_view(request, username=None):
    # 如果有用户名参数，显示该用户的个人主页
    if username:
        # 優化查詢：預加載相關統計數據
        viewed_user = get_object_or_404(
            CustomUser.objects.annotate(
                following_count=Count('following'),
                followers_count=Count('followers')
            ),
            username=username
        )
        is_following = request.user.following.filter(followed=viewed_user).exists() if request.user.is_authenticated else False
    else:
        # 没有用户名参数，显示当前用户自己的主页
        viewed_user = request.user
        is_following = False
    return render(request, 'user/profile.html', {'user': viewed_user, 'is_following': is_following})


# 个人信息编辑视图
@login_required
def profile_edit_view(request):
    if request.method == 'POST':
        form = UserProfileForm(request.POST, request.FILES, instance=request.user)
        if form.is_valid():
            form.save()
            messages.success(request, '个人信息已更新。')
            return redirect('user:profile')
    else:
        form = UserProfileForm(instance=request.user)
    return render(request, 'user/profile_edit.html', {'form': form})


# 密码重置视图
def password_reset_view(request):
    if request.method == 'POST':
        form = PasswordResetForm(request.POST, request=request)
        if form.is_valid():
            email = form.cleaned_data['email']
            user = CustomUser.objects.get(email=email)
            user.set_password(form.cleaned_data['new_password1'])
            user.save()
            
            # Clear the verification code from session
            if 'verification_code' in request.session:
                del request.session['verification_code']
            
            messages.success(request, '密码已重置成功，请使用新密码登录。')
            return redirect('user:login')
    else:
        form = PasswordResetForm(request=request)
    return render(request, 'user/password_reset.html', {'form': form})


# 密码重置确认视图
from django.contrib.auth.forms import SetPasswordForm
def password_reset_confirm_view(request, uidb64, token):
    try:
        uid = force_str(urlsafe_base64_decode(uidb64))
        user = CustomUser.objects.get(pk=uid)
    except (TypeError, ValueError, OverflowError, CustomUser.DoesNotExist):
        user = None

    if user is not None and default_token_generator.check_token(user, token):
        if request.method == 'POST':
            form = SetPasswordForm(user, request.POST)
            if form.is_valid():
                form.save()
                messages.success(request, '密码已重置成功，请使用新密码登录。')
                return redirect('user:login')
        else:
            form = SetPasswordForm(user)
        return render(request, 'user/password_reset_confirm.html', {'form': form, 'uidb64': uidb64, 'token': token})
    else:
        messages.error(request, '密码重置链接无效或已过期。')
        return redirect('user:password_reset')


# 验证视图
def verify_view(request):
    # 验证逻辑将在后面实现
    return render(request, 'user/verify.html')


# 第三方登录视图
def social_login_view(request, provider):
    # 第三方登录逻辑将在后面实现
    return redirect('user:login')


# 第三方登录回调视图
def social_callback_view(request, provider):
    # 第三方登录回调逻辑将在后面实现
    return redirect('user:login')


# 关注用户视图
@login_required
def follow_user(request, username):
    if request.method == 'POST':
        followed_user = get_object_or_404(CustomUser, username=username)
        follow, created = Follow.objects.get_or_create(follower=request.user, followed=followed_user)
        if not created:
            follow.delete()
        return redirect('user:profile', username=username)
    return redirect('user:profile', username=username)

# 关注列表视图
@login_required
def following_list_view(request, username):
    viewed_user = get_object_or_404(CustomUser, username=username)
    # 優化查詢：預加載關注用戶的詳細信息
    following_users = viewed_user.following.select_related('followed').all()
    return render(request, 'user/following_list.html', {'user': viewed_user, 'following_users': following_users})

# 粉丝列表视图
@login_required
def followers_list_view(request, username):
    viewed_user = get_object_or_404(CustomUser, username=username)
    # 優化查詢：預加載粉絲用戶的詳細信息
    followers_users = viewed_user.followers.select_related('follower').all()
    return render(request, 'user/followers_list.html', {'user': viewed_user, 'followers_users': followers_users})
