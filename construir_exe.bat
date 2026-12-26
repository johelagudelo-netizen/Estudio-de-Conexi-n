@echo off
rem Genera dist\AplicativoEDC\AplicativoEDC.exe y, si Inno Setup esta instalado, el instalador de un solo archivo.
rem Requisito: Python 3.11 instalado (debe existir en <instalacion de PowerFactory>\Python\3.11).
setlocal
cd /d "%~dp0"

if not exist .venv-build (
    py -3.11 -m venv .venv-build || goto :error
)
call .venv-build\Scripts\activate.bat || goto :error
python -m pip install --upgrade pip || goto :error
pip install -r requirements.txt || goto :error
pyinstaller --noconfirm --clean AplicativoEDC.spec || goto :error

echo.
echo Listo: dist\AplicativoEDC\AplicativoEDC.exe
echo Para llevarlo a otro equipo copie TODA la carpeta dist\AplicativoEDC.

for %%I in ("%ProgramFiles%\Inno Setup 7\ISCC.exe" "%ProgramFiles(x86)%\Inno Setup 6\ISCC.exe") do (
    if exist %%I (
        %%I /Q instalador.iss || goto :error
        echo Instalador: dist\Instalar_AplicativoEDC.exe
        goto :fin
    )
)
goto :fin

:error
echo.
echo Hubo un error. Revise los mensajes de arriba.
exit /b 1

:fin
endlocal
