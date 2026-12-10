from __future__ import annotations

import json
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))

from ProjectWingmanRandomizerSeedAdapter import (
    MISSION_NAME_TO_CAMPAIGN_ID,
    load_seed_file,
)


class SeedAdapterTests(unittest.TestCase):
    def test_load_seed_file(self):
        with tempfile.TemporaryDirectory() as temp_dir:
            seed_path = Path(temp_dir) / "seed.json"
            seed_path.write_text(
                json.dumps(
                    {
                        "schema": 1,
                        "seed": "123",
                        "mission_order": [
                            "C01_BlackFlag",
                            "C02_Frontiers",
                            "C03_Homestead",
                        ],
                        "options": {
                            "mission_order": "shuffled",
                            "aircraft_unlock_mode": "randomized",
                            "include_unreleased_planes": False,
                            "randomize_aircraft_performance": True,
                            "randomize_loadouts": True,
                            "randomize_weapon_stats": True,
                            "randomize_options_per_slot": True,
                            "weapon_variants": 2,
                            "balanced_wingman_compatibility": False,
                        },
                    }
                ),
                encoding="utf-8",
            )
            payload = load_seed_file(seed_path)
            self.assertEqual(payload["seed"], "123")
            self.assertEqual(
                MISSION_NAME_TO_CAMPAIGN_ID["C02_Frontiers"],
                "campaign_02",
            )


if __name__ == "__main__":
    unittest.main()
