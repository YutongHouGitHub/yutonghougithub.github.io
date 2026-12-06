@echo off
setlocal
cd /d "%~dp0"
latexmk -pdf -interaction=nonstopmode -halt-on-error CV.tex
if errorlevel 1 (
  pause
  exit /b 1
)
start "" "CV.pdf"
