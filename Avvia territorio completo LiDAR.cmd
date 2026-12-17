@echo off
call "%~dp0tools\launch_4k_args.cmd"
set "CIRCUIT_PACKAGE=%~dp0build\CircuitWindows\Windows\SoffumbergoLab.exe"
if exist "%CIRCUIT_PACKAGE%" (
 start "" "%CIRCUIT_PACKAGE%" /Game/Maps/CircuitoSoffumbergo %SOFFU_4K_ARGS%
 exit /b 0
)
set "CIRCUIT_EDITOR=C:\Program Files\Epic Games\UE_5.8\Engine\Binaries\Win64\UnrealEditor.exe"
if not exist "%CIRCUIT_EDITOR%" (
 echo Unreal Engine 5.8 e pacchetto del territorio non trovati.
 pause
 exit /b 1
)
start "" "%CIRCUIT_EDITOR%" "%~dp0Unreal\SoffumbergoLab.uproject" /Game/Maps/CircuitoSoffumbergo -game %SOFFU_4K_ARGS%
