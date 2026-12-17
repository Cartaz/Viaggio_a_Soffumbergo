@echo off
call "%~dp0tools\launch_4k_args.cmd"
set "LIDAR_PACKAGE=%~dp0build\Windows\SoffumbergoLab.exe"
if exist "%LIDAR_PACKAGE%" (
 start "" "%LIDAR_PACKAGE%" %SOFFU_4K_ARGS%
 exit /b 0
)
set "LIDAR_EDITOR=C:\Program Files\Epic Games\UE_5.8\Engine\Binaries\Win64\UnrealEditor.exe"
if not exist "%LIDAR_EDITOR%" (
 echo Unreal Engine 5.8 e pacchetto Windows non trovati.
 pause
 exit /b 1
)
start "" "%LIDAR_EDITOR%" "%~dp0Unreal\SoffumbergoLab.uproject" /Game/Maps/ValleLiDAR -game %SOFFU_4K_ARGS%
