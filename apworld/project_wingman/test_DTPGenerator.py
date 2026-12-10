from __future__ import annotations

import json
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))

from DTPGenerator import generate_dtp, write_dtp


MISSION_ORDER = [
    "C01_BlackFlag",
    "C02_Frontiers",
    "C03_Homestead",
    "C04_Uphill",
    "C05_Sirens",
    "C06_MachineOfTheMantle",
    "C07_EminentDomain",
    "C08_ClearSkies",
    "C09_SteppingStone",
    "C10_PillarsOfComm",
    "C11_ColdWar",
    "C13_MidnightLight",
    "C14_Valkyrie",
    "C15_OpenSeason",
    "C16_ConsequenceOf",
    "C16B_Unfortunate",
    "C17_NoRespite",
    "C18_Return",
    "C19_RedSea",
    "C20_Presidia",
    "C22_Kings",
]


def options(**overrides):
    values = {
        "mission_order": "normal",
        "aircraft_unlock_mode": "normal",
        "include_unreleased_planes": False,
        "randomize_aircraft_performance": False,
        "randomize_loadouts": False,
        "randomize_weapon_stats": False,
        "randomize_options_per_slot": False,
        "weapon_variants": 1,
        "balanced_wingman_compatibility": False,
    }
    values.update(overrides)
    return values


class DTPGeneratorTests(unittest.TestCase):
    def test_loadout_dtp_uses_base_weapon_names(self):
        dtp = generate_dtp(
            "123456789",
            MISSION_ORDER,
            options(randomize_loadouts=True),
        )
        aircraft = dtp["mods"][0]["AssetPatches"][
            "ProjectWingman/Content/ProjectWingman/Blueprints/Data/AircraftData/DB_Aircraft.uexp"
        ]
        loadout = next(item for item in aircraft if item["name"] == "T-21 Random Loadout")
        self.assertEqual(loadout["patches"][0]["value"], "StrProperty:['stdm','0,asm']")

    def test_shuffled_mission_order_is_written(self):
        shuffled = [
            "C01_BlackFlag",
            "C22_Kings",
            "C03_Homestead",
            "C04_Uphill",
            "C05_Sirens",
            "C06_MachineOfTheMantle",
            "C07_EminentDomain",
            "C08_ClearSkies",
            "C09_SteppingStone",
            "C10_PillarsOfComm",
            "C11_ColdWar",
            "C13_MidnightLight",
            "C14_Valkyrie",
            "C15_OpenSeason",
            "C16_ConsequenceOf",
            "C16B_Unfortunate",
            "C17_NoRespite",
            "C18_Return",
            "C19_RedSea",
            "C20_Presidia",
            "C02_Frontiers",
        ]
        dtp = generate_dtp(
            "123456789",
            shuffled,
            options(mission_order="shuffled"),
        )
        level = dtp["mods"][0]["AssetPatches"][
            "ProjectWingman/Content/ProjectWingman/Blueprints/Data/Levels/DB_ProjectWingmanLevelList.uexp"
        ]
        mission_patch = level[0]["patches"][0]
        self.assertEqual(mission_patch["value"], "StrProperty:'campaign_22'")

    def test_write_dtp(self):
        with tempfile.TemporaryDirectory() as temp_dir:
            path = write_dtp(
                temp_dir,
                "AP_Test",
                "123456789",
                MISSION_ORDER,
                options(),
            )
            self.assertEqual(path.name, "AP_Test.dtp")
            self.assertEqual(json.loads(path.read_text(encoding="utf-8"))["mods"][0]["_meta"]["DisplayName"],
                             "Project Wingman Randomizer: 123456789")

    def test_full_options_generate_dtp(self):
        dtp = generate_dtp(
            "123456789",
            MISSION_ORDER,
            options(
                mission_order="shuffled",
                aircraft_unlock_mode="randomized",
                include_unreleased_planes=True,
                randomize_aircraft_performance=True,
                randomize_loadouts=True,
                randomize_weapon_stats=True,
                randomize_options_per_slot=False,
                weapon_variants=1,
            ),
        )
        asset_patches = dtp["mods"][0]["AssetPatches"]
        aircraft = asset_patches[
            "ProjectWingman/Content/ProjectWingman/Blueprints/Data/AircraftData/DB_Aircraft.uexp"
        ]
        weapon = asset_patches[
            "ProjectWingman/Content/ProjectWingman/Blueprints/Data/Weapons/DWeaponDB.uexp"
        ]
        level = asset_patches[
            "ProjectWingman/Content/ProjectWingman/Blueprints/Data/Levels/DB_ProjectWingmanLevelList.uexp"
        ]
        self.assertEqual(len(weapon), 61)
        self.assertEqual(len(aircraft), 68)
        self.assertEqual(len(level), 2)
        self.assertEqual(level[0]["patches"][0]["value"], "StrProperty:'campaign_02'")


if __name__ == "__main__":
    unittest.main()
