from django.db import models
from django.contrib.auth.models import AbstractUser

class CustomUser(AbstractUser):
    ROLE_CHOICES = (
        ('user', '普通用户'),
        ('admin', '管理员'),
    
    )
    email = models.EmailField(verbose_name='邮箱', max_length=254, unique=True)
    phone = models.CharField(max_length=11, unique=True, null=True, blank=True, verbose_name='手机号')
    avatar = models.ImageField(upload_to='avatars/', default='avatars/default.svg', null=True, blank=True, verbose_name='头像')
    bio = models.TextField(max_length=500, null=True, blank=True, verbose_name='简介')
    is_verified = models.BooleanField(default=False, verbose_name='是否验证')
    verification_code = models.CharField(max_length=6, null=True, blank=True, verbose_name='验证码')
    verification_code_expiry = models.DateTimeField(null=True, blank=True, verbose_name='验证码过期时间')
    role = models.CharField(max_length=10, choices=ROLE_CHOICES, default='user', verbose_name='角色')
    wechat_openid = models.CharField(max_length=50, null=True, blank=True, verbose_name='微信OpenID')
    github_id = models.IntegerField(null=True, blank=True, verbose_name='GitHub ID')
    integral = models.IntegerField(default=0, verbose_name='积分')

    class Meta:
        verbose_name = '用户'
        verbose_name_plural = '用户'
        db_table = '用户信息'

    def save(self, *args, **kwargs):
        # 将空字符串转换为NULL，避免unique=True约束的问题
        if self.phone == '':
            self.phone = None
        super().save(*args, **kwargs)

    def __str__(self):
        return self.username


class IntegralTransaction(models.Model):
    """积分变动记录模型"""
    TRANSACTION_TYPE_CHOICES = (
        ('earn', '获得'),
        ('spend', '消耗'),
    )
    
    REASON_CHOICES = (
        ('resource_upload', '上传资源'),
        ('resource_download', '下载资源'),
        ('bounty_question_create', '发布悬赏问答'),
        ('bounty_answer_accept', '采纳回答获得悬赏'),
        ('course_purchase', '购买课程'),
        ('system_reward', '系统奖励'),
        ('system_penalty', '系统惩罚'),
    )
    
    user = models.ForeignKey(CustomUser, on_delete=models.CASCADE, related_name='integral_transactions', verbose_name='用户')
    amount = models.IntegerField(verbose_name='变动积分')
    transaction_type = models.CharField(max_length=10, choices=TRANSACTION_TYPE_CHOICES, verbose_name='交易类型')
    reason = models.CharField(max_length=50, choices=REASON_CHOICES, verbose_name='变动原因')
    related_id = models.IntegerField(null=True, blank=True, verbose_name='关联ID')
    related_model = models.CharField(max_length=50, null=True, blank=True, verbose_name='关联模型')
    create_time = models.DateTimeField(auto_now_add=True, verbose_name='创建时间')
    
    class Meta:
        verbose_name = '积分变动记录'
        verbose_name_plural = '积分变动记录'
        db_table = '积分变动记录'
        ordering = ['-create_time']
    
    def __str__(self):
        return f"{self.user.username} - {self.get_transaction_type_display()} {abs(self.amount)}积分 ({self.get_reason_display()})"



