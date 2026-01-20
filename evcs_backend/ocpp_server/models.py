from django.db import models
from django.utils import timezone
import random


class Charger(models.Model):
    id = models.CharField(primary_key=True, max_length=50)
    model = models.CharField(max_length=100, blank=True, null=True)
    firmware_version = models.CharField(max_length=100, blank=True, null=True)
    status = models.CharField(max_length=50, default="Unknown")
    last_heartbeat = models.DateTimeField(blank=True, null=True)
    created_at = models.DateTimeField(auto_now_add=True)

    def start_transaction(self, connector, id_tag):
        tx = Transaction.objects.create(
            charger=self,
            connector=connector,
            transaction_id=random.randint(1000, 9999),
            id_tag=id_tag,
            meter_start=0,
            start_timestamp=timezone.now()
        )

        return tx


class Connector(models.Model):
    charger = models.ForeignKey(Charger, on_delete=models.CASCADE)
    connector_id = models.IntegerField()
    status = models.CharField(max_length=50, default="Available")

    class Meta:
        unique_together = ("charger", "connector_id")

    def __str__(self):
        return f"{self.charger_id}-C{self.connector_id}"


class Transaction(models.Model):
    charger = models.ForeignKey(Charger, on_delete=models.CASCADE)
    connector = models.ForeignKey(Connector, on_delete=models.CASCADE)

    transaction_id = models.IntegerField()
    id_tag = models.CharField(max_length=50)

    meter_start = models.IntegerField()
    meter_stop = models.IntegerField(blank=True, null=True)

    start_timestamp = models.DateTimeField()
    stop_timestamp = models.DateTimeField(blank=True, null=True)

    energy_kwh = models.FloatField(blank=True, null=True)
    
    def price(self):
        tariff = 12  
        return (self.energy_kwh or 0) * tariff


    def __str__(self):
        return f"Transaction {self.transaction_id}"


class MeterValue(models.Model):
    transaction = models.ForeignKey(Transaction, on_delete=models.CASCADE)
    timestamp = models.DateTimeField()
    value = models.IntegerField()

    def __str__(self):
        return f"{self.transaction.transaction_id} - {self.value}"

