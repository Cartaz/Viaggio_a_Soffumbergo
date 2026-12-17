@echo off
call "%~dp0tools\launch_4k_args.cmd"
set "DRIVING_PACKAGE=%~dp0build\DrivingWindows\Windows\SoffumbergoLab.exe"
if exist "%DRIVING_PACKAGE%" (
 start "" "%DRIVING_PACKAGE%" /Game/Maps/CircuitoGuidabile %SOFFU_4K_ARGS%
 exit /b 0
)
set "DRIVING_EDITOR=C:\Program Files\Epic Games\UE_5.8\Engine\Binaries\Win64\UnrealEditor.exe"
if not exist "%DRIVING_EDITOR%" (
 echo Unreal Engine 5.8 e pacchetto del percorso non trovati.
 pause
 exit /b 1
)
start "" "%DRIVING_EDITOR%" "%~dp0Unreal\SoffumbergoLab.uproject" /Game/Maps/CircuitoGuidabile -game %SOFFU_4K_ARGS%
