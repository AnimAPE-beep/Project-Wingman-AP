from BaseClasses import Location

from .Data import MISSION_LOCATION_NAMES


LOCATION_NAME_TO_ID = {
    location_name: index
    for index, location_name in enumerate(MISSION_LOCATION_NAMES.values(), start=1)
}


class ProjectWingmanLocation(Location):
    game = "Project Wingman"
