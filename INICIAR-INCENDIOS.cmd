@echo off
title Ecuador Vivo - Laboratorio local de incendios
powershell.exe -NoLogo -NoProfile -File "%~dp0tools\fire\start-lab.ps1"
if errorlevel 1 echo No se pudo iniciar. Revisa el mensaje anterior y GUIA-INCENDIOS-LOCAL.md.
pause
