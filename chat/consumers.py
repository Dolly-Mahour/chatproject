import json
from channels.generic.websocket import AsyncWebsocketConsumer


class ChatConsumer(AsyncWebsocketConsumer):

    rooms = {}

    async def connect(self):
        self.room_name = self.scope['url_route']['kwargs']['room_name']
        self.room_group_name = f'chat_{self.room_name}'

        # Create room if not exists
        if self.room_group_name not in ChatConsumer.rooms:
            ChatConsumer.rooms[self.room_group_name] = []

        # Restrict to 2 users
        if len(ChatConsumer.rooms[self.room_group_name]) >= 2:
            print("❌ Room full")
            await self.close()
            return

        # Add user
        ChatConsumer.rooms[self.room_group_name].append(self.channel_name)

        print("✅ User connected:", self.channel_name)
        print("Users in room:", len(ChatConsumer.rooms[self.room_group_name]))

        await self.channel_layer.group_add(
            self.room_group_name,
            self.channel_name
        )

        await self.accept()

    async def disconnect(self, close_code):

        if self.room_group_name in ChatConsumer.rooms:
            if self.channel_name in ChatConsumer.rooms[self.room_group_name]:
                ChatConsumer.rooms[self.room_group_name].remove(self.channel_name)

            # Remove empty room
            if len(ChatConsumer.rooms[self.room_group_name]) == 0:
                del ChatConsumer.rooms[self.room_group_name]

        print("❌ User disconnected")

        await self.channel_layer.group_discard(
            self.room_group_name,
            self.channel_name
        )

    async def receive(self, text_data):
        data = json.loads(text_data)

        print("📩 Received:", data)

        await self.channel_layer.group_send(
            self.room_group_name,
            {
                'type': 'forward_message',
                'data': data
            }
        )

    async def forward_message(self, event):

        await self.send(text_data=json.dumps(event['data']))