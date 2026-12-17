"""Shared locations for the Soffumbergo tools.

Every tool that launches Unreal used to repeat the engine path. Import it from
here instead. Set the UE_ROOT environment variable to use an engine installed
elsewhere (default: the standard Epic Games Launcher location of UE 5.8).
This module must stay import-only (no side effects), because Python tools,
tests and drivers import it.
"""
from __future__ import annotations

import os
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
UE_ROOT = Path(os.environ.get("UE_ROOT") or r"C:\Program Files\Epic Games\UE_5.8")  # empty value = default
UE_BINARIES = UE_ROOT / "Engine" / "Binaries" / "Win64"
UE_EDITOR_CMD = UE_BINARIES / "UnrealEditor-Cmd.exe"
UNREAL_PAK = UE_BINARIES / "UnrealPak.exe"
