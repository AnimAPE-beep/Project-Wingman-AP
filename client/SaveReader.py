from __future__ import annotations

import shutil
import tempfile
from pathlib import Path
from typing import Iterable

from pygvas.gvas_file import GVASFile


MISSION_TOKEN_TO_LOCATION_ID = {
    "mission_01": 1,
    "mission_02": 2,
    "mission_03": 3,
    "mission_04": 4,
    "mission_05": 5,
    "mission_06": 6,
    "mission_07": 7,
    "mission_08": 8,
    "mission_09": 9,
    "mission_10": 10,
    "mission_11": 11,
    "mission_13": 12,
    "mission_14": 13,
    "mission_15": 14,
    "mission_16": 15,
    "mission_16.2": 16,
    "mission_17": 17,
    "mission_18": 18,
    "mission_19": 19,
    "mission_20": 20,
    "mission_22": 21,
}


def extract_mission_location_ids(unlock_vars: Iterable[str]) -> set[int]:
    """Convert Project Wingman mission unlock tokens to AP location IDs."""

    return {
        MISSION_TOKEN_TO_LOCATION_ID[token]
        for token in unlock_vars
        if token in MISSION_TOKEN_TO_LOCATION_ID
    }


def extract_mission_location_ids_from_gvas(data: dict) -> set[int]:
    properties = data.get("properties", {})
    unlock_vars = properties.get("UnlockVars", {})
    values = unlock_vars.get("values", [])
    return extract_mission_location_ids(values)


def read_completed_missions(save_path: str | Path) -> set[int]:
    """Parse a Project Wingman .sav file and return completed AP location IDs."""

    source = Path(save_path)
    if not source.is_file():
        raise FileNotFoundError(f"Project Wingman save file not found: {source}")

    with tempfile.NamedTemporaryFile(suffix=".sav", delete=False) as temp:
        temp_path = Path(temp.name)

    try:
        shutil.copy2(source, temp_path)
        gvas_file = GVASFile.deserialize_gvas_file(str(temp_path))
        return extract_mission_location_ids_from_gvas(gvas_file.serialize_to_json())
    finally:
        temp_path.unlink(missing_ok=True)
