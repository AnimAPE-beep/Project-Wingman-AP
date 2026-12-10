from __future__ import annotations

import hashlib
import os
import subprocess
import tempfile
import zipfile
from pathlib import Path

from worlds.LauncherComponents import Component, Type, components, launch


CLIENT_INTERNAL_PATH = "project_wingman/client/ProjectWingmanAP.exe"


def _apworld_archive_path() -> Path | None:
    module_path = Path(__file__)
    parts = module_path.parts
    for index, part in enumerate(parts):
        if part.lower().endswith(".apworld"):
            return Path(*parts[: index + 1])
    return None


def _extract_client() -> Path:
    module_directory = Path(__file__).resolve().parent
    loose_client = module_directory / "client" / "ProjectWingmanAP.exe"
    if loose_client.is_file():
        return loose_client

    archive_path = _apworld_archive_path()
    if archive_path is None or not archive_path.is_file():
        raise FileNotFoundError(
            "The Project Wingman client executable is missing from the AP world."
        )

    from Utils import user_path

    cache_directory = Path(user_path("ProjectWingmanAP"))
    cache_directory.mkdir(parents=True, exist_ok=True)
    cached_client = cache_directory / "ProjectWingmanAP.exe"

    with zipfile.ZipFile(archive_path, "r") as apworld:
        client_bytes = apworld.read(CLIENT_INTERNAL_PATH)

    client_hash = hashlib.sha256(client_bytes).digest()
    cache_hash = None
    if cached_client.is_file():
        cache_hash = hashlib.sha256(cached_client.read_bytes()).digest()

    if cache_hash != client_hash:
        descriptor, temporary_name = tempfile.mkstemp(
            dir=cache_directory,
            prefix="ProjectWingmanAP.",
            suffix=".tmp",
        )
        os.close(descriptor)
        temporary_path = Path(temporary_name)
        try:
            temporary_path.write_bytes(client_bytes)
            os.replace(temporary_path, cached_client)
        finally:
            temporary_path.unlink(missing_ok=True)

    return cached_client


def _run_executable(executable: str, *args: str) -> None:
    creation_flags = getattr(subprocess, "CREATE_NEW_CONSOLE", 0)
    process = subprocess.Popen(
        [executable, *args],
        creationflags=creation_flags,
    )
    process.wait()


def run_client(*args: str) -> None:
    executable = str(_extract_client())
    client_args = list(args)
    if len(client_args) == 1 and client_args[0].startswith("archipelago://"):
        client_args = ["--server", client_args[0]]

    launch(
        _run_executable,
        name="Project Wingman Client",
        args=(executable, *client_args),
    )


components.append(
    Component(
        "Project Wingman Client",
        func=run_client,
        game_name="Project Wingman",
        component_type=Type.CLIENT,
        supports_uri=True,
        description="Open the Project Wingman Archipelago check client.",
    )
)
