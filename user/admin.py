from django.contrib import admin
from user.models import CustomUser, IntegralTransaction

# 注册用户模型
admin.site.register(CustomUser)

# 注册积分变动记录模型
admin.site.register(IntegralTransaction)
