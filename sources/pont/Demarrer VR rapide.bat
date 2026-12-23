@echo off
chcp 65001 >nul
title Atelier VR, ouverture rapide
cd /d "%~dp0"
if exist "runtime\node.exe" (
  "runtime\node.exe" "pont\serveur.mjs" --rapide
) else (
  where node >nul 2>nul || (echo Il manque le fichier runtime\node.exe. & pause & exit /b 1)
  node "pont\serveur.mjs" --rapide
)
echo.
echo L'atelier est arrete.
pause
