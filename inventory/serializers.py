from rest_framework import serializers
from .models import Bale, Zone, BaleMovement, AuctionTransaction

class ZoneSerializer(serializers.ModelSerializer):
    class Meta:
        model = Zone
        fields = '__all__'

class BaleSerializer(serializers.ModelSerializer):
    current_zone_name = serializers.CharField(source='current_zone.name', read_only=True)

    class Meta:
        model = Bale
        fields = ['id', 'bale_id', 'grade', 'weight', 'status', 'current_zone', 'current_zone_name']

class BaleMovementSerializer(serializers.ModelSerializer):
    bale_id = serializers.CharField(source='bale.bale_id', read_only=True)
    to_zone_name = serializers.CharField(source='to_zone.name', read_only=True)
    from_zone_name = serializers.CharField(source='from_zone.name', read_only=True)

    class Meta:
        model = BaleMovement
        fields = '__all__'

class AuctionTransactionSerializer(serializers.ModelSerializer):
    bale_id = serializers.CharField(source='bale.bale_id', read_only=True)

    class Meta:
        model = AuctionTransaction
        fields = ['id', 'bale', 'bale_id', 'buyer', 'lot_number', 'price', 'sold_at']