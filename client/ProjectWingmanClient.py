from __future__ import annotations

import argparse
import asyncio
import json
import logging
import os
import signal
import sys
import uuid
from pathlib import Path
from typing import Any
from urllib.parse import urlparse

import websockets
from pygvas.error import DeserializeError
from pydantic import ValidationError

from SaveReader import apply_mission_access_items, read_completed_missions


LOGGER = logging.getLogger("ProjectWingmanAP")
AP_VERSION = {"major": 0, "minor": 6, "build": 9, "class": "Version"}
CLIENT_STATUS_PLAYING = 20
CLIENT_STATUS_GOAL = 30


def parse_server_address(address: str) -> tuple[str, str, str | None]:
    """Return websocket URI, slot name, and password."""

    if address.startswith("archipelago://"):
        parsed = urlparse(address)
        if not parsed.hostname:
            raise ValueError("Archipelago server address is missing a hostname.")
        port = parsed.port or 38281
        slot = parsed.username or ""
        password = parsed.password
        return f"ws://{parsed.hostname}:{port}", slot, password

    if address.startswith(("ws://", "wss://")):
        parsed = urlparse(address)
        slot = parsed.username or ""
        password = parsed.password
        host = parsed.hostname
        if not host:
            raise ValueError("WebSocket server address is missing a hostname.")
        port = f":{parsed.port}" if parsed.port else ""
        return f"{parsed.scheme}://{host}{port}", slot, password

    parsed = urlparse(f"ws://{address}")
    if not parsed.hostname:
        raise ValueError("Archipelago server address is invalid.")
    port = f":{parsed.port}" if parsed.port else ""
    return f"ws://{parsed.hostname}{port}", "", None


def find_save_file(save_dir: str | None = None) -> Path:
    candidates: list[Path] = []

    if save_dir:
        candidates.extend(Path(save_dir).rglob("*.sav"))
    else:
        local_app_data = os.environ.get("LOCALAPPDATA")
        if local_app_data:
            candidates.extend(
                (
                    Path(local_app_data) / "ProjectWingman" / "Saved" / "SaveGames"
                ).rglob("*.sav")
            )

        candidates.extend(Path.cwd().glob("*.sav"))

    files = [candidate for candidate in candidates if candidate.is_file()]
    if not files:
        raise FileNotFoundError(
            "Could not find a Project Wingman save. Use --save-path or --save-dir."
        )

    return max(files, key=lambda path: path.stat().st_mtime)


def load_state(state_path: Path) -> dict[str, Any]:
    if not state_path.exists():
        return {}
    try:
        return json.loads(state_path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as error:
        LOGGER.warning("Could not read client state %s: %s", state_path, error)
        return {}


def save_state(state_path: Path, state: dict[str, Any]) -> None:
    state_path.parent.mkdir(parents=True, exist_ok=True)
    temporary_path = state_path.with_suffix(state_path.suffix + ".tmp")
    temporary_path.write_text(
        json.dumps(state, indent=2, sort_keys=True), encoding="utf-8"
    )
    temporary_path.replace(state_path)


class ProjectWingmanContext:
    def __init__(
        self,
        server_uri: str,
        slot: str,
        password: str | None,
        save_path: Path,
        state_path: Path,
        poll_seconds: float,
        reconnect_seconds: float,
    ) -> None:
        self.server_uri = server_uri
        self.slot = slot
        self.password = password
        self.save_path = save_path
        self.state_path = state_path
        self.poll_seconds = poll_seconds
        self.reconnect_seconds = reconnect_seconds

        self.state = load_state(state_path)
        self.client_uuid = str(self.state.get("uuid") or uuid.uuid4())
        self.state["uuid"] = self.client_uuid
        self.sent_locations = set(self.state.get("locations_checked", []))
        self.received_items: list[int] = list(
            self.state.get("items_received", [])
        )
        self.pending_received_items: list[int] = []
        self.server_seed_name: str | None = None
        self.server_missing_locations: set[int] = set()
        self.finished_game = False
        self.websocket = None
        self.stop_event = asyncio.Event()
        self.room_info_received = asyncio.Event()

    async def send(self, payload: dict[str, Any]) -> None:
        if self.websocket is None:
            return
        await self.websocket.send(json.dumps([payload], separators=(",", ":")))

    async def send_connect(self) -> None:
        await self.send(
            {
                "cmd": "Connect",
                "password": self.password,
                "name": self.slot,
                "version": AP_VERSION,
                "tags": ["AP"],
                "items_handling": 0b111,
                "uuid": self.client_uuid,
                "game": "Project Wingman",
                "slot_data": True,
            }
        )

    async def send_location_checks(self, locations: set[int]) -> None:
        if not locations:
            return
        await self.send({"cmd": "LocationChecks", "locations": sorted(locations)})
        self.sent_locations |= locations
        self.state["locations_checked"] = sorted(self.sent_locations)
        save_state(self.state_path, self.state)

    async def handle_packet(self, packet: dict[str, Any]) -> None:
        command = packet.get("cmd")

        if command == "RoomInfo":
            self.server_seed_name = packet.get("seed_name")
            self.room_info_received.set()
            if self.state.get("seed_name") != self.server_seed_name:
                self.state["seed_name"] = self.server_seed_name
                self.state["locations_checked"] = []
                self.state["items_received"] = []
                self.sent_locations.clear()
                self.received_items = []
                save_state(self.state_path, self.state)

        elif command == "Connected":
            missing = set(packet.get("missing_locations", []))
            self.server_missing_locations = missing
            await self.send({"cmd": "StatusUpdate", "status": CLIENT_STATUS_PLAYING})
            await self.send_detected_locations()

        elif command == "ReceivedItems":
            start_index = packet.get("index")
            items = packet.get("items", [])
            if start_index == 0:
                self.received_items = []
            elif start_index != len(self.received_items):
                await self.send({"cmd": "Sync"})
                return

            item_ids = [item[0] for item in items if isinstance(item, list)]
            self.received_items.extend(item_ids)
            self.pending_received_items.extend(item_ids)
            await self.apply_pending_received_items()

        elif command == "ConnectionRefused":
            errors = packet.get("errors", [])
            raise ConnectionError("; ".join(errors) or "Archipelago connection refused")

        elif command == "PrintJSON":
            text = "".join(part.get("text", "") for part in packet.get("data", []))
            if text:
                LOGGER.info(text)

    async def apply_pending_received_items(self) -> None:
        if not self.pending_received_items:
            return

        try:
            apply_mission_access_items(
                self.save_path, self.pending_received_items
            )
        except (
            OSError,
            ValueError,
            AssertionError,
            KeyError,
            DeserializeError,
            ValidationError,
        ) as error:
            LOGGER.warning("Could not apply received items to save: %s", error)
            return

        self.state["items_received"] = self.received_items
        save_state(self.state_path, self.state)
        self.pending_received_items.clear()

    async def send_detected_locations(self) -> None:
        detected = read_completed_missions(self.save_path)
        missing = detected & self.server_missing_locations
        await self.send_location_checks(missing)

        if 21 in detected and not self.finished_game:
            await self.send(
                {"cmd": "StatusUpdate", "status": CLIENT_STATUS_GOAL}
            )
            self.finished_game = True

    async def receive_loop(self) -> None:
        assert self.websocket is not None
        async for raw_message in self.websocket:
            try:
                packets = json.loads(raw_message)
            except json.JSONDecodeError:
                LOGGER.warning("Ignoring invalid JSON from Archipelago server.")
                continue

            if not isinstance(packets, list):
                packets = [packets]
            for packet in packets:
                if isinstance(packet, dict):
                    await self.handle_packet(packet)

    async def poll_save_loop(self) -> None:
        while not self.stop_event.is_set():
            try:
                await self.send_detected_locations()
                await self.apply_pending_received_items()
            except (
                OSError,
                ValueError,
                AssertionError,
                KeyError,
                DeserializeError,
                ValidationError,
            ) as error:
                LOGGER.warning("Could not read Project Wingman save: %s", error)
            await asyncio.sleep(self.poll_seconds)

    async def run_once(self) -> None:
        LOGGER.info("Connecting to %s as %s", self.server_uri, self.slot)
        async with websockets.connect(
            self.server_uri,
            ping_interval=20,
            ping_timeout=20,
            max_size=16 * 1024 * 1024,
        ) as websocket:
            self.websocket = websocket
            self.room_info_received.clear()
            receive_task = asyncio.create_task(self.receive_loop())
            poll_task = None
            try:
                await asyncio.wait_for(self.room_info_received.wait(), timeout=10)
                await self.send_connect()
                poll_task = asyncio.create_task(self.poll_save_loop())
                done, pending = await asyncio.wait(
                    (receive_task, poll_task),
                    return_when=asyncio.FIRST_COMPLETED,
                )
                for task in pending:
                    task.cancel()
                await asyncio.gather(*done, *pending, return_exceptions=True)
            finally:
                receive_task.cancel()
                if poll_task is not None:
                    poll_task.cancel()
                await asyncio.gather(
                    receive_task,
                    *(task for task in (poll_task,) if task is not None),
                    return_exceptions=True,
                )
                self.websocket = None

    async def run(self) -> None:
        while not self.stop_event.is_set():
            try:
                await self.run_once()
            except (OSError, ConnectionError, websockets.WebSocketException) as error:
                LOGGER.warning("Archipelago connection error: %s", error)
            if not self.stop_event.is_set():
                await asyncio.sleep(self.reconnect_seconds)


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description="Send Project Wingman mission completion checks to Archipelago."
    )
    parser.add_argument(
        "--server",
        default="archipelago://localhost:38281",
        help="Archipelago server or archipelago://slot:password@host:port URL.",
    )
    parser.add_argument("--slot", help="Archipelago slot name.")
    parser.add_argument("--password", help="Archipelago server password.")
    parser.add_argument("--save-path", help="Path to the Project Wingman .sav file.")
    parser.add_argument("--save-dir", help="Directory containing Project Wingman .sav files.")
    parser.add_argument(
        "--state-file",
        default=str(Path.home() / ".project-wingman-ap" / "client-state.json"),
    )
    parser.add_argument("--poll-seconds", type=float, default=2.0)
    parser.add_argument("--reconnect-seconds", type=float, default=5.0)
    return parser


async def async_main(args: argparse.Namespace) -> None:
    server_uri, url_slot, url_password = parse_server_address(args.server)
    slot = args.slot or url_slot
    password = args.password if args.password is not None else url_password

    if not slot:
        raise ValueError("An Archipelago slot name is required via --slot or the server URL.")

    save_path = Path(args.save_path).resolve() if args.save_path else find_save_file(args.save_dir)
    state_path = Path(args.state_file).resolve()

    context = ProjectWingmanContext(
        server_uri=server_uri,
        slot=slot,
        password=password,
        save_path=save_path,
        state_path=state_path,
        poll_seconds=args.poll_seconds,
        reconnect_seconds=args.reconnect_seconds,
    )

    loop = asyncio.get_running_loop()
    for stop_signal in (signal.SIGINT, signal.SIGTERM):
        try:
            loop.add_signal_handler(stop_signal, context.stop_event.set)
        except NotImplementedError:
            pass

    LOGGER.info("Watching save file: %s", save_path)
    await context.run()


def main() -> int:
    logging.basicConfig(level=logging.INFO, format="[%(levelname)s] %(message)s")
    parser = build_parser()
    args = parser.parse_args()
    try:
        asyncio.run(async_main(args))
    except (ValueError, FileNotFoundError, ConnectionError) as error:
        LOGGER.error("%s", error)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
