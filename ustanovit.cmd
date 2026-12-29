@echo off
chcp 65001 >nul
cd /d "%~dp0"
where node >nul 2>nul || (echo Сначала поставь Node.js 20 или новее: https://nodejs.org & pause & exit /b 1)
call npm install --no-audit --no-fund
node start.mjs proverka
pause
