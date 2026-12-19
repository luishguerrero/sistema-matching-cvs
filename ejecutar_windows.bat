@echo off
echo ========================================
echo    SISTEMA DE MATCHING - PALOVERDE.IN
echo ========================================
echo.

REM Activar entorno virtual
echo [1/3] Activando entorno virtual...
call entorno\Scripts\activate.bat

REM Ejecutar el sistema
echo [2/3] Ejecutando analisis de CVs...
python ejecutar.py

REM Mostrar resultados
echo [3/3] Mostrando resultados...
echo.
echo ========== MEJOR CANDIDATO ==========
chcp 65001 > nul
type datos\resultados\mejor_candidato.txt

echo.
echo Presiona cualquier tecla para cerrar...
pause > nul