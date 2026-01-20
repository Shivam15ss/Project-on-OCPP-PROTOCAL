from django.shortcuts import render
from rest_framework import viewsets

from .models import Charger, Connector, Transaction, MeterValue
from .serializers import (
    ChargerSerializer, ConnectorSerializer,
    Transactionserializer, MeterValueSerializer
)
from rest_framework.response import Response
from rest_framework.decorators import api_view

# django view
from ocpp.v16 import call

async def start_charging(cp):
    await cp.call(
        call.RemoteStartTransaction(
            id_tag="ABC123",
            connector_id=1
        )
    )


@api_view(["GET"])
def transaction_meter_values(request, transaction_id):
    values = MeterValue.objects.filter(transaction__transaction_id=transaction_id)
    serializer = MeterValueSerializer(values, many=True)
    return Response(serializer.data)

def lobby(request):
    return render(request, "lobby.html")

class ChargerViewSet(viewsets.ReadOnlyModelViewSet):
    queryset = Charger.objects.all()
    serializer_class = ChargerSerializer

class ConnectorViewSet(viewsets.ReadOnlyModelViewSet):
    queryset = Connector.objects.all()
    serializer_class = ConnectorSerializer

class TransactionViewSet(viewsets.ReadOnlyModelViewSet):
    queryset = Transaction.objects.all().order_by("-start_timestamp")
    serializer_class = Transactionserializer

class MeterValueViewSet(viewsets.ReadOnlyModelViewSet):
    queryset = MeterValue.objects.all()
    serializer_class = MeterValueSerializer

def dashboard(request):
    chargers = Charger.objects.all()
    transactions = Transaction.objects.all().order_by("-start_timestamp")[:10]
    context = {
        "chargers": chargers,
        "transactions": transactions,
    }
    return render(request, "dashboard.html", context)

def charger_detail(request, charger_id):
    charger = Charger.objects.get(id=charger_id)
    connectors = Connector.objects.filter(charger=charger)
    transactions = Transaction.objects.filter(charger=charger).order_by("-start_timestamp")[:10]
    context = {
        "charger": charger,
        "connectors": connectors,
        "transactions": transactions,
    }
    return render(request, "charger_detail.html", context)

def connector_detail(request, charger_id, connector_id):
    connector = Connector.objects.get(charger__id=charger_id, connector_id=connector_id)
    transactions = Transaction.objects.filter(connector=connector).order_by("-start_timestamp")[:10]
    context = {
        "connector": connector,
        "transactions": transactions,
    }
    return render(request, "connector_detail.html", context)

def transaction_detail(request, transaction_id):
    transaction = Transaction.objects.get(transaction_id=transaction_id)
    meter_values = MeterValue.objects.filter(transaction=transaction).order_by("timestamp")
    context = {
        "transaction": transaction,
        "meter_values": meter_values,
    }
    return render(request, "transaction_detail.html", context)

def about(request):
    return render(request, "about.html")

