# transactions.py
from datetime import datetime

transactions = {}

def start_transaction(charge_point_id, connector_id, id_tag, meter_start):
    tx_id = len(transactions) + 1
    transactions[tx_id] = {
        "charge_point_id": charge_point_id,
        "connector_id": connector_id,
        "id_tag": id_tag,
        "meter_start": meter_start,
        "meter_stop": None,
        "start_time": datetime.utcnow(),
        "stop_time": None,
        "energy": None,
    }
    return tx_id


def stop_transaction(tx_id, meter_stop):
    tx = transactions.get(tx_id)
    if tx:
        tx["meter_stop"] = meter_stop
        tx["stop_time"] = datetime.utcnow()
        tx["energy"] = meter_stop - tx["meter_start"]
