# import os
# from channels.routing import ProtocolTypeRouter, URLRouter
# from channels.auth import AuthMiddlewareStack
# from django.core.asgi import get_asgi_application
# import evcs_backend.routing

# os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'evcs_backend.settings')

# application = ProtocolTypeRouter({
#     "http": get_asgi_application(),

#     "websocket": AuthMiddlewareStack(
#         URLRouter(
#             evcs_backend.routing.websocket_urlpatterns
#         )
#     ),
# })

import os
from channels.routing import ProtocolTypeRouter, URLRouter
from django.core.asgi import get_asgi_application
from channels.auth import AuthMiddlewareStack
import ocpp_server.routing

os.environ.setdefault("DJANGO_SETTINGS_MODULE", "evcs_backend.settings")

application = ProtocolTypeRouter({
    "http": get_asgi_application(),
    "websocket": AuthMiddlewareStack(
        URLRouter(
            ocpp_server.routing.websocket_urlpatterns
        )
    ),
})
