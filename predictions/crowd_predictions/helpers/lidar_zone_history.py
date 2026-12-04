"""
Latest `CrowdFlowLidarZone` reading per zone, for the LIDAR side of the fusion ETL
(etl/crowd/extract.py, DATA_SOURCE=real). etl/ote publishes these entities, one
sample per zone and hourly window, dated with the window START.

READ FROM THE TIME SERIES, NOT FROM THE BROKER. etl/ote publishes through the CSV
importation job, and that job writes to the broker only when it CREATES the entity:
every later window goes to the time series alone. Reading the broker served the very
first window for ever - a zero, typically - so the LIDAR-only zones were stuck while
the mixed ones hid it by falling back to Smart Spot. Same source as the Smart Spot side
(helpers/smartspot_history.py), which also makes the two sides cover the same hours.

Reads `LIDAR_ZONE_CONCURRENT_ATTR` (default totalConcurrentMax) and NEVER totalCount:
aforo (simultaneous), not afluencia (cumulative) - see the aforo/afluencia note in
lidar_estimation.py's module docstring.

FRESHNESS IS PART OF THE READ: a zone whose freshest sample is older than
LIDAR_ZONE_MAX_AGE_MINUTES is dropped, so a stopped etl/ote turns into "no LIDAR
reading" (fall back to Smart Spot, or no_data) instead of a frozen "measured" value.
"""

import logging
from datetime import datetime, timedelta, timezone

from crowd_predictions.config import settings
from crowd_predictions.helpers import aether
from crowd_predictions.helpers.aether_history import BIN_MINUTES, time_series_to_bins
from crowd_predictions.helpers.smartspot_history import lookback_hours
from crowd_predictions.zones_config import ZONES

logger = logging.getLogger(__name__)


def entity_type() -> str:
    return settings.fusion().LIDAR_ZONE_ENTITY_TYPE


def concurrent_attr() -> str:
    return settings.fusion().LIDAR_ZONE_CONCURRENT_ATTR


def max_age_minutes() -> float:
    return settings.fusion().LIDAR_ZONE_MAX_AGE_MINUTES


def zone_urns() -> dict:
    """{entity URN: zone_id} for the zones with a LIDAR in zones.json - the URNs etl/ote
    publishes. Built from the registry instead of discovered from the broker, which is
    the very source that went stale."""
    etype = entity_type()
    return {f"urn:ngsi-ld:{etype}:{zone_id}": zone_id
            for zone_id, zone in ZONES.items() if zone.lidar_ids}


def load_lidar_zone_readings(now: datetime = None) -> dict:
    """
    {zone_id: {"value": simultaneous_count, "observed_at": naive UTC datetime}} for
    every zone with a CURRENT CrowdFlowLidarZone sample. A zone with no sample in the
    window, or only a stale one, is simply absent - lidar_estimation.py already treats
    an absent zone as "no LIDAR reading this window".

    {} on any failure: the caller (CrowdExtract) tolerates an empty LIDAR side, so an
    unreachable platform degrades to "Smart-Spot-only this run", not a crash.
    """
    attr = concurrent_attr()
    limit = max_age_minutes()
    lookback = lookback_hours()
    now = now or datetime.now(timezone.utc).replace(tzinfo=None)
    fmt = "%Y-%m-%dT%H:%M:%S.000Z"

    urns = zone_urns()
    if not urns:
        logger.info("No zone with a LIDAR in zones.json - LIDAR side of the fusion empty.")
        return {}

    try:
        df = aether.get_time_series_as_dataframe(
            device_ids=sorted(urns), measure_ids=[attr],
            start_date=(now - timedelta(hours=lookback)).strftime(fmt),
            end_date=now.strftime(fmt),
        )
        # One sample per zone and window, so "max" only matters if a window is republished.
        bins = time_series_to_bins(df, measure=attr, bin_minutes=BIN_MINUTES, agg="max")
    except Exception as e:
        logger.exception(f"Could not read '{attr}' of '{entity_type()}' from the platform "
                         f"({e}) - LIDAR side of the fusion left empty this run.")
        return {}

    freshest = {}
    for b in bins:
        zone_id = urns.get(str(b["device_id"]))
        if zone_id is None:
            continue
        if zone_id not in freshest or b["timestamp"] > freshest[zone_id]["timestamp"]:
            freshest[zone_id] = b

    readings, stale = {}, []
    for zone_id, b in freshest.items():
        if limit > 0 and (now - b["timestamp"]).total_seconds() / 60.0 > limit:
            stale.append(f"{zone_id} ({b['timestamp']})")
            continue
        readings[zone_id] = {"value": b["occupancy"], "observed_at": b["timestamp"]}

    if stale:
        logger.warning(f"{len(stale)} LIDAR zone reading(s) older than {limit} min - dropped, "
                       f"their zones fall back to Smart Spot: {stale}")
    logger.info(f"Read {len(readings)}/{len(urns)} LIDAR zone(s) with a current '{attr}' "
                f"from the last {lookback}h of the time series")
    return readings


def load_lidar_zone_counts(now: datetime = None) -> dict:
    """{zone_id: simultaneous_count} - load_lidar_zone_readings() without the
    timestamps, which is the shape lidar_estimation.py consumes."""
    return {zone_id: r["value"] for zone_id, r in load_lidar_zone_readings(now).items()}
