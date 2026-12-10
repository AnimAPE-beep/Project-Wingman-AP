from __future__ import annotations

import shutil
import tempfile
import os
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

MISSION_TOKENS = [
    "mission_01",
    "mission_02",
    "mission_03",
    "mission_04",
    "mission_05",
    "mission_06",
    "mission_07",
    "mission_08",
    "mission_09",
    "mission_10",
    "mission_11",
    "mission_13",
    "mission_14",
    "mission_15",
    "mission_16",
    "mission_16.2",
    "mission_17",
    "mission_18",
    "mission_19",
    "mission_20",
    "mission_22",
]

ITEM_ID_TO_MISSION_TOKEN = {
    item_id: mission_token
    for item_id, mission_token in enumerate(MISSION_TOKENS, start=1)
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


def apply_mission_access_items(
    save_path: str | Path, item_ids: Iterable[int]
) -> set[str]:
    """Add mission unlock tokens from AP mission-access items to a GVAS save."""

    source = Path(save_path)
    if not source.is_file():
        raise FileNotFoundError(f"Project Wingman save file not found: {source}")

    mission_tokens = {
        ITEM_ID_TO_MISSION_TOKEN[item_id]
        for item_id in item_ids
        if item_id in ITEM_ID_TO_MISSION_TOKEN
    }
    if not mission_tokens:
        return set()

    descriptor, temporary_name = tempfile.mkstemp(
        dir=source.parent,
        prefix=f".{source.name}.",
        suffix=".tmp",
    )
    os.close(descriptor)
    temporary_path = Path(temporary_name)
    try:
        shutil.copy2(source, temporary_path)
        gvas_file = GVASFile.deserialize_gvas_file(str(temporary_path))
        unlock_vars = gvas_file.properties["UnlockVars"]
        existing_tokens = set(unlock_vars.values)
        new_tokens = mission_tokens - existing_tokens
        if not new_tokens:
            return set()

        unlock_vars.values.extend(sorted(new_tokens))
        gvas_file.serialize_to_gvas_file(str(temporary_path))
        os.replace(temporary_path, source)
        return new_tokens
    finally:
        temporary_path.unlink(missing_ok=True)
