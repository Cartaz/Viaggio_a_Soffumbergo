@echo off
setlocal
set "GODOT_EXE=%~dp0..\Strumenti\Godot-4.5.1\Godot_v4.5.1-stable_win64.exe"
if defined GODOT_BIN set "GODOT_EXE=%GODOT_BIN%"
if not exist "%GODOT_EXE%" (
  echo Godot non trovato. Impostare GODOT_BIN oppure leggere docs\COLLAUDO_PC.md.
  pause
  exit /b 1
)
start "" "%GODOT_EXE%" --path "%~dp0." --fullscreen -- --view=1 %*
