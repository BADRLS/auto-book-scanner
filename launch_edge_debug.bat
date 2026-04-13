@echo off
echo ========================================================
echo Launching Microsoft Edge for Ebook Scanner
echo ========================================================
echo.
echo This will open a SPECIAL Edge window.
echo 1. Log in to your university portal/Canvas.
echo 2. Open the Ebook.
echo 3. Leave this window OPEN.
echo 4. Go back to your terminal and run 'python scanner.py'.
echo.

:: Create a specific profile folder to avoid conflicts with your main Edge
set "DEBUG_PROFILE=%USERPROFILE%\edge_debug_profile_scanner"
if not exist "%DEBUG_PROFILE%" mkdir "%DEBUG_PROFILE%"

:: Launch Edge with debugging port 9222
start msedge --remote-debugging-port=9222 --user-data-dir="%DEBUG_PROFILE%"

echo Edge launched!
pause
