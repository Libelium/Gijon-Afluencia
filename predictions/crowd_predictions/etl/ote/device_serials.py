"""
The hardware serial of each LIDAR, as fiware-manager stores it from the ?SN= the sensor
sends: <OTE_DEVICES_PREFIX>/<device_id>.json -> {"serialNumberHW": "..."}.
"""

import json
import logging
import os
import tempfile

from crowd_predictions.config import settings

logger = logging.getLogger(__name__)


def read_serials(storage, device_ids, prefix: str = None) -> dict:
    """device_id -> serial, for the devices that have one. Never raises: a missing or broken
    serial must not stop the sensor's metrics from being published."""
    prefix = (prefix if prefix is not None else settings.ote().OTE_DEVICES_PREFIX).strip("/")
    try:
        available = set(storage.list_prefix(f"{prefix}/"))
    except Exception as e:
        logger.warning(f"Could not list the LIDAR serials under '{prefix}/': {e}")
        return {}

    serials = {}
    for device_id in device_ids:
        key = f"{prefix}/{device_id}.json"
        if key not in available:
            continue
        serial = _read(storage, key)
        if serial:
            serials[device_id] = serial
    return serials


def _read(storage, key: str):
    with tempfile.NamedTemporaryFile(delete=False) as handle:
        path = handle.name
    try:
        storage.download_file(key, path)
        with open(path) as f:
            serial = json.load(f).get("serialNumberHW")
        return serial if isinstance(serial, str) and serial else None
    except Exception as e:
        logger.warning(f"Ignoring unreadable LIDAR serial '{key}': {e}")
        return None
    finally:
        os.unlink(path)
