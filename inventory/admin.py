from django.contrib import admin
from .models import Zone, Bale, Camera, BaleMovement, AuctionTransaction

admin.site.register(Zone)
admin.site.register(Bale)
admin.site.register(Camera)
admin.site.register(BaleMovement)
admin.site.register(AuctionTransaction)