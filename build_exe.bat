@echo off
REM Compilation du logiciel en executable Windows 11 (.exe)
REM A executer sur une machine Windows 11 avec Python 3.11+ installe.

python -m pip install -r requirements.txt
python -m PyInstaller --onefile --windowed --name "Epson_E11_Reset_XP530" epson_e11_reset.py

echo.
echo Executable genere dans : dist\Epson_E11_Reset_XP530.exe
echo Copiez-le sur le PC Windows 11 branche a l'imprimante et lancez-le.
pause
