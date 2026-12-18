@echo off
cd /d "%~dp0.."
py -3 tools\render3d.py --scene examples\cartoon_test.json --style "Cartoon 3D" --out dist\cartoon-test.mp4
if errorlevel 1 (
  echo.
  echo Render failed. Check Python dependencies and FFmpeg PATH.
  pause
  exit /b 1
)
echo.
echo Preview created: dist\cartoon-test.mp4
pause
