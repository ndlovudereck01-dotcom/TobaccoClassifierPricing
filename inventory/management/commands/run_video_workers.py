from django.core.management.base import BaseCommand
from inventory.models import Camera
from inventory.video.camera_worker import process_camera
import multiprocessing

class Command(BaseCommand):
    help = 'Starts video processing workers for each active camera'

    def handle(self, *args, **options):
        cameras = Camera.objects.filter(active=True)
        if not cameras.exists():
            self.stdout.write(self.style.WARNING('No active cameras found.'))
            return

        processes = []
        for cam in cameras:
            p = multiprocessing.Process(target=process_camera, args=(cam.id,))
            p.start()
            processes.append(p)
            self.stdout.write(f'Started worker for camera {cam.name}')

        for p in processes:
            p.join()