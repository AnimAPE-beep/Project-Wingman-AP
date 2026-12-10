from dataclasses import dataclass

from Options import Choice, PerGameCommonOptions, Range, Toggle


class MissionOrder(Choice):
    """Choose whether campaign missions keep their normal order or are shuffled."""

    display_name = "Mission Order"
    option_normal = 0
    option_shuffled = 1
    default = option_normal


class AircraftUnlockMode(Choice):
    """Choose how aircraft unlocks are assigned to campaign missions."""

    display_name = "Aircraft Unlock Mode"
    option_normal = 0
    option_mission = 1
    option_randomized = 2
    default = option_normal


class IncludeUnreleasedPlanes(Toggle):
    """Include the six unreleased aircraft available in the standalone randomizer."""

    display_name = "Include Unreleased Planes"


class RandomizeAircraftPerformance(Toggle):
    """Randomize aircraft performance statistics."""

    display_name = "Randomize Aircraft Performance"


class RandomizeLoadouts(Toggle):
    """Randomize aircraft weapon loadouts."""

    display_name = "Randomize Loadouts"


class RandomizeWeaponStats(Toggle):
    """Randomize player weapon statistics."""

    display_name = "Randomize Weapon Stats"


class RandomizeOptionsPerSlot(Toggle):
    """Randomize the number of weapon options available per hardpoint slot."""

    display_name = "Randomize Options per Slot"


class WeaponVariants(Range):
    """Number of randomized variants created for each selected weapon."""

    display_name = "Weapon Variants"
    range_start = 1
    range_end = 3
    default = 1


class BalancedWingmanCompatibility(Toggle):
    """Include Balanced Wingman weapons in the standalone randomizer weapon pool."""

    display_name = "Balanced Wingman Compatibility"


@dataclass
class ProjectWingmanOptions(PerGameCommonOptions):
    mission_order: MissionOrder
    aircraft_unlock_mode: AircraftUnlockMode
    include_unreleased_planes: IncludeUnreleasedPlanes
    randomize_aircraft_performance: RandomizeAircraftPerformance
    randomize_loadouts: RandomizeLoadouts
    randomize_weapon_stats: RandomizeWeaponStats
    randomize_options_per_slot: RandomizeOptionsPerSlot
    weapon_variants: WeaponVariants
    balanced_wingman_compatibility: BalancedWingmanCompatibility
