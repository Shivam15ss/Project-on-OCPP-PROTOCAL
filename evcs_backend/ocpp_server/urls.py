from django.urls import path
from django.urls import path, include
from rest_framework.routers import DefaultRouter
from .views import (
    ChargerViewSet,
    ConnectorViewSet,
    MeterValueViewSet,
    TransactionViewSet,
    transaction_meter_values,
)

router = DefaultRouter()
router.register(r'chargers', ChargerViewSet)
router.register(r'connectors', ConnectorViewSet)
router.register(r'transactions', TransactionViewSet)
router.register(r'meter-values', MeterValueViewSet )


urlpatterns = [
    path("", include(router.urls)),
    path("transactions/<int:transaction_id>/meter-values/", transaction_meter_values),
 
]
