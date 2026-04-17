import json
from channels.generic.websocket import AsyncWebsocketConsumer


class ChatConsumer(AsyncWebsocketConsumer):

    async def connect(self):
        self.room_name = self.scope['url_route']['kwargs']['room_name']
        self.room_group_name = f'chat_{self.room_name}'

        print("User connected to room:", self.room_group_name)

        await self.channel_layer.group_add(
            self.room_group_name,
            self.channel_name
        )

        await self.accept()

    async def disconnect(self, close_code):
        print("User disconnected from room:", self.room_group_name)

        await self.channel_layer.group_discard(
            self.room_group_name,
            self.channel_name
        )

    async def receive(self, text_data):
        data = json.loads(text_data)

        print("Received data:", data)

        if data.get('type') in ['chat', 'call_request', 'offer', 'answer', 'ice_candidate']:

            await self.channel_layer.group_send(
                self.room_group_name,
                {
                    'type': 'forward_message',
                    'data': data
                }
            )

    async def forward_message(self, event):
        print("Sending to group:", event['data'])

        await self.send(text_data=json.dumps(event['data']))