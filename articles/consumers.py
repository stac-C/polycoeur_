from channels.generic.websocket import AsyncJsonWebsocketConsumer


class ArticleLikesConsumer(AsyncJsonWebsocketConsumer):
    async def connect(self):
        await self.accept()
        self.subscribed = set()

    async def receive_json(self, content, **kwargs):
        command = content.get('command')
        slug = content.get('slug')
        if command == 'subscribe' and slug:
            group = f"article_{slug}"
            await self.channel_layer.group_add(group, self.channel_name)
            self.subscribed.add(group)
        elif command == 'unsubscribe' and slug:
            group = f"article_{slug}"
            await self.channel_layer.group_discard(group, self.channel_name)
            self.subscribed.discard(group)

    async def disconnect(self, code):
        for group in list(self.subscribed):
            await self.channel_layer.group_discard(group, self.channel_name)
        self.subscribed.clear()

    async def likes_update(self, event):
        # event: {'type': 'likes.update', 'slug': ..., 'likes_count': ...}
        await self.send_json({
            'type': 'likes.update',
            'slug': event.get('slug'),
            'likes_count': event.get('likes_count'),
        })
from channels.generic.websocket import AsyncWebsocketConsumer
import json

class NotificationsConsumer(AsyncWebsocketConsumer):
    async def connect(self):
        user = self.scope.get('user')
        if user and user.is_authenticated:
            self.group_name = f'user_notifications_{user.id}'
            await self.channel_layer.group_add(self.group_name, self.channel_name)
            await self.accept()
            # send initial unread count
            from django.contrib.auth import get_user_model
            from articles.models_notification import Notification
            unread = await self._get_unread_count(user.id)
            await self.send(json.dumps({'type': 'unread_count', 'unread': unread}))
        else:
            await self.close()

    async def disconnect(self, close_code):
        if hasattr(self, 'group_name'):
            await self.channel_layer.group_discard(self.group_name, self.channel_name)

    async def receive(self, text_data=None, bytes_data=None):
        # client messages not used for now
        pass

    async def notification_event(self, event):
        # event from group: forward to client
        await self.send(json.dumps(event['payload']))

    @staticmethod
    async def _get_unread_count(user_id):
        # synchronous ORM calls must be avoided; use database sync_to_async if needed
        from asgiref.sync import sync_to_async
        from articles.models_notification import Notification
        @sync_to_async
        def _count():
            return Notification.objects.filter(user_id=user_id, read=False).count()
        return await _count()
