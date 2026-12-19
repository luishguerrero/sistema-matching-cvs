@echo off
echo ========================================
echo    SISTEMA DE MATCHING - PALOVERDE.IN
echo ========================================
echo.

echo [1/3] Activando entorno virtual...
call entorno\Scripts\activate.bat

echo [2/3] Ejecutando analisis de CVs...
python ejecutar.py

echo [3/3] Mostrando resultados...
echo.
echo ========== MEJOR CANDIDATO ==========
chcp 65001 > nul
type datos\resultados\mejor_candidato.txt

echo.
echo Presiona cualquier tecla para cerrar...
pause > nul
