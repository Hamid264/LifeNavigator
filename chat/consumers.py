import json
from channels.generic.websocket import AsyncWebsocketConsumer
from channels.db import database_sync_to_async
from django.core.exceptions import ObjectDoesNotExist
from .models import Message, Conversation


class ChatConsumer(AsyncWebsocketConsumer):

    async def connect(self):
        self.room_id = self.scope['url_route']['kwargs']['room_id']
        self.room_group_name = f'chat_{self.room_id}'
        self.user = self.scope["user"]

        # ❌ Reject unauthenticated users
        if not self.user.is_authenticated:
            await self.close()
            return

        # ❌ Conversation does not exist
        try:
            self.conversation = await self.get_conversation(self.room_id)
        except ObjectDoesNotExist:
            await self.close()
            return

        # 🔐 SECURITY: only participants allowed
        is_member = await self.is_user_member(self.conversation, self.user)
        if not is_member:
            await self.close()
            return

        # ✅ Join room group
        await self.channel_layer.group_add(
            self.room_group_name,
            self.channel_name
        )
        await self.accept()

    async def disconnect(self, close_code):
        await self.channel_layer.group_discard(
            self.room_group_name,
            self.channel_name
        )

    async def receive(self, text_data=None, bytes_data=None):
        """
        Handles messages sent via WebSocket.
        Supports text + image URLs (image sending handled via HTTP POST).
        """
        if not self.user.is_authenticated:
            return

        data = json.loads(text_data)
        message_text = data.get('message', '').strip()
        image_url = data.get('image', None)  # optional

        if not message_text and not image_url:
            return  # ignore empty messages

        # Save the message in DB
        msg = await self.save_message(
            self.conversation,
            self.user,
            message_text,
            image_url
        )

        # Broadcast message to room
        await self.channel_layer.group_send(
            self.room_group_name,
            {
                'type': 'chat_message',
                'id': msg.id,
                'sender': self.user.username,
                'message': msg.content,
                'image': msg.image.url if msg.image else None,
                'timestamp': msg.timestamp.strftime("%b %d, %H:%M"),
                'is_seen': msg.is_seen,
            }
        )

    async def chat_message(self, event):
        """
        Receives message broadcast from group and sends to WebSocket.
        """
        await self.send(text_data=json.dumps(event))

    # -------- DB helpers --------

    @database_sync_to_async
    def get_conversation(self, room_id):
        return Conversation.objects.get(id=room_id)

    @database_sync_to_async
    def is_user_member(self, conversation, user):
        return conversation.participants.filter(id=user.id).exists()

    @database_sync_to_async
    def save_message(self, conversation, sender, content, image_url=None):
        """
        Save message to DB.
        image_url is optional (for uploaded images via HTTP POST).
        """
        return Message.objects.create(
            conversation=conversation,
            sender=sender,
            content=content,
            image=image_url  # assumes image field in model
        )