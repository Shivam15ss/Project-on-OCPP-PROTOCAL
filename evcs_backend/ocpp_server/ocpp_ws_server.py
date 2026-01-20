import asyncio
import websockets
import json
from ocpp.v16 import ChargePoint as CP
# from ocpp_server.models import ChargePoint
from ocpp.v16.enums import RegistrationStatus
from ocpp.routing import on

from channels.layers import get_channel_layer
from asgiref.sync import async_to_sync

import django
import os
from django.utils import timezone


def push_to_dashboard(data):
    channel_layer = get_channel_layer()
    async_to_sync(channel_layer.group_send)(
        "dashboard",
        {
            "type": "send_dashboard",
            "data": data
        }
    )


class ChargePoint(CP):

    @on("BootNotification")
    async def on_boot_notification(self, charge_point_vendor, charge_point_model, **kwargs):
        print("🔌 BootNotification from charger")

        push_to_dashboard({
            "event": "BootNotification",
            "vendor": charge_point_vendor,
            "model": charge_point_model
        })

        return {
            "status": RegistrationStatus.accepted,
            "interval": 10,
            "currentTime": "2025-01-01T00:00:00Z"
        }

    @on("StartTransaction")
    async def on_start_transaction(self, connector_id, id_tag, meter_start, **kwargs):
        print("▶ StartTransaction")

        push_to_dashboard({
            "event": "StartTransaction",
            "connector": connector_id,
            "meter_start": meter_start
        })

        return {
            "transactionId": 1,
            "idTagInfo": {"status": "Accepted"}
        }

    @on("MeterValues")
    async def on_meter_values(self, connector_id, meter_value, **kwargs):
        value = meter_value[0]["sampledValue"][0]["value"]

        push_to_dashboard({
            "event": "MeterValues",
            "value": value
        })

    @on("StopTransaction")
    async def on_stop_transaction(self, meter_stop, **kwargs):
        print("⏹ StopTransaction")

        push_to_dashboard({
            "event": "StopTransaction",
            "meter_stop": meter_stop
        })

        return {"idTagInfo": {"status": "Accepted"}}


async def on_connect(websocket):
    cp_id = websocket.path.strip("/")
    print(f"⚡ Charger connected: {cp_id}")

    cp = ChargePoint(cp_id, websocket)
    await cp.start()


async def main():
    server = await websockets.serve(
        on_connect,
        "0.0.0.0",
        8001,
        subprotocols=["ocpp1.6"]
    )

    print("🚀 OCPP Server running on ws://0.0.0.0:8001")
    await server.wait_closed()


if __name__ == "__main__":
    asyncio.run(main())

os.environ.setdefault("DJANGO_SETTINGS_MODULE", "evcs_backend.settings")
django.setup()


# import os
# import django
# import asyncio
# import websockets
# from ocpp.v16 import ChargePoint as CP
# from ocpp.v16.enums import RegistrationStatus
# from ocpp.routing import on
# from channels.layers import get_channel_layer
# from asgiref.sync import async_to_sync

# os.environ.setdefault("DJANGO_SETTINGS_MODULE", "evcs_backend.settings")
# django.setup()

# def push_to_dashboard(data):
#     channel_layer = get_channel_layer()
#     async_to_sync(channel_layer.group_send)(
#         "dashboard",
#         {
#             "type": "send_dashboard",
#             "data": data
#         }
#     )

# class ChargePoint(CP):
#     @on("BootNotification")
#     async def on_boot_notification(self, charge_point_vendor, charge_point_model, **kwargs):
#         push_to_dashboard({
#             "event": "BootNotification",
#             "vendor": charge_point_vendor,
#             "model": charge_point_model
#         })
#         return {
#             "status": RegistrationStatus.accepted,
#             "interval": 10,
#             "currentTime": "2025-01-01T00:00:00Z"
#         }

#     # other handlers unchanged...

# async def on_connect(websocket):
#     cp_id = websocket.path.strip("/")
#     cp = ChargePoint(cp_id, websocket)
#     await cp.start()

# async def main():
#     server = await websockets.serve(
#         on_connect,
#         "0.0.0.0",
#         8001,
#         subprotocols=["ocpp1.6"]
#     )
#     print(" OCPP Server running on ws://0.0.0.0:8001")
#     await server.wait_closed()

# if __name__ == "__main__":
#     asyncio.run(main())


            # important event #

# const websocket = require('ws');

# const serverAddress = "ws://127.0.0.1:5000";

# const ws = new WebSocket (serverAddress)