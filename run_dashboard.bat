@echo off
cd /d "%~dp0"
if not defined CAMERA_URL set CAMERA_URL=http://192.168.1.18/capture
if not defined CAMERA_FLIP set CAMERA_FLIP=none
.venv\Scripts\python.exe app.py
pause
