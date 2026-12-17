@echo off
call "%~dp0tools\launch_4k_args.cmd"
set "UE_EDITOR=%SOFFU_UE_EDITOR%"
if not exist "%UE_EDITOR%" (
 echo Unreal Engine 5.8 non trovato.
 pause
 exit /b 1
)
start "" "%UE_EDITOR%" "%~dp0Unreal\SoffumbergoLab.uproject" /Game/Maps/ValleLiDAR
