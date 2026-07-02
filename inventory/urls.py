from django.urls import path
from . import views

urlpatterns = [
    path('auction-sale/', views.auction_sale, name='auction-sale'),
    path('zones/', views.ZoneListView.as_view(), name='zone-list'),
    path('bales/', views.BaleListView.as_view(), name='bale-list'),
    path('movements/', views.BaleMovementListView.as_view(), name='movement-list'),
]