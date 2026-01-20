# import asyncio
# import websockets
# from ocpp.v16 import ChargePoint as cp
# from ocpp.v16 import call_result
# from ocpp.routing import on

# class ChargePoint(cp):

#     @on("BootNotification")
#     async def on_boot_notification(self, charge_point_model, charge_point_vendor, **kwargs):
#         print("BootNotification received")
#         return call_result.BootNotification(
#             current_time="2025-01-01T00:00:00Z",
#             interval=10,
#             status="Accepted",
#         )

# async def on_connect(websocket, path):
#     cp_id = path.strip("/")
#     print(f"Connected: {cp_id}")
#     cp_instance = ChargePoint(cp_id, websocket)
#     await cp_instance.start()

# async def main():
#     await websockets.serve(
#         on_connect,
#         "0.0.0.0",
#         9000,
#         subprotocols=["ocpp1.6"],
#     )
#     print("OCPP Server running on ws://localhost:9000")
#     await asyncio.Future()

# asyncio.run(main())


# server.py
import asyncio
import websockets
from datetime import datetime

from ocpp.routing import on
from ocpp.v16 import ChargePoint as CP
from ocpp.v16 import call_result
from ocpp.v16.enums import RegistrationStatus, AuthorizationStatus

from transactions import start_transaction, stop_transaction


class ChargePoint(CP):

    @on("BootNotification")
    async def on_boot_notification(self, charge_point_model, charge_point_vendor, **kwargs):
        print(f"🔌 Boot from {charge_point_vendor} {charge_point_model}")

        return call_result.BootNotification(
            current_time=datetime.utcnow().isoformat(),
            interval=30,
            status=RegistrationStatus.accepted,
        )

    @on("Authorize")
    async def on_authorize(self, id_tag, **kwargs):
        print(f"🔐 Authorize {id_tag}")

        return call_result.Authorize(
            id_tag_info={"status": AuthorizationStatus.accepted}
        )

    @on("StartTransaction")
    async def on_start_transaction(self, connector_id, id_tag, meter_start, timestamp, **kwargs):
        tx_id = start_transaction(
            self.id,
            connector_id,
            id_tag,
            meter_start
        )

        print(f"▶️ Transaction {tx_id} started")

        return call_result.StartTransaction(
            transaction_id=tx_id,
            id_tag_info={"status": AuthorizationStatus.accepted}
        )

    @on("StopTransaction")
    async def on_stop_transaction(self, transaction_id, meter_stop, timestamp, **kwargs):
        stop_transaction(transaction_id, meter_stop)

        print(f"⏹ Transaction {transaction_id} stopped")

        return call_result.StopTransaction(
            id_tag_info={"status": AuthorizationStatus.accepted}
        )


async def on_connect(websocket, path):
    charge_point_id = path.strip("/")
    cp = ChargePoint(charge_point_id, websocket)
    await cp.start()


async def main():
    server = await websockets.serve(
        on_connect,
        "0.0.0.0",
        9001,
        subprotocols=["ocpp1.6"],
    )
    print("⚡ OCPP 1.6 server running on ws://localhost:9000/<charge_point_id>")
    await server.wait_closed()


if __name__ == "__main__":
    asyncio.run(main())
