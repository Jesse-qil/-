import json
from channels.generic.websocket import AsyncWebsocketConsumer
from channels.db import database_sync_to_async
from django.contrib.auth.models import User

class NotificationConsumer(AsyncWebsocketConsumer):
    async def connect(self):
        # 获取当前用户
        self.user = self.scope['user']
        if not self.user.is_authenticated:
            # 未认证用户拒绝连接
            await self.close()
        else:
            # 创建用户专属的通知组
            self.group_name = f'user_{self.user.id}'
            
            # 加入该组
            await self.channel_layer.group_add(
                self.group_name,
                self.channel_name
            )
            
            await self.accept()
    
    async def disconnect(self, close_code):
        # 离开通知组
        await self.channel_layer.group_discard(
            self.group_name,
            self.channel_name
        )
    
    async def receive(self, text_data):
        # 接收来自客户端的消息（如果需要）
        text_data_json = json.loads(text_data)
        message = text_data_json['message']
        
        # 可以在这里处理客户端消息
        await self.send(text_data=json.dumps({
            'message': f'You said: {message}'
        }))
    
    async def send_notification(self, event):
        # 发送通知给客户端
        notification = event['notification']
        message = event['message']
        
        # 向客户端发送WebSocket消息
        await self.send(text_data=json.dumps({
            'type': 'notification',
            'notification': notification,
            'message': message
        }))