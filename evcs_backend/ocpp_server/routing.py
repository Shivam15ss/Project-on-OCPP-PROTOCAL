# evcs_backend/routing.py
from django.urls import re_path
from ocpp_server.consumers import DashboardConsumer

websocket_urlpatterns = [
    re_path(r"^ws/dashboard/$", DashboardConsumer.as_asgi()),
]
