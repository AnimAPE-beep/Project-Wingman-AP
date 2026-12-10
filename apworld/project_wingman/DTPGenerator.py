from __future__ import annotations

import json
import random
from pathlib import Path
from typing import Any, Mapping


MISSION_NAMES = [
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

MISSION_IDS = [
    "campaign_02",
    "campaign_03",
    "campaign_04",
    "campaign_05",
    "campaign_06",
    "campaign_07",
    "campaign_08",
    "campaign_09",
    "campaign_10",
    "campaign_11",
    "campaign_13",
    "campaign_14",
    "campaign_15",
    "campaign_16",
    "campaign_16.2",
    "campaign_17",
    "campaign_18",
    "campaign_19",
    "campaign_20",
    "campaign_22",
]

MISSION_POINTERS = {
    mission_id: MISSION_IDS[index + 1] if index < len(MISSION_IDS) - 1 else "ending"
    for index, mission_id in enumerate(MISSION_IDS)
}

MISSION_UNLOCK_STRINGS = {
    "campaign_01": ["mission_01", "freeflight", "freemission", "F-4E"],
    "campaign_02": ["mission_02", "AJS-37", "J-10B"],
    "campaign_03": ["mission_03", "CF-105", "Su-25"],
    "campaign_04": ["mission_04", "MIG-31", "F-16C"],
    "campaign_05": ["mission_05", "F-14D", "MiG-29"],
    "campaign_06": ["mission_06", "A-10A", "AV-8", "X-16Z"],
    "campaign_07": ["mission_07", "F-18E", "SU-27"],
    "campaign_08": ["mission_08", "F-15C"],
    "campaign_09": ["mission_09", "Su-30", "F-18F"],
    "campaign_10": ["mission_10", "F-15T"],
    "campaign_11": ["mission_11"],
    "campaign_13": ["mission_13", "ACG-01", "F-15SMTD"],
    "campaign_14": ["mission_14"],
    "campaign_15": ["mission_15", "SU-37"],
    "campaign_16": ["mission_16"],
    "campaign_16.2": ["mission_16.2"],
    "campaign_17": ["mission_17", "F-22"],
    "campaign_18": ["mission_18"],
    "campaign_19": ["mission_19"],
    "campaign_20": ["mission_20"],
    "campaign_22": ["campaignfinish", "PW-001", "SPEAR", "mission_22"],
}

PLANE_INFO = {
    "T-21": [1, 0, 0],
    "TF-4E": [0, 1, 0],
    "MiG-21": [4, 0, 0],
    "AJS-37": [4, 3, 0],
    "F-4E": [3, 4, 2],
    "F-16C": [5, 4, 0],
    "CF-105": [3, 3, 4],
    "Su-25": [10, 10, 9],
    "MIG-31": [3, 1, 0],
    "F-14D": [4, 3, 3],
    "MiG-29": [3, 4, 4],
    "AV-8": [6, 6, 5],
    "F-18E": [2, 9, 0],
    "F-15C": [3, 2, 3],
    "SU-27": [6, 3, 0],
    "SU-37": [3, 2, 0],
    "F-15SMTD": [3, 2, 3],
    "F-22": [4, 2, 3],
    "ACG-01": [11, 3, 5],
    "SPEAR": [1, 1, 1],
    "PW-001": [1, 1, 0],
    "CF-105_2": [5, 6, 5],
    "MiG-21_2": [3, 0, 0],
    "AV-8_2": [6, 6, 6],
    "A-10A": [8, 8, 8],
    "F-18F": [2, 10, 1],
    "Su-30": [6, 3, 0],
    "J-10B": [5, 1, 0],
    "FT-15": [3, 2, 3],
    "X-16": [5, 5, 0],
}

WEAPON_NAMES = [
    ["MSSL", "stdm", "STDM"],
    ["MSSL_Multi2", "stdm2", "STDM-2"],
    ["HVSM", "hvsm", "HVSM"],
    ["HISM", "hism", "HISM"],
    ["RDBM", "rdbm", "RDBM"],
    ["BMLAA", "bmlaa", "BML-U"],
    ["XMA4", "mlaa", "MLAA"],
    ["XMA4_Multi2", "mlaa2", "MLAA-2"],
    ["XMA4_Multi3", "mlaa3", "MLAA-3"],
    ["SAAM", "saa", "SAA"],
    ["ASM", "asm", "ASM"],
    ["AGM", "mlag", "MLAG"],
    ["AGM_Multi2", "mlag2", "MLAG-2"],
    ["GBS", "gbs", "GBS"],
    ["GBS_Multi3", "gbs3", "GBS-3"],
    ["UGBS", "ugbs", "UGBS"],
    ["UGBS_Multi3", "ugbs3", "UGBS-3"],
    ["UGBL", "ugbl", "UGBL"],
    ["DropTank", "droptank", "DT"],
    ["EUFB", "eufb", "EUFB"],
    ["BDU16", "bdu16", "BDU-16"],
    ["URS", "urs", "URS"],
    ["URM", "urm", "URM"],
    ["URMB", "urmb", "URMB"],
    ["SR", "sr", "SR"],
    ["SR-2", "sr2", "SR-2"],
    ["Gunpod_LITE", "rgp", "RGP"],
    ["Gunpod_MID", "mgp", "MGP"],
    ["Gunpod_HVY", "hgp", "HGP"],
    ["Gunpod_CAN", "cgp", "CGP"],
    ["RailgunGunpod", "rgpd", "RG"],
]

WEAPON_SELECTED = [
    True, True, True, True, True, True,
    True, True, True, True,
    True, True, True, True, True,
    True, True, True, True, False, True,
    True, True, True, True, True,
    True, True, True, True, True,
]

BW_WEAPON_NAMES = [
    ["MSSL", "stdm", "STDM"],
    ["MSSL_Multi2", "stdm2", "STDM-2"],
    ["HVSM", "hvsm", "HVSM"],
    ["HISM", "hism", "HISM"],
    ["RDBM", "rdbm", "RDBM"],
    ["BMLAA", "bmlaa", "BML-U"],
    ["XMA4", "mlaa", "MLAA"],
    ["XMA4_Multi2", "mlaa2", "MLAA-2"],
    ["XMA4_Multi3", "mlaa3", "MLAA-3"],
    ["SAAM", "saa", "SAA"],
    ["BW_XLAA", "bwxlaa", "XLAA"],
    ["QAAM", "hmaa", "HPAA"],
    ["ASM", "asm", "ASM"],
    ["AGM", "mlag", "MLAG"],
    ["AGM_Multi2", "mlag2", "MLAG-2"],
    ["GBS", "gbs", "GBS"],
    ["GBS_Multi3", "gbs3", "GBS-3"],
    ["BW_GBL", "bwgbl", "GBL"],
    ["BW_XASM", "bwxasm", "XASM"],
    ["UGBS", "ugbs", "UGBS"],
    ["UGBS_Multi3", "ugbs3", "UGBS-3"],
    ["UGBL", "ugbl", "UGBL"],
    ["DropTank", "droptank", "DT"],
    ["EUFB", "eufb", "EUFB"],
    ["BDU16", "bdu16", "BDU-16"],
    ["URS", "urs", "URS"],
    ["URM", "urm", "URM"],
    ["URMB", "urmb", "URMB"],
    ["BW_GRS", "bwgrs", "GRS"],
    ["SR", "sr", "ADM"],
    ["SR-2", "sr2", "ADM-2"],
    ["Gunpod_LITE", "rgp", "RGP"],
    ["Gunpod_MID", "mgp", "MGP"],
    ["Gunpod_HVY", "hgp", "HGP"],
    ["Gunpod_CAN", "cgp", "CGP"],
    ["RailgunGunpod", "rgpd", "RG"],
]

BW_WEAPON_SELECTED = [
    True, True, True, True, True, True,
    True, True, True, True, True, True,
    True, True, True, True, True, True, True,
    True, True, True, True, False, True,
    True, True, True, True, True, True,
    True, True, True, True, True,
]

UNRELEASED_PLANES = ["A-10A", "F-18F", "Su-30", "J-10B", "FT-15", "X-16"]

PLANE_STAT_RANGES = [(1.0, 7.0), (1000, 4000), (25, 200), (50, 350), (50, 300), (5, 30)]
WEAPON_STAT_RANGES = [(3, 40), (8, 182), (1, 20), (1, 44), (2800, 12000), (0.01, 0.2), (320, 3800)]


def _patch(name: str, description: str, template: str, value: str, patch_type: str) -> dict[str, Any]:
    return {
        "description": description,
        "template": template,
        "value": value,
        "type": patch_type,
    }


def _patch_set(name: str, patches: list[dict[str, Any]]) -> dict[str, Any]:
    return {"name": name, "patches": patches}


def _weapon_pool(balanced: bool) -> tuple[list[list[str]], list[str]]:
    names = BW_WEAPON_NAMES if balanced else WEAPON_NAMES
    selected = BW_WEAPON_SELECTED if balanced else WEAPON_SELECTED
    selected_names = [entry for entry, enabled in zip(names, selected) if enabled]
    return selected_names, [entry[1] for entry in selected_names]


def _weapon_variant_pool(
    balanced: bool,
    variants: int,
) -> tuple[list[list[str]], list[str]]:
    selected_names, _ = _weapon_pool(balanced)
    names = []
    master = []
    for entry in selected_names:
        for variant in range(1, variants + 1):
            names.append(entry)
            master.append(f"{entry[1]}_{variant}")
    return names, master


def _weapon_stat_patches(
    seed: str,
    balanced: bool,
    variants: int,
) -> list[dict[str, Any]]:
    rng = random.Random(seed)
    selected_names, _ = _weapon_pool(balanced)
    patch_sets = []
    unguided = {"ugbl", "ugbs", "ugbs3", "droptank", "eufb", "bdu16", "urs", "urm", "urmb"}
    if not balanced:
        unguided.update({"sr", "sr2"})

    for entry in selected_names:
        for variant in range(1, variants + 1):
            source_id, short_name, ui_name = entry
            clone_id = f"{source_id}_{variant}"
            name = f"{short_name}_{variant}"
            gun = short_name in {"rgp", "mgp", "hgp", "cgp"}

            reload = round(rng.uniform(*WEAPON_STAT_RANGES[5]), 4) if gun else float(rng.randint(*WEAPON_STAT_RANGES[0]))
            ammo = rng.randint(*WEAPON_STAT_RANGES[6]) if gun else rng.randint(*WEAPON_STAT_RANGES[1])
            loaded = 20 if gun else rng.randint(*WEAPON_STAT_RANGES[2])
            locks = 1 if short_name == "rdbm" else rng.randint(*WEAPON_STAT_RANGES[3])
            range_value = 0 if gun or short_name == "rgpd" else float(rng.randint(*WEAPON_STAT_RANGES[4]))
            if short_name in unguided and 0.5 >= round(rng.uniform(0, 1), 2):
                range_value = 0

            stat_string = (
                f"Reload: {reload},    Ammo: {ammo},    Loaded: {loaded},    "
                f"Max Locks: {locks},    Range: {range_value}"
            )
            patches = [
                _patch(
                    "Clone",
                    f"Clone {source_id}",
                    "datatable:[*]",
                    f"'{source_id}'>'{clone_id}'",
                    "duplicateEntry",
                ),
                _patch(
                    "Set Stats",
                    "Change ID",
                    f"datatable:['{clone_id}'].[0].{{'ID*'}}.<StrProperty>",
                    f"StrProperty:'{name}'",
                    "propertyValue",
                ),
                _patch(
                    "Set Stats",
                    "Change LongDesc",
                    f"datatable:['{clone_id}'].[0].{{'WeaponLongDescription*'}}.<TextProperty>",
                    f"'{clone_id}_WeaponLongDescription':'{stat_string}'",
                    "textProperty",
                ),
                _patch(
                    "Set Stats",
                    "Change uiName",
                    f"datatable:['{clone_id}'].[0].{{'WeaponUIName*'}}.<TextProperty>",
                    f"TextProperty:'{ui_name} mk.{variant}'",
                    "propertyValue",
                ),
                _patch(
                    "Set Stats",
                    "Change Reload",
                    f"datatable:['{clone_id}'].[0].{{'ReloadTime*'}}.<FloatProperty>",
                    f"FloatProperty:'{reload}'",
                    "propertyValue",
                ),
                _patch(
                    "Set Stats",
                    "Change Ammo",
                    f"datatable:['{clone_id}'].[0].{{'WeaponAmmo*'}}.<IntProperty>",
                    f"IntProperty:'{ammo}'",
                    "propertyValue",
                ),
                _patch(
                    "Set Stats",
                    "Change Proj",
                    f"datatable:['{clone_id}'].[0].{{'MaxProjectile*'}}.<IntProperty>",
                    f"IntProperty:'{loaded}'",
                    "propertyValue",
                ),
                _patch(
                    "Set Stats",
                    "Change Salvo",
                    f"datatable:['{clone_id}'].[0].{{'MaxMultiLock*'}}.<IntProperty>",
                    f"IntProperty:'{locks}'",
                    "propertyValue",
                ),
                _patch(
                    "Set Stats",
                    "Change Range",
                    f"datatable:['{clone_id}'].[0].{{'LockonRange*'}}.<FloatProperty>",
                    f"FloatProperty:'{range_value}'",
                    "propertyValue",
                ),
            ]
            patch_sets.extend([
                _patch_set("Add new weapon", patches[:1]),
                _patch_set("Set Stats", patches[1:])
            ])
    return patch_sets


def _loadout_patches(
    seed: str,
    balanced: bool,
    variants: int,
    random_options: bool,
    weapon_stats: bool,
) -> list[dict[str, Any]]:
    rng = random.Random(seed)
    if weapon_stats:
        _, weapon_master = _weapon_variant_pool(balanced, variants)
    else:
        _, weapon_master = _weapon_pool(balanced)
    rng.shuffle(weapon_master)
    patch_sets = [
        _patch_set(
            "un-fix loadouts",
            [_patch(
                "Disable Fixed Loadouts",
                "Disable Fixed Loadouts",
                "datatable:{'FixedLoadout*'}",
                "BoolProperty:false",
                "propertyValue",
            )],
        )
    ]

    for plane, slots in PLANE_INFO.items():
        chosen = []
        for slot_count in slots:
            option_count = rng.randint(1, 11) if random_options and slot_count else slot_count
            slot_weapons = []
            available = weapon_master.copy()
            weapon_count = len(available)
            for _ in range(option_count):
                weapon = ""
                while weapon == "":
                    weapon_index = rng.randint(0, weapon_count - 1)
                    weapon = available[weapon_index]
                available[weapon_index] = ""
                slot_weapons.append(weapon)
            if slot_weapons:
                chosen.append(slot_weapons)

        value = "StrProperty:['stdm'"
        for slot_index, slot_weapons in enumerate(chosen):
            if plane == "TF-4E" and slot_index == 0:
                value += ",'0'"
            value += ",'0"
            for weapon in slot_weapons:
                value += f",{weapon}"
            value += "'"
        value += "]"

        patches = [
            _patch(
                "Calibrate HardpointCompatibilityList",
                "Calibrate HardpointCompatibilityList",
                f"datatable:['{plane}'].[0].{{'HardpointCompatibilityList*'}}",
                value,
                "arrayPropertyValue",
            ),
            _patch(
                "Calibrate CannonType",
                "Calibrate CannonType",
                f"datatable:['{plane}'].[0].{{'BaseStats*'}}.{{'CannonType*'}}.<S_CannonType::>",
                f"ByteProperty:'S_CannonType::NewEnumerator{rng.randint(0, 2)}'",
                "propertyValue",
            ),
        ]
        patch_sets.append(_patch_set(f"{plane} Random Loadout", patches))
    return patch_sets


def _performance_patches(seed: str) -> list[dict[str, Any]]:
    rng = random.Random(seed)
    attrs = ["InterpSpeed", "MaxSpeed", "Acceleration", "RollSpeed", "TurnSpeed", "YawSpeed"]
    patch_sets = []
    for plane in PLANE_INFO:
        values = [
            round(rng.uniform(*PLANE_STAT_RANGES[0]), 1),
            rng.randint(*PLANE_STAT_RANGES[1]),
            rng.randint(*PLANE_STAT_RANGES[2]),
            rng.randint(*PLANE_STAT_RANGES[3]),
            rng.randint(*PLANE_STAT_RANGES[4]),
            rng.randint(*PLANE_STAT_RANGES[5]),
        ]
        patches = [
            _patch(
                f"Modify {attr}",
                f"Modify {attr}",
                f"datatable:['{plane}'].[0].{{'BaseStats*'}}.{{'{attr}*'}}.<FloatProperty>",
                f"FloatProperty:{value}",
                "propertyValue",
            )
            for attr, value in zip(attrs, values)
        ]
        patch_sets.append(_patch_set(f"{plane} Random Stats", patches))
    return patch_sets


def _unreleased_patches() -> list[dict[str, Any]]:
    patch_sets = []
    for plane in UNRELEASED_PLANES:
        patches = [
            _patch(
                "Make Available",
                "Make Available",
                f"datatable:['{plane}'].[0].{{'ID_101*'}}.{{'Available*'}}.<BoolProperty>",
                "BoolProperty:true",
                "propertyValue",
            ),
            _patch(
                "Make Sellable",
                "Make Sellable",
                f"datatable:['{plane}'].[0].{{'ID_101*'}}.{{'Sellable*'}}.<BoolProperty>",
                "BoolProperty:true",
                "propertyValue",
            ),
        ]
        patch_sets.append(_patch_set(plane, patches))
        if plane == "J-10B":
            patch_sets.append(_patch_set(
                "J-10B Info",
                [_patch(
                    "Price",
                    "Price",
                    "datatable:['J-10B'].[0].{'Price*'}.<IntProperty>",
                    "IntProperty:'5500'",
                    "propertyValue",
                )],
            ))
    return patch_sets


def _mission_order_patches(mission_order: list[str]) -> list[dict[str, Any]]:
    shuffled_ids = [
        mission_id
        for mission_name in mission_order[1:]
        for mission_id in [MISSION_IDS[MISSION_NAMES.index(mission_name) - 1]]
    ]
    patches = []
    for index, mission_name in enumerate(MISSION_NAMES[1:], start=1):
        mission_id = shuffled_ids[index - 1]
        patches.extend([
            _patch(
                "",
                "",
                f"datatable:['{mission_name}'].[0].{{'ID*'}}.<StrProperty>",
                f"StrProperty:'{mission_id}'",
                "propertyValue",
            ),
            _patch(
                "",
                "",
                f"datatable:['{mission_name}'].[0].{{'NextLevelLink*'}}.<StrProperty>",
                f"StrProperty:'{MISSION_POINTERS[mission_id]}'",
                "propertyValue",
            ),
        ])
    return [_patch_set("Re-Order Missions", patches)]


def _random_unlock_strings(seed: str) -> dict[str, list[str]]:
    rng = random.Random(seed)
    unlock_strings = {
        mission_id: [f"mission_{mission_id.split('_')[1]}"]
        for mission_id in ["campaign_01", *MISSION_IDS]
    }
    unlock_strings["campaign_01"] = ["mission_01", "freeflight", "freemission"]
    unlock_strings["campaign_22"] = ["campaignfinish", "mission_22"]

    plane_id_map = {"X-16": "X-16Z", "FT-15": "F-15T"}
    planes = [
        plane_id_map.get(plane, plane)
        for plane in PLANE_INFO
        if plane not
        in {"T-21", "TF-4E", "MiG-21", "CF-105_2", "MiG-21_2", "AV-8_2"}
    ]
    rng.shuffle(planes)
    counts = [0] * 20
    mission_keys = ["campaign_01", *MISSION_IDS]
    mission_index = 0
    while planes:
        if counts[mission_index] < 2 and rng.choice([True, False]):
            unlock_strings[mission_keys[mission_index]].append(planes.pop(0))
            counts[mission_index] += 1
        mission_index = (mission_index + 1) % 20
    return unlock_strings


def _unlock_patches(seed: str, mission_order: list[str], unlock_mode: str) -> list[dict[str, Any]]:
    if unlock_mode == "randomized":
        unlock_strings = _random_unlock_strings(seed)
        mission_ids = ["campaign_01", *[
            MISSION_IDS[MISSION_NAMES.index(name) - 1]
            for name in mission_order[1:]
        ]]
    elif unlock_mode == "normal":
        mission_ids = ["campaign_01", *[
            MISSION_IDS[MISSION_NAMES.index(name) - 1]
            for name in mission_order[1:]
        ]]
        unlock_strings = MISSION_UNLOCK_STRINGS
    else:
        mission_ids = ["campaign_01", *MISSION_IDS]
        unlock_strings = MISSION_UNLOCK_STRINGS

    patches = []
    for mission_name, mission_id in zip(MISSION_NAMES, mission_ids):
        patches.append(_patch(
            "",
            "",
            f"datatable:['{mission_name}'].[0].{{'UnlocksStringReward*'}}",
            f"StrProperty:{unlock_strings[mission_id]}",
            "arrayPropertyValue",
        ))
    return [_patch_set("Update Unlocks", patches)]


def generate_dtp(
    seed: str,
    mission_order: list[str],
    options: Mapping[str, Any],
) -> dict[str, Any]:
    weapon_stats = bool(options["randomize_weapon_stats"])
    loadouts = bool(options["randomize_loadouts"])
    options_per_slot = bool(options["randomize_options_per_slot"])
    performance = bool(options["randomize_aircraft_performance"])
    variants = int(options["weapon_variants"])
    balanced = bool(options["balanced_wingman_compatibility"])

    weapon_patches = []
    if weapon_stats:
        weapon_patches = _weapon_stat_patches(seed, balanced, variants)

    aircraft_patches = []
    if options["include_unreleased_planes"]:
        aircraft_patches.extend(_unreleased_patches())
    if loadouts or options_per_slot:
        aircraft_patches.extend(
            _loadout_patches(
                seed,
                balanced,
                variants,
                options_per_slot,
                weapon_stats,
            )
        )
    if performance:
        aircraft_patches.extend(_performance_patches(seed))

    level_patches = []
    if options["mission_order"] == "shuffled":
        level_patches.extend(_mission_order_patches(mission_order))
    level_patches.extend(
        _unlock_patches(seed, mission_order, options["aircraft_unlock_mode"])
    )

    asset_patches: dict[str, list[dict[str, Any]]] = {
        "ProjectWingman/Content/ProjectWingman/Blueprints/Data/Weapons/DWeaponDB.uexp": [
            _patch_set(
                "Make all weapons available",
                [
                    _patch(
                        "Make all weapons available",
                        "Make all weapons available",
                        "datatable:{'IsAvailable*'}",
                        "BoolProperty:true",
                        "propertyValue",
                    ),
                    _patch(
                        "Make all weapons available outside Conquest",
                        "Make all weapons available outside Conquest",
                        "datatable:{'CQOnly*'}",
                        "BoolProperty:false",
                        "propertyValue",
                    ),
                ],
            ),
            *weapon_patches,
        ],
        "ProjectWingman/Content/ProjectWingman/Blueprints/Data/AircraftData/DB_Aircraft.uexp":
            aircraft_patches,
        "ProjectWingman/Content/ProjectWingman/Blueprints/Data/Levels/DB_ProjectWingmanLevelList.uexp":
            level_patches,
    }

    return {
        "modParameters": {},
        "mods": [{
            "_meta": {
                "DisplayName": f"Project Wingman Randomizer: {seed}",
                "Author": "FalconLuma",
            },
            "FilePatches": {},
            "AssetPatches": asset_patches,
        }],
    }


def write_dtp(
    output_directory: str,
    output_name: str,
    seed: str,
    mission_order: list[str],
    options: Mapping[str, Any],
) -> Path:
    output_path = Path(output_directory) / f"{output_name}.dtp"
    output_path.write_text(
        json.dumps(
            generate_dtp(seed, mission_order, options),
            indent=4,
            ensure_ascii=False,
        ),
        encoding="utf-8",
    )
    return output_path
