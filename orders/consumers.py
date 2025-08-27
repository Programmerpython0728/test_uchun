import json
from channels.generic.websocket import AsyncWebsocketConsumer



class OrderConsumer(AsyncWebsocketConsumer):
    async def connect(self):
        self.user = self.scope["user"]

        if self.user.is_authenticated:
            # Foydalanuvchi turiga qarab guruh nomini yaratamiz
            if self.user.role == 'worker':
                self.group_name = 'worker_group'
            elif self.user.role == 'admin':
                self.group_name = 'admin_group'
            else:
                self.group_name = f'user_{self.user.id}'

            await self.channel_layer.group_add(
                self.group_name,
                self.channel_name
            )
            await self.accept()
        else:
            # Autentifikatsiyadan o'tmagan foydalanuvchini ulanishini rad etish
            await self.close()

    async def disconnect(self, close_code):
        if self.user.is_authenticated:
            await self.channel_layer.group_discard(
                self.group_name,
                self.channel_name
            )

    # Yangi buyurtma haqida xabar yuborish
    async def new_order_notification(self, event):
        message = event['message']
        await self.send(text_data=json.dumps({
            'type': 'new_order',
            'order': message
        }))

    # To'lov tasdiqlanganligi haqida xabar yuborish
    async def payment_confirmation(self, event):
        message = event['message']
        await self.send(text_data=json.dumps({
            'type': 'payment_confirmation',
            'order': message
        }))

    # Adminlarga umumiy yangilanishlar haqida xabar yuborish
    async def admin_notification(self, event):
        message = event['message']
        await self.send(text_data=json.dumps({
            'type': 'admin_update',
            'order': message
        }))