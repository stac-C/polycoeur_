"""
ASGI config for polycoeur project.

It exposes the ASGI callable as a module-level variable named ``application``.

For more information on this file, see
https://docs.djangoproject.com/en/5.2/howto/deployment/asgi/
"""

import os

import os

from django.core.asgi import get_asgi_application

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'polycoeur.settings')

# Prefer Channels if available for websocket support; otherwise fall back to standard ASGI app
try:
	from channels.routing import ProtocolTypeRouter, URLRouter
	from channels.auth import AuthMiddlewareStack
	import articles.routing as articles_routing
	django_asgi_app = get_asgi_application()
	application = ProtocolTypeRouter({
		'http': django_asgi_app,
		'websocket': AuthMiddlewareStack(
			URLRouter(
				articles_routing.websocket_urlpatterns
			)
		),
	})
except Exception:
	# Channels not installed / routing not available: use default ASGI app
	application = get_asgi_application()
