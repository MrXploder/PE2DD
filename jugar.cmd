@echo off
setlocal
set "ROOT=%~dp0"
set "PE2_HOME=%ROOT%datos"
set "PE2_MODS=1"
set "DISC1=%ROOT%discos\Parasite Eve II (USA) (Disc 1).chd"
set "DISC2=%ROOT%discos\Parasite Eve II (USA) (Disc 2).chd"
if not exist "%DISC1%" (
    echo No se encontro el Disco 1 en discos.
    exit /b 1
)
if not exist "%DISC2%" (
    echo No se encontro el Disco 2 en discos.
    exit /b 1
)
cd /d "%ROOT%"
"%ROOT%pe2.exe" "%DISC1%" "%DISC2%" >> "%ROOT%juego.log" 2>&1
exit /b %ERRORLEVEL%
