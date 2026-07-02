import json
from channels.generic.websocket import AsyncWebsocketConsumer
from channels.db import database_sync_to_async
from .models import Bale, Zone

class InventoryConsumer(AsyncWebsocketConsumer):
    async def connect(self):
        await self.channel_layer.group_add("inventory", self.channel_name)
        await self.accept()
        # Send current state
        counts = await self.get_inventory_counts()
        await self.send(text_data=json.dumps(counts))

    async def disconnect(self, close_code):
        await self.channel_layer.group_discard("inventory", self.channel_name)

    async def inventory_update(self, event):
        # Forward data to client
        await self.send(text_data=json.dumps(event['data']))

    @database_sync_to_async
    def get_inventory_counts(self):
        counts = {}
        for zone in Zone.objects.all():
            counts[zone.name] = Bale.objects.filter(current_zone=zone).count()
        return counts