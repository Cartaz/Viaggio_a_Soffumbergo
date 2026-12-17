@echo off
rem Shared 4K/60 FPS arguments (preset C, one-time sky capture) for the root "Avvia *.cmd" launchers.
rem Kept in one place so the three launchers cannot drift apart.
set "SOFFU_4K_ARGS=-windowed -ResX=3840 -ResY=2160 -ForceRes -LabPreset=C -ExecCmds="t.MaxFPS 60,r.SkyLight.RealTimeReflectionCapture 0" -ini:GameUserSettings:[/Script/Engine.GameUserSettings]:FrameRateLimit=60 -ini:Engine:[SystemSettings]:t.MaxFPS=60,[SystemSettings]:r.SkyLight.RealTimeReflectionCapture=0"
