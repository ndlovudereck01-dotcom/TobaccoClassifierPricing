import os
import django

# This must be set BEFORE django.setup()
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'tobacco_floor_management.settings')

# Initialise Django – loads apps, models, etc.
django.setup()

# Now it’s safe to import routing, consumers, models etc.
from channels.routing import ProtocolTypeRouter, URLRouter
from channels.auth import AuthMiddlewareStack
from inventory.routing import websocket_urlpatterns
from django.core.asgi import get_asgi_application

application = ProtocolTypeRouter({
    "http": get_asgi_application(),
    "websocket": AuthMiddlewareStack(
        URLRouter(websocket_urlpatterns)
    ),
})