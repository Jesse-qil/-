from django.contrib.auth.backends import ModelBackend
from django.contrib.auth import get_user_model
from django.db.models import Q

class EmailUsernameBackend(ModelBackend):
    """支持邮箱或用户名登录的认证后端"""
    def authenticate(self, request, username=None, password=None, **kwargs):
        UserModel = get_user_model()
        try:
            # 同时支持邮箱和用户名登录
            user = UserModel.objects.get(Q(username=username) | Q(email=username))
        except UserModel.DoesNotExist:
            return None
        except UserModel.MultipleObjectsReturned:
            # 如果有多个邮箱相同的用户（不应该发生），返回第一个
            user = UserModel.objects.filter(Q(username=username) | Q(email=username)).first()
        
        if user.check_password(password):
            return user
        return None