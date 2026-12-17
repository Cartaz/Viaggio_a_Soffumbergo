@echo off
setlocal
set "GODOT_EXE=%~dp0..\Strumenti\Godot-4.5.1\Godot_v4.5.1-stable_win64.exe"
if defined GODOT_BIN set "GODOT_EXE=%GODOT_BIN%"
if not exist "%GODOT_EXE%" (
  echo Godot non trovato. Consultare docs\COLLAUDO_PC.md.
  pause
  exit /b 1
)
start "" "%GODOT_EXE%" --path "%~dp0." --fullscreen res://godot/scenes/character_fit.tscn %*
