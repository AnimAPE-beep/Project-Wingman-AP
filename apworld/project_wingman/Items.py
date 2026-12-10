from BaseClasses import Item, ItemClassification

from .Data import FILLER_ITEM_NAME, MISSION_ACCESS_ITEM_NAMES


ITEM_NAME_TO_ID = {
    name: index
    for index, name in enumerate(MISSION_ACCESS_ITEM_NAMES + [FILLER_ITEM_NAME], start=1)
}

ITEM_NAME_GROUPS = {
    "Mission Access": set(MISSION_ACCESS_ITEM_NAMES),
    "Filler": {FILLER_ITEM_NAME},
}


class ProjectWingmanItem(Item):
    game = "Project Wingman"


def create_item(world, name: str) -> ProjectWingmanItem:
    classification = (
        ItemClassification.progression
        if name in MISSION_ACCESS_ITEM_NAMES
        else ItemClassification.filler
    )
    return ProjectWingmanItem(name, classification, ITEM_NAME_TO_ID[name], world.player)
