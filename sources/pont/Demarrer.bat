@echo off
chcp 65001 >nul
title Atelier VR
cd /d "%~dp0"
if exist "runtime\node.exe" (
  "runtime\node.exe" "pont\serveur.mjs"
) else (
  where node >nul 2>nul || (echo Il manque le fichier runtime\node.exe. & pause & exit /b 1)
  node "pont\serveur.mjs"
)
echo.
echo L'atelier est arrete.
pause
