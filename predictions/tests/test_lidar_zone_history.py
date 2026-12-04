"""
Tests for helpers/lidar_zone_history.py - the read of CrowdFlowLidarZone that feeds the
LIDAR side of the fusion (etl/crowd/extract.py, DATA_SOURCE=real).

NO NETWORK: aether.get_time_series_as_dataframe is patched with the DataFrame shape it
returns, [timestamp, device_id, measure_name, value].
"""

import os
from datetime import datetime
from unittest.mock import patch

import pandas as pd

from crowd_predictions.helpers import lidar_zone_history
from crowd_predictions.helpers.lidar_zone_history import (load_lidar_zone_counts,
                                                          load_lidar_zone_readings)
from crowd_predictions.zones_config import ZONES

NOW = datetime(2026, 8, 12, 12, 5)
SERIES = "crowd_predictions.helpers.aether.get_time_series_as_dataframe"


def _urn(zone_id, etype="CrowdFlowLidarZone"):
    return f"urn:ngsi-ld:{etype}:{zone_id}"


def _series(*rows, measure="totalConcurrentMax"):
    """rows: (zone_id, "HH:MM" on 2026-08-12, value)."""
    return pd.DataFrame([{"timestamp": f"2026-08-12T{at}:00Z", "device_id": _urn(zone_id),
                          "measure_name": measure, "value": float(value)}
                         for zone_id, at, value in rows])


def test_the_value_follows_the_time_series_hour_after_hour():
    """REGRESSION. The broker only got the FIRST window of each zone - the CSV
    importation writes there only when it creates the entity - so a LIDAR-only zone
    stayed at that first value (a zero) while the time series kept moving."""
    with patch(SERIES, return_value=_series(("Z01", "09:00", 0), ("Z01", "10:00", 4),
                                            ("Z01", "11:00", 7))):
        assert load_lidar_zone_counts(now=NOW) == {"Z01": 7}


def test_asks_for_the_zones_with_a_lidar_and_their_concurrent_attribute():
    with patch(SERIES, return_value=pd.DataFrame()) as series:
        load_lidar_zone_counts(now=NOW)

    kwargs = series.call_args.kwargs
    expected = sorted(_urn(z) for z, zone in ZONES.items() if zone.lidar_ids)
    assert kwargs["device_ids"] == expected
    # Aforo (simultaneous), never totalCount (afluencia, cumulative).
    assert kwargs["measure_ids"] == ["totalConcurrentMax"]


def test_a_zone_with_no_sample_in_the_window_is_simply_absent():
    with patch(SERIES, return_value=_series(("Z01", "11:00", 5))):
        assert load_lidar_zone_counts(now=NOW) == {"Z01": 5}


def test_a_stale_sample_is_dropped_so_the_zone_falls_back_instead_of_freezing():
    """A stopped etl/ote must read as "no LIDAR reading", not as its last value."""
    with patch(SERIES, return_value=_series(("Z01", "11:00", 12), ("Z02", "06:00", 99))):
        assert load_lidar_zone_counts(now=NOW) == {"Z01": 12}


def test_the_max_age_is_configurable_and_zero_disables_the_check():
    with patch.dict(os.environ, {"LIDAR_ZONE_MAX_AGE_MINUTES": "0"}), \
         patch(SERIES, return_value=_series(("Z02", "01:00", 99))):
        assert load_lidar_zone_counts(now=NOW) == {"Z02": 99}


def test_the_window_asked_for_covers_the_max_age_accepted():
    with patch.dict(os.environ, {"LIDAR_ZONE_MAX_AGE_MINUTES": "360"}), \
         patch(SERIES, return_value=pd.DataFrame()) as series:
        load_lidar_zone_counts(now=NOW)
    assert series.call_args.kwargs["start_date"] == "2026-08-12T06:05:00.000Z"


def test_a_series_of_an_entity_that_is_not_a_known_zone_is_ignored():
    rows = _series(("Z01", "11:00", 5))
    rows.loc[len(rows)] = ["2026-08-12T11:00:00Z", _urn("ZXX"), "totalConcurrentMax", 3.0]
    with patch(SERIES, return_value=rows):
        assert load_lidar_zone_counts(now=NOW) == {"Z01": 5}


def test_custom_entity_type_and_attribute_are_honoured():
    env = {"LIDAR_ZONE_ENTITY_TYPE": "OtraZona", "LIDAR_ZONE_CONCURRENT_ATTR": "picoSimultaneo"}
    rows = pd.DataFrame([{"timestamp": "2026-08-12T11:00:00Z", "device_id": _urn("Z01", "OtraZona"),
                          "measure_name": "picoSimultaneo", "value": 8.0}])
    with patch.dict(os.environ, env), patch(SERIES, return_value=rows) as series:
        assert load_lidar_zone_counts(now=NOW) == {"Z01": 8}
    assert _urn("Z01", "OtraZona") in series.call_args.kwargs["device_ids"]


def test_a_platform_error_leaves_the_lidar_side_empty_instead_of_raising():
    with patch(SERIES, side_effect=RuntimeError("aether down")):
        assert load_lidar_zone_counts(now=NOW) == {}


def test_without_any_zone_with_a_lidar_nothing_is_asked():
    with patch.object(lidar_zone_history, "zone_urns", return_value={}), \
         patch(SERIES) as series:
        assert load_lidar_zone_counts(now=NOW) == {}
    series.assert_not_called()


def test_readings_carry_when_they_were_taken():
    with patch(SERIES, return_value=_series(("Z01", "11:00", 12))):
        readings = load_lidar_zone_readings(now=NOW)
    assert readings["Z01"] == {"value": 12, "observed_at": datetime(2026, 8, 12, 11, 0)}
