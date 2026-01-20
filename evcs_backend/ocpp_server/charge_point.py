import logging
from ocpp.v16 import ChargePoint as BaseChargePoint
from ocpp.v16.enums import RegistrationStatus
from ocpp.routing import on
from django.utils import timezone
from ocpp_server.models import Charger, Connector, Transaction, MeterValue

class ChargePoint:
    def __init__(self, id):
        self.id = id
    # your methods here

logger = logging.getLogger("ocpp")

class ChargePointHandler(BaseChargePoint):
    """
    Custom ChargePoint class, where we define handlers for BootNotification,
    Heartbeat, StatusNotification, StartTransaction, MeterValues, StopTransaction.
    """

    @on("BootNotification")
    async def on_boot(self, charge_point_model, firmware_version, **kwargs):
        charger, created = Charger.objects.update_or_create(
            id=self.id,
            defaults={
                "model": charge_point_model,
                "firmware_version": firmware_version,
                "status": "Booted",
                "last_heartbeat": timezone.now(),
            }
        )

        return {
            "currentTime": timezone.now().isoformat(),
            "interval": 60,
            "status": RegistrationStatus.accepted
        }
    

    @on("Heartbeat")
    async def on_heartbeat(self):
        logger.info(f"[{self.id}] Heartbeat received")
        return {"currentTime": timezone.now().isoformat()}
    @on("StatusNotification")
    async def on_status(self, connector_id, error_code, status, **kwargs):
        logger.info(f"[{self.id}] StatusNotification: Conn={connector_id}, Status={status}")

        charger = Charger.objects.get(id=self.id)

        connector, _ = Connector.objects.get_or_create(
            charger=charger,
            connector_id=connector_id
        )

        connector.status = status
        connector.save()

        return {}

    @on("StartTransaction")
    async def on_start_transaction(self, connector_id, id_tag, meter_start, timestamp, **kwargs):
        charger = Charger.objects.get(id=self.id)
        connector = Connector.objects.get(charger=charger, connector_id=connector_id)

        # Create Django transaction row
        tx = Transaction.objects.create(
            charger=charger,
            connector=connector,
            transaction_id=int(timezone.now().timestamp()),  # Or better: use DB auto increment logic
            id_tag=id_tag,
            meter_start=meter_start,
            start_timestamp=timestamp
        )

        return {
            "transactionId": tx.transaction_id,
            "idTagInfo": {"status": "Accepted"}
        }


    @on("MeterValues")
    async def on_meter_values(self, connector_id, meter_value, **kwargs):
        meter_value = [{"timestamp": "...", "sampledValue": [{"value": "12345"}]}]

        latest = meter_value[0]
        value = int(latest["sampledValue"][0]["value"])

        # Find active transaction
        tx = Transaction.objects.filter(
            charger__id=self.id,
            connector__connector_id=connector_id,
            stop_timestamp__isnull=True
        ).last()

        if tx:
            MeterValue.objects.create(
                transaction=tx,
                timestamp=latest["timestamp"],
                value=value,
            )
        return {}

    @on("StopTransaction")
    async def on_stop_transaction(self, meter_stop, timestamp, transaction_id, **kwargs):
        tx = Transaction.objects.get(transaction_id=transaction_id)
        tx.meter_stop = meter_stop
        tx.stop_timestamp = timestamp

        # Calculate kWh consumed
        tx.energy_kwh = (meter_stop - tx.meter_start) / 1000.0
        tx.save()

        return {
            "idTagInfo": {"status": "Accepted"}
        }

    
    


