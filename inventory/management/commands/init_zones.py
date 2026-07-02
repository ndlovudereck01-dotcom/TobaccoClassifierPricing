from django.core.management.base import BaseCommand
from inventory.models import Zone

class Command(BaseCommand):
    help = 'Creates default zones'

    def handle(self, *args, **options):
        zones = ['Auction Floor', 'Warehouse A', 'Warehouse B', 'Loading Dock']
        for z in zones:
            Zone.objects.get_or_create(name=z)
        self.stdout.write(self.style.SUCCESS('Default zones created.'))