import random
from typing import Any, Mapping

from BaseClasses import Region
from worlds.AutoWorld import World

from . import Items, Locations
from .Data import (
    FILLER_ITEM_NAME,
    MISSION_LOCATION_NAMES,
    MISSION_NAMES,
)
from .DTPGenerator import write_dtp
from .Items import ProjectWingmanItem
from .Locations import ProjectWingmanLocation
from .Options import MissionOrder, ProjectWingmanOptions


class ProjectWingmanWorld(World):
    """Project Wingman campaign progression with Archipelago mission-access items."""

    game = "Project Wingman"
    required_client_version = (0, 6, 8)
    origin_region_name = "Menu"

    options_dataclass = ProjectWingmanOptions
    options: ProjectWingmanOptions

    item_name_to_id = Items.ITEM_NAME_TO_ID
    location_name_to_id = Locations.LOCATION_NAME_TO_ID
    item_name_groups = Items.ITEM_NAME_GROUPS

    def generate_early(self) -> None:
        self.mission_order = list(MISSION_NAMES)
        self.randomizer_seed = str(self.multiworld.seed)
        if self.options.mission_order.value == MissionOrder.option_shuffled:
            shuffled_missions = self.mission_order[1:]
            random.Random(self.randomizer_seed).shuffle(shuffled_missions)
            self.mission_order[1:] = shuffled_missions

    def create_regions(self) -> None:
        self.multiworld.regions.append(
            Region("Menu", self.player, self.multiworld)
        )

        for mission in self.mission_order:
            self.multiworld.regions.append(
                Region(mission, self.player, self.multiworld)
            )

        menu_region = self.get_region("Menu")
        menu_region.connect(
            self.get_region(self.mission_order[0]),
            "New Game",
        )

        for previous_mission, next_mission in zip(
            self.mission_order, self.mission_order[1:]
        ):
            access_item = f"Mission Access: {next_mission}"
            self.get_region(previous_mission).connect(
                self.get_region(next_mission),
                f"{previous_mission} to {next_mission}",
                lambda state, item=access_item: state.has(item, self.player),
            )

        for mission in self.mission_order:
            location_name = MISSION_LOCATION_NAMES[mission]
            self.get_region(mission).add_locations(
                {location_name: self.location_name_to_id[location_name]},
                ProjectWingmanLocation,
            )

        final_mission = self.mission_order[-1]
        self.get_region(final_mission).add_event(
            "Victory",
            "Victory",
            location_type=ProjectWingmanLocation,
            item_type=ProjectWingmanItem,
        )

    def set_rules(self) -> None:
        self.set_completion_rule(
            lambda state: state.has("Victory", self.player)
        )

    def create_items(self) -> None:
        starting_mission = self.mission_order[0]
        self.push_precollected(
            self.create_item(f"Mission Access: {starting_mission}")
        )

        itempool = [
            self.create_item(f"Mission Access: {mission}")
            for mission in self.mission_order[1:]
        ]
        itempool.append(self.create_filler())
        self.multiworld.itempool += itempool

    def create_item(self, name: str) -> ProjectWingmanItem:
        return Items.create_item(self, name)

    def get_filler_item_name(self) -> str:
        return FILLER_ITEM_NAME

    def fill_slot_data(self) -> Mapping[str, Any]:
        return {
            "randomizer_seed": self.randomizer_seed,
            "mission_order": self.mission_order,
            "mission_order_mode": self.options.mission_order.value,
            "aircraft_unlock_mode": self.options.aircraft_unlock_mode.value,
            "include_unreleased_planes": bool(
                self.options.include_unreleased_planes.value
            ),
            "randomize_aircraft_performance": bool(
                self.options.randomize_aircraft_performance.value
            ),
            "randomize_loadouts": bool(self.options.randomize_loadouts.value),
            "randomize_weapon_stats": bool(
                self.options.randomize_weapon_stats.value
            ),
            "randomize_options_per_slot": bool(
                self.options.randomize_options_per_slot.value
            ),
            "weapon_variants": self.options.weapon_variants.value,
            "balanced_wingman_compatibility": bool(
                self.options.balanced_wingman_compatibility.value
            ),
        }

    def generate_output(self, output_directory: str) -> None:
        options = {
            "mission_order": "shuffled"
            if self.options.mission_order.value == MissionOrder.option_shuffled
            else "normal",
            "aircraft_unlock_mode": {
                0: "normal",
                1: "mission",
                2: "randomized",
            }[self.options.aircraft_unlock_mode.value],
            "include_unreleased_planes": bool(
                self.options.include_unreleased_planes.value
            ),
            "randomize_aircraft_performance": bool(
                self.options.randomize_aircraft_performance.value
            ),
            "randomize_loadouts": bool(self.options.randomize_loadouts.value),
            "randomize_weapon_stats": bool(
                self.options.randomize_weapon_stats.value
            ),
            "randomize_options_per_slot": bool(
                self.options.randomize_options_per_slot.value
            ),
            "weapon_variants": self.options.weapon_variants.value,
            "balanced_wingman_compatibility": bool(
                self.options.balanced_wingman_compatibility.value
            ),
        }
        write_dtp(
            output_directory,
            self.multiworld.get_out_file_name_base(self.player),
            self.randomizer_seed,
            self.mission_order,
            options,
        )
