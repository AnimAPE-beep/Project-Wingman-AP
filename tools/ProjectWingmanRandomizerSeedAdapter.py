from __future__ import annotations

import argparse
import importlib.util
import json
import os
import sys
from pathlib import Path
from typing import Any


MISSION_NAME_TO_CAMPAIGN_ID = {
    "C02_Frontiers": "campaign_02",
    "C03_Homestead": "campaign_03",
    "C04_Uphill": "campaign_04",
    "C05_Sirens": "campaign_05",
    "C06_MachineOfTheMantle": "campaign_06",
    "C07_EminentDomain": "campaign_07",
    "C08_ClearSkies": "campaign_08",
    "C09_SteppingStone": "campaign_09",
    "C10_PillarsOfComm": "campaign_10",
    "C11_ColdWar": "campaign_11",
    "C13_MidnightLight": "campaign_13",
    "C14_Valkyrie": "campaign_14",
    "C15_OpenSeason": "campaign_15",
    "C16_ConsequenceOf": "campaign_16",
    "C16B_Unfortunate": "campaign_16.2",
    "C17_NoRespite": "campaign_17",
    "C18_Return": "campaign_18",
    "C19_RedSea": "campaign_19",
    "C20_Presidia": "campaign_20",
    "C22_Kings": "campaign_22",
}

AIRCRAFT_UNLOCK_MODE = {
    "normal": 0,
    "mission": 1,
    "randomized": 2,
}


class DummyText:
    def __init__(self, value: str) -> None:
        self.value = value

    def get(self, *_args: Any) -> str:
        return self.value


class DummyLabel:
    def grid(self, *_args: Any, **_kwargs: Any) -> None:
        pass

    def destroy(self) -> None:
        pass


class DummyButton:
    def config(self, *_args: Any, **_kwargs: Any) -> None:
        pass


def load_seed_file(seed_file: Path) -> dict[str, Any]:
    if not seed_file.is_file():
        raise FileNotFoundError(f"AP seed file not found: {seed_file}")
    payload = json.loads(seed_file.read_text(encoding="utf-8-sig"))
    if payload.get("schema") != 1:
        raise ValueError("Unsupported Project Wingman seed-file schema.")
    if not isinstance(payload.get("seed"), str):
        raise ValueError("The seed file does not contain a string seed.")
    if not isinstance(payload.get("mission_order"), list):
        raise ValueError("The seed file does not contain a mission-order list.")
    if not isinstance(payload.get("options"), dict):
        raise ValueError("The seed file does not contain randomizer options.")
    return payload


def find_randomizer_source(explicit_path: str | None) -> Path:
    if explicit_path:
        source = Path(explicit_path).resolve()
        if source.is_file():
            return source
        raise FileNotFoundError(f"Standalone randomizer source not found: {source}")

    environment_path = os.environ.get("PROJECT_WINGMAN_RANDOMIZER_SOURCE")
    candidates = [
        Path(environment_path) if environment_path else None,
        Path.cwd() / "Project-Wingman-Randomizer" / "PWrando" / "PWRandomizer.py",
        Path.home()
        / "Downloads"
        / "Project-Wingman-Randomizer"
        / "PWrando"
        / "PWRandomizer.py",
    ]
    for candidate in candidates:
        if candidate is not None and candidate.is_file():
            return candidate.resolve()

    raise FileNotFoundError(
        "Could not find PWRandomizer.py. Pass --randomizer-source."
    )


def find_game_install(explicit_path: str | None) -> Path:
    if explicit_path:
        game_install = Path(explicit_path).resolve()
        if (game_install / "ProjectWingman.exe").is_file():
            return game_install
        raise FileNotFoundError(
            f"ProjectWingman.exe was not found in {game_install}"
        )

    candidates = [
        Path("C:/Program Files (x86)/Steam/steamapps/common/Project Wingman"),
        Path("C:/Program Files/Steam/steamapps/common/Project Wingman"),
        Path("C:/Steam/steamapps/common/Project Wingman"),
        Path("C:/Program Files (x86)/GOG Galaxy/Games/Project Wingman"),
        Path("C:/GOG Games/Project Wingman"),
    ]
    for candidate in candidates:
        if (candidate / "ProjectWingman.exe").is_file():
            return candidate
    raise FileNotFoundError(
        "Could not find Project Wingman. Pass --game-install."
    )


def import_randomizer(source: Path):
    spec = importlib.util.spec_from_file_location("project_wingman_randomizer", source)
    if spec is None or spec.loader is None:
        raise ImportError(f"Could not load standalone randomizer source: {source}")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def apply_seed_and_run(
    randomizer,
    seed_payload: dict[str, Any],
    game_install: Path,
) -> Path:
    options = seed_payload["options"]
    seed = seed_payload["seed"]
    mission_order = seed_payload["mission_order"]

    randomizer.filepath = str(
        game_install
        / "ProjectWingman"
        / "Content"
        / "Paks"
        / "~mods"
        / "pw-randomizer.dtp"
    )
    Path(randomizer.filepath).parent.mkdir(parents=True, exist_ok=True)

    randomizer.t1 = DummyText(seed)
    randomizer.t2 = DummyText(str(options["weapon_variants"]))
    randomizer.seedGens = 1
    randomizer.labelError = DummyLabel()
    randomizer.labelFinished = DummyLabel()
    randomizer.b2 = DummyButton()

    randomizer.rLoad.set(
        bool(options["randomize_loadouts"])
        or bool(options["randomize_options_per_slot"])
    )
    randomizer.rStats.set(bool(options["randomize_aircraft_performance"]))
    randomizer.rWeps.set(bool(options["randomize_weapon_stats"]))
    randomizer.rOpSlot.set(bool(options["randomize_options_per_slot"]))
    randomizer.rMission.set(options["mission_order"] == "shuffled")
    randomizer.repairUnlocks.set(
        AIRCRAFT_UNLOCK_MODE[options["aircraft_unlock_mode"]]
    )
    randomizer.Unreleased.set(bool(options["include_unreleased_planes"]))
    randomizer.BWcompatibility.set(
        bool(options["balanced_wingman_compatibility"])
    )
    randomizer.rAirNpc.set(False)

    randomizer.weaponsNames.clear()
    randomizer.weaponsMaster.clear()

    desired_campaign_ids = [
        MISSION_NAME_TO_CAMPAIGN_ID[name]
        for name in mission_order[1:]
    ]
    randomizer.missionIDList[:] = desired_campaign_ids

    original_mission_order_rando = randomizer.mission_order_rando
    original_shuffle = randomizer.random.shuffle

    def mission_order_rando(seed_value: str) -> None:
        randomizer.random.shuffle = lambda _values: None
        try:
            original_mission_order_rando(seed_value)
        finally:
            randomizer.random.shuffle = original_shuffle

    randomizer.mission_order_rando = mission_order_rando
    randomizer.run_rando()
    return Path(randomizer.filepath)


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description="Apply AP seed/settings to the standalone Project Wingman randomizer."
    )
    parser.add_argument(
        "--seed-file",
        default=str(
            Path.home()
            / ".project-wingman-ap"
            / "project_wingman_seed.json"
        ),
    )
    parser.add_argument("--randomizer-source")
    parser.add_argument("--game-install")
    return parser


def prompt_path(label: str, default: str | None = None) -> str:
    prompt = f"{label}: "
    if default:
        prompt = f"{label} [{default}]: "
    while True:
        print(prompt, end="", flush=True)
        value = input().strip()
        if value:
            return value
        if default:
            return default
        print("A value is required.")


def parse_interactive_args() -> argparse.Namespace:
    print("Project Wingman randomizer seed adapter")
    print()
    seed_file = prompt_path(
        "Seed file",
        str(
            Path.home()
            / ".project-wingman-ap"
            / "project_wingman_seed.json"
        ),
    )
    randomizer_source = prompt_path("PWRandomizer.py source")
    game_install = prompt_path("Project Wingman install directory")
    return argparse.Namespace(
        seed_file=seed_file,
        randomizer_source=randomizer_source,
        game_install=game_install,
    )


def main() -> int:
    args = (
        parse_interactive_args()
        if len(sys.argv) == 1
        else build_parser().parse_args()
    )
    seed_payload = load_seed_file(Path(args.seed_file).resolve())
    randomizer_source = find_randomizer_source(args.randomizer_source)
    game_install = find_game_install(args.game_install)
    randomizer = import_randomizer(randomizer_source)
    randomizer.window.withdraw()
    output = apply_seed_and_run(randomizer, seed_payload, game_install)
    print(f"Wrote Project Wingman randomizer DTP: {output}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
