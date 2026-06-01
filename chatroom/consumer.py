
import json
from channels.generic.websocket import AsyncWebsocketConsumer
from channels.db import database_sync_to_async
from django.core.exceptions import ValidationError
from .models import Message, Reaction

active_rooms = {}

class ChatConsumer(AsyncWebsocketConsumer):

    async def connect(self):

        self.room_id = self.scope['url_route']['kwargs']['room_id']

        self.room_group_name = f'chat_{self.room_id}'

        self.user = self.scope['user']

        if self.user.is_anonymous:
            await self.close()
            return

        await self.channel_layer.group_add(
            self.room_group_name,
            self.channel_name
        )

        if self.room_id not in active_rooms:
            active_rooms[self.room_id] = set()

        active_rooms[self.room_id].add(self.user.username)

        await self.accept()

        await self.channel_layer.group_send(self.room_group_name,
            {
                'type': 'user_joined',
                'username': self.user.username,
                'active_users': list(active_rooms[self.room_id])
            }
        )

    async def disconnect(self, close_code):

        await self.channel_layer.group_discard(self.room_group_name, self.channel_name)

        
        if self.room_id in active_rooms:
            active_rooms[self.room_id].discard(self.user.username)

        active_users = list(active_rooms.get(self.room_id, []))
        if not active_rooms.get(self.room_id):
            active_rooms.pop(self.room_id,None)

        await self.channel_layer.group_send(
            self.room_group_name,
            {
                'type': 'user_left',
                'username': self.user.username,
                'active_users': active_users
            }
        )

    async def receive(self, text_data):

        data = json.loads(text_data)

        event_type = data.get('type')

        handlers = {
            'chat_message': self.handle_chat_message,
            'reaction': self.handle_reaction,
        }

        handler = handlers.get(event_type)

        if not handler:
            return
        await handler(data)

    async def handle_chat_message(self, data):

        message = data.get('message')

        if not isinstance(message, str):
            return

        message = message.strip()

        if not message:
            return

        if len(message) > 5000:
            return

        saved_message = await self.create_message(message)

        await self.channel_layer.group_send(
            self.room_group_name,
            {
                'type': 'chat_message',
                'message': saved_message.content,
                'username': self.user.username,
                'message_id': str(saved_message.id),
                'createdat': saved_message.createdat.isoformat(),
            }
        )

    async def chat_message(self, event):

        await self.send(
            text_data=json.dumps(
                {
                    'type': 'chat_message',
                    'message_id': event.get('message_id'),
                    'message': event['message'],
                    'username': event['username'],
                    'createdat': event.get('createdat'),
                }
            )
        )

    async def handle_reaction(self, data):

        message_id = data.get('message_id')

        reaction = data.get('emoji')

        if not message_id or not reaction:
            return

        await self.create_reaction(
            message_id,
            reaction
        )

        await self.channel_layer.group_send(
            self.room_group_name,
            {
                'type': 'reaction',
                'message_id': message_id,
                'username': self.user.username,
                'reaction': reaction,
            }
        )

    async def reaction(self, event):

        await self.send(
            text_data=json.dumps(
                {
                    'type': 'reaction',
                    'message_id': event['message_id'],
                    'username': event['username'],
                    'reaction': event['reaction'],
                }
            )
        )

    async def user_joined(self, event):

        await self.send(
            text_data=json.dumps(
                {
                    'type': 'user_joined',
                    'username': event['username'],
                    'active_users': event['active_users']
                }
            )
        )

    async def user_left(self, event):

        await self.send(
            text_data=json.dumps(
                {
                    'type': 'user_left',
                    'username': event['username'],
                    'active_users': event['active_users']
                }
            )
        )

    @database_sync_to_async
    def create_message(self, message):

        return Message.objects.create(
            room_id=self.room_id,
            sender=self.user,
            content=message
        )

    @database_sync_to_async
    def create_reaction(self, message_id, reaction):
        if not reaction or not isinstance(reaction, str):
            return None
        try:
            message = Message.objects.get(id=message_id)
        except (Message.DoesNotExist, ValidationError):
             return None
        return Reaction.objects.create(
            message=message,
            user=self.user,
            emoji=reaction
        )


