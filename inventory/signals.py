from django.db.models.signals import post_save
from django.dispatch import receiver
from asgiref.sync import async_to_sync
from channels.layers import get_channel_layer
from .models import BaleMovement, Bale, AuctionTransaction, Zone

@receiver(post_save, sender=BaleMovement)
def handle_bale_movement(sender, instance, created, **kwargs):
    if not created:
        return  # only on new movements

    # 1. Update bale's current_zone
    bale = instance.bale
    bale.current_zone = instance.to_zone
    bale.save(update_fields=['current_zone'])

    # 2. Link to latest unsold auction transaction if bale is sold
    if bale.status == 'sold' and instance.linked_transaction is None:
        latest_trans = AuctionTransaction.objects.filter(
            bale=bale, balemovement__isnull=True
        ).order_by('-sold_at').first()
        if latest_trans:
            instance.linked_transaction = latest_trans
            instance.save(update_fields=['linked_transaction'])

    # 3. Broadcast updated inventory counts to all WebSocket clients
    channel_layer = get_channel_layer()
    counts = {}
    for zone in Zone.objects.all():
        counts[zone.name] = Bale.objects.filter(current_zone=zone).count()

    async_to_sync(channel_layer.group_send)(
        "inventory",
        {
            "type": "inventory.update",
            "data": counts
        }
    )