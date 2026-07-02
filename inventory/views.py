from rest_framework.decorators import api_view
from rest_framework.response import Response
from rest_framework import generics
from .models import Bale, AuctionTransaction, Zone, BaleMovement
from .serializers import BaleSerializer, ZoneSerializer, BaleMovementSerializer, AuctionTransactionSerializer
from django.shortcuts import render

def dashboard(request):
    return render(request, 'dashboard.html')

@api_view(['POST'])
def auction_sale(request):
    bale_id = request.data.get('bale_id')
    buyer = request.data.get('buyer')
    lot_number = request.data.get('lot_number')
    price = request.data.get('price')

    if not all([bale_id, buyer, lot_number, price]):
        return Response({'error': 'Missing fields'}, status=400)

    try:
        bale = Bale.objects.get(bale_id=bale_id)
    except Bale.DoesNotExist:
        return Response({'error': 'Bale not found'}, status=404)

    bale.status = 'sold'
    bale.save(update_fields=['status'])
    trans = AuctionTransaction.objects.create(
        bale=bale,
        buyer=buyer,
        lot_number=lot_number,
        price=price
    )
    return Response({'status': 'ok', 'transaction_id': trans.id})

class ZoneListView(generics.ListAPIView):
    queryset = Zone.objects.all()
    serializer_class = ZoneSerializer

class BaleListView(generics.ListAPIView):
    queryset = Bale.objects.all()
    serializer_class = BaleSerializer

class BaleMovementListView(generics.ListAPIView):
    queryset = BaleMovement.objects.all().order_by('-detected_at')
    serializer_class = BaleMovementSerializer

class AuctionTransactionListView(generics.ListAPIView):
    queryset = AuctionTransaction.objects.all().order_by('-sold_at')[:50]
    serializer_class = AuctionTransactionSerializer