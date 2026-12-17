@echo off
rem Shared 4K/60 FPS arguments (preset C, one-time sky capture) for the root "Avvia *.cmd" launchers.
rem Kept in one place so the launchers cannot drift apart. UE_ROOT overrides the engine path, as in tools/soffu_common.py.
set "SOFFU_UE_EDITOR=C:\Program Files\Epic Games\UE_5.8\Engine\Binaries\Win64\UnrealEditor.exe"
if defined UE_ROOT set "SOFFU_UE_EDITOR=%UE_ROOT%\Engine\Binaries\Win64\UnrealEditor.exe"
set "SOFFU_4K_ARGS=-windowed -ResX=3840 -ResY=2160 -ForceRes -LabPreset=C -ExecCmds="t.MaxFPS 60,r.SkyLight.RealTimeReflectionCapture 0" -ini:GameUserSettings:[/Script/Engine.GameUserSettings]:FrameRateLimit=60 -ini:Engine:[SystemSettings]:t.MaxFPS=60,[SystemSettings]:r.SkyLight.RealTimeReflectionCapture=0"
