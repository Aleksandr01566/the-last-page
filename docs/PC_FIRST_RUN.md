# First run on the Windows PC

Use this checklist only after checking out branch `feature/cartoon-3d-style`.

1. Open PowerShell in the repository folder.
2. Run `Set-ExecutionPolicy -Scope Process Bypass` if Windows blocks the setup script.
3. Run `powershell -ExecutionPolicy Bypass -File tools/setup_cartoon3d_windows.ps1`.
4. Install FFmpeg if the script reports that it is missing, then reopen PowerShell.
5. Double-click `tools/preview_cartoon3d_windows.bat` or run it from the repository root.
6. The first preview should be a short 640x360 MP4 at `dist/cartoon-test.mp4`.

Do not start with 2048x1152. First record the time for the low-resolution preview and check CPU/RAM use. Send the test output and a frame or the MP4 back for visual review. Only then should resolution, quality settings and the character model be increased.

If setup or tests fail, save the entire PowerShell output. Do not edit the Anime files to work around a 3D backend issue.
