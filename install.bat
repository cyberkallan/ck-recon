@echo off
REM ═══════════════════════════════════════════════════════
REM  CK-RECON v3.0 ULTRA — Windows Installer
REM  Author: CyberKallan (Arjun T M)
REM  GitHub: github.com/cyberkallan
REM ═══════════════════════════════════════════════════════

title CK-RECON Installer

echo.
echo    ██████╗██╗  ██╗     ██████╗ ███████╗ ██████╗ ██████╗ ███╗   ██╗
echo   ██╔════╝██║ ██╔╝     ██╔══██╗██╔════╝██╔════╝██╔═══██╗████╗  ██║
echo   ██║     █████╔╝█████╗██████╔╝█████╗  ██║     ██║   ██║██╔██╗ ██║
echo   ██║     ██╔═██╗╚════╝██╔══██╗██╔══╝  ██║     ██║   ██║██║╚██╗██║
echo   ╚██████╗██║  ██╗     ██║  ██║███████╗╚██████╗╚██████╔╝██║ ╚████║
echo    ╚═════╝╚═╝  ╚═╝     ╚═╝  ╚═╝╚══════╝ ╚═════╝ ╚═════╝╚═╝  ╚═══╝
echo.
echo   Advanced OSINT Reconnaissance Framework
echo   Windows Installer v3.0 — by @cyberkallan
echo.
echo ═══════════════════════════════════════════════════════
echo.

REM Check Python
echo [*] Checking Python installation...
py --version >nul 2>&1
if %errorlevel% neq 0 (
    python --version >nul 2>&1
    if %errorlevel% neq 0 (
        echo [!] Python not found!
        echo [*] Please install Python from https://python.org
        echo [*] Make sure to check "Add Python to PATH" during install
        pause
        exit /b 1
    )
)
echo [+] Python found!

REM Install dependencies
echo.
echo [*] Installing Python dependencies...
py -m pip install -r requirements.txt 2>nul || python -m pip install -r requirements.txt
echo [+] Dependencies installed!

REM Create reports directory
if not exist "reports" mkdir reports
echo [+] Reports directory created

REM Create batch launcher
echo @echo off > ck-recon.bat
echo py "%~dp0ck_recon.py" %%* >> ck-recon.bat
echo [+] Created ck-recon.bat launcher

echo.
echo ═══════════════════════════════════════════════════════
echo   CK-RECON installed successfully!
echo ═══════════════════════════════════════════════════════
echo.
echo   Usage:
echo     py ck_recon.py                       Interactive menu
echo     py ck_recon.py -t example.com        Quick scan
echo     py ck_recon.py -t example.com --full Full scan
echo     py ck_recon.py --web                 Web dashboard
echo.
echo   by @cyberkallan ^| arjunarz.in
echo.
pause
