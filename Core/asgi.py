import os

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'Core.settings')

import django
django.setup()
from django.core.asgi import get_asgi_application

from channels.routing import ProtocolTypeRouter, URLRouter

from chatroom.middleware import JWTAuthMiddleware
from chatroom.routing import websocket_urlpatterns


django_asgi_app = get_asgi_application()
application = ProtocolTypeRouter({
    "http": django_asgi_app,
    "websocket": JWTAuthMiddleware(URLRouter(websocket_urlpatterns)),})
