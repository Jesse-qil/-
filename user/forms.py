from django import forms
from django.contrib.auth.forms import UserCreationForm, UserChangeForm, AuthenticationForm
from .models import CustomUser


class CustomUserCreationForm(UserCreationForm):
    email = forms.EmailField(required=True, help_text='必填，请输入有效的邮箱地址')
    phone = forms.CharField(max_length=11, required=False, help_text='可选，请输入11位手机号')
    password1 = forms.CharField(
        label='密码',
        widget=forms.PasswordInput,
        help_text='密码必须至少包含8个字符',
        min_length=8,
        error_messages={
            'required': '请输入密码',
            'min_length': '密码太短，必须至少包含8个字符',
        }
    )
    password2 = forms.CharField(
        label='确认密码',
        widget=forms.PasswordInput,
        help_text='请再次输入密码以确认',
        min_length=8,
        error_messages={
            'required': '请确认密码',
            'min_length': '密码太短，必须至少包含8个字符',
            'password_mismatch': '两次输入的密码不匹配',
        }
    )

    class Meta:
        model = CustomUser
        fields = ('username', 'email', 'phone', 'password1', 'password2')

    def clean_phone(self):
        phone = self.cleaned_data.get('phone')
        if phone:
            import re
            phone_regex = r'^1[3-9]\d{9}$'
            if not re.match(phone_regex, phone):
                raise forms.ValidationError('请输入有效的11位手机号')
            # 检查手机号是否已被注册
            if CustomUser.objects.filter(phone=phone).exists():
                raise forms.ValidationError('该手机号已被注册')
        return phone

    def save(self, commit=True):
        user = super().save(commit=False)
        user.email = self.cleaned_data['email']
        user.phone = self.cleaned_data['phone']
        if commit:
            user.save()
        return user


class UserProfileForm(UserChangeForm):
    password = None  # 不显示密码字段
    avatar = forms.ImageField(required=False, help_text='可选，上传头像')
    bio = forms.CharField(widget=forms.Textarea, required=False, help_text='可选，个人简介')

    class Meta:
        model = CustomUser
        fields = ('username', 'email', 'phone', 'avatar', 'bio')
        widgets = {
            'bio': forms.Textarea(attrs={'rows': 4, 'placeholder': '请输入个人简介', 'class': 'form-control'}),
            'username': forms.TextInput(attrs={'placeholder': '请输入用户名', 'class': 'form-control'}),
            'email': forms.EmailInput(attrs={'placeholder': '请输入邮箱', 'class': 'form-control'}),
            'phone': forms.TextInput(attrs={'placeholder': '请输入手机号', 'class': 'form-control'}),
        }

class LoginForm(AuthenticationForm):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['username'].widget.attrs.update({'placeholder': '请输入邮箱或用户名', 'class': 'form-control'})
        self.fields['password'].widget.attrs.update({'placeholder': '请输入密码', 'class': 'form-control'})


class PasswordResetForm(forms.Form):
    email = forms.EmailField(label='邮箱', max_length=254, widget=forms.EmailInput(attrs={'class': 'form-control', 'placeholder': '请输入注册邮箱'}))
    verification_code = forms.CharField(label='验证码', max_length=6, widget=forms.TextInput(attrs={'class': 'form-control', 'placeholder': '请输入6位验证码'}))
    new_password1 = forms.CharField(
        label='新密码',
        widget=forms.PasswordInput(attrs={'class': 'form-control', 'placeholder': '请输入新密码'}),
        min_length=8,
        error_messages={'min_length': '密码太短，必须至少包含8个字符'}
    )
    new_password2 = forms.CharField(
        label='确认新密码',
        widget=forms.PasswordInput(attrs={'class': 'form-control', 'placeholder': '请再次输入新密码'}),
        min_length=8
    )

    def __init__(self, *args, **kwargs):
        self.request = kwargs.pop('request', None)
        super().__init__(*args, **kwargs)

    def clean_email(self):
        email = self.cleaned_data.get('email')
        if not CustomUser.objects.filter(email=email).exists():
            raise forms.ValidationError('该邮箱未注册')
        return email

    def clean_verification_code(self):
        from django.utils.timezone import now
        
        code = self.cleaned_data.get('verification_code')
        if not code:
            raise forms.ValidationError('请输入验证码')

        session_data = self.request.session.get('verification_code')
        if not session_data:
            raise forms.ValidationError('请先发送验证码')

        stored_email = session_data.get('email')
        stored_code = session_data.get('code')
        stored_expiry = session_data.get('expiry')

        if not stored_email or not stored_code or not stored_expiry:
            raise forms.ValidationError('验证码无效，请重新发送')

        if stored_email != self.cleaned_data.get('email'):
            raise forms.ValidationError('邮箱不匹配，请重新发送验证码')

        if now() > now().fromisoformat(stored_expiry):
            raise forms.ValidationError('验证码已过期，请重新发送')

        if code != stored_code:
            raise forms.ValidationError('验证码错误')

        return code

    def clean(self):
        cleaned_data = super().clean()
        new_password1 = cleaned_data.get('new_password1')
        new_password2 = cleaned_data.get('new_password2')

        if new_password1 and new_password2 and new_password1 != new_password2:
            self.add_error('new_password2', '两次输入的密码不匹配')

        return cleaned_data