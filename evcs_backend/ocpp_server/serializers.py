from rest_framework import serializers
from .models import Charger, Connector, Transaction, MeterValue

class ChargerSerializer(serializers.HyperlinkedModelSerializer):
    class Meta:
        model = Charger
        fields = "__all__"

class ConnectorSerializer(serializers.HyperlinkedModelSerializer):
    class Meta:
        model = Connector
        fields = "__all__"

class Transactionserializer(serializers.HyperlinkedModelSerializer):
    class Meta:
        model = Transaction
        fields = "__all__"

class MeterValueSerializer(serializers.HyperlinkedModelSerializer):
    class Meta:
        model = MeterValue
        fields = "__all__"