import asyncio
import json
from pathlib import Path
import sys
import tempfile
import unittest

import websockets

sys.path.insert(0, str(Path(__file__).parent))

import ProjectWingmanClient
from ProjectWingmanClient import ProjectWingmanContext, parse_server_address
from SaveReader import (
    ITEM_ID_TO_MISSION_TOKEN,
    extract_mission_location_ids,
)


class ProjectWingmanClientTests(unittest.TestCase):
    def test_mission_token_mapping(self):
        self.assertEqual(
            extract_mission_location_ids(
                ["initialize", "mission_01", "mission_16.2", "mission_22"]
            ),
            {1, 16, 21},
        )

    def test_archipelago_server_url(self):
        self.assertEqual(
            parse_server_address("archipelago://Player:secret@localhost:38281"),
            ("ws://localhost:38281", "Player", "secret"),
        )

    def test_websocket_server_url(self):
        self.assertEqual(
            parse_server_address("wss://example.com:1234"),
            ("wss://example.com:1234", "", None),
        )

    def test_item_to_mission_mapping(self):
        self.assertEqual(ITEM_ID_TO_MISSION_TOKEN[12], "mission_13")
        self.assertEqual(ITEM_ID_TO_MISSION_TOKEN[16], "mission_16.2")
        self.assertEqual(ITEM_ID_TO_MISSION_TOKEN[21], "mission_22")


class ProjectWingmanProtocolTests(unittest.IsolatedAsyncioTestCase):
    async def test_sends_location_checks(self):
        seen_commands = []

        async def handler(websocket):
            await websocket.send(
                json.dumps([{"cmd": "RoomInfo", "seed_name": "test-seed"}])
            )
            connect = json.loads(await websocket.recv())[0]
            seen_commands.append(connect["cmd"])
            await websocket.send(
                json.dumps(
                    [
                        {
                            "cmd": "Connected",
                            "team": 0,
                            "slot": 1,
                            "missing_locations": [1],
                            "checked_locations": [],
                            "players": [],
                            "slot_info": {},
                        }
                    ]
                )
            )
            await websocket.send(
                json.dumps(
                    [
                        {
                            "cmd": "ReceivedItems",
                            "index": 0,
                            "items": [[2, 0, 0, 0]],
                        }
                    ]
                )
            )
            while True:
                packet = json.loads(await websocket.recv())[0]
                seen_commands.append(packet["cmd"])
                if packet["cmd"] == "LocationChecks":
                    break

        original_reader = ProjectWingmanClient.read_completed_missions
        original_apply = ProjectWingmanClient.apply_mission_access_items
        ProjectWingmanClient.read_completed_missions = lambda _: {1}
        applied_items = []
        ProjectWingmanClient.apply_mission_access_items = (
            lambda _, item_ids: applied_items.extend(item_ids)
        )
        server = await websockets.serve(handler, "127.0.0.1", 0)
        port = server.sockets[0].getsockname()[1]

        try:
            with tempfile.TemporaryDirectory() as temp_dir:
                context = ProjectWingmanContext(
                    server_uri=f"ws://127.0.0.1:{port}",
                    slot="Test",
                    password=None,
                    save_path=Path(temp_dir) / "Campaign.sav",
                    state_path=Path(temp_dir) / "state.json",
                    poll_seconds=1,
                    reconnect_seconds=1,
                )
                await asyncio.wait_for(context.run_once(), timeout=5)
        finally:
            ProjectWingmanClient.read_completed_missions = original_reader
            ProjectWingmanClient.apply_mission_access_items = original_apply
            server.close()
            await server.wait_closed()

        self.assertIn("Connect", seen_commands)
        self.assertIn("LocationChecks", seen_commands)
        self.assertEqual(applied_items, [2])


if __name__ == "__main__":
    unittest.main()
