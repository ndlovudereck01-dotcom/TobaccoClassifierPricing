from django.db import models

class Zone(models.Model):
    name = models.CharField(max_length=100, unique=True)

    def __str__(self):
        return self.name

class Bale(models.Model):
    bale_id = models.CharField(max_length=50, unique=True)
    grade = models.CharField(max_length=20, blank=True)
    weight = models.FloatField(null=True, blank=True)
    status = models.CharField(max_length=20, default='available')  # available, sold, moved
    current_zone = models.ForeignKey(Zone, null=True, blank=True, on_delete=models.SET_NULL)

    def __str__(self):
        return self.bale_id

class AuctionTransaction(models.Model):
    bale = models.ForeignKey(Bale, on_delete=models.CASCADE)
    buyer = models.CharField(max_length=100)
    lot_number = models.IntegerField()
    price = models.DecimalField(max_digits=10, decimal_places=2)
    sold_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"Lot {self.lot_number} - {self.bale.bale_id}"

class Camera(models.Model):
    name = models.CharField(max_length=100)
    rtsp_url = models.URLField()
    zone = models.ForeignKey(Zone, on_delete=models.CASCADE)
    active = models.BooleanField(default=True)

    def __str__(self):
        return self.name

class BaleMovement(models.Model):
    bale = models.ForeignKey(Bale, on_delete=models.CASCADE)
    camera = models.ForeignKey(Camera, null=True, blank=True, on_delete=models.SET_NULL)
    from_zone = models.ForeignKey(Zone, null=True, blank=True, related_name='departures', on_delete=models.SET_NULL)
    to_zone = models.ForeignKey(Zone, related_name='arrivals', on_delete=models.CASCADE)
    detected_at = models.DateTimeField(auto_now_add=True)
    ocr_text = models.CharField(max_length=200, blank=True)
    confidence = models.FloatField(default=0.0)
    human_track_id = models.IntegerField(null=True, blank=True)
    linked_transaction = models.ForeignKey(AuctionTransaction, null=True, blank=True, on_delete=models.SET_NULL)

    class Meta:
        indexes = [
            models.Index(fields=['detected_at']),
            models.Index(fields=['bale']),
        ]

    def __str__(self):
        return f"{self.bale.bale_id} to {self.to_zone} at {self.detected_at}"