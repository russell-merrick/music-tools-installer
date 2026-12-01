@echo off
setlocal
if exist "%~dp0python\python.exe" (
  "%~dp0python\python.exe" -m music_tools_installer %*
) else (
  python -m music_tools_installer %*
)
