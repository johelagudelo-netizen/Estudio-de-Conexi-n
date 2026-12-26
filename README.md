# Aplicativo de EDC

Aplicativo de escritorio (Python / Tkinter) para agilizar Estudios de Conexión
Simplificados con DIgSILENT PowerFactory: construcción de la red desde Excel,
flujo de carga, cortocircuito y coordinación de protecciones de sobrecorriente.

## Instalar el .EXE
1. En la pestaña **Actions** de este repositorio abra la última ejecución de
   *Generar el .EXE* y, en **Artifacts**, descargue `Instalar_AplicativoEDC.exe`
   (hay que haber iniciado sesión en GitHub).
2. Ejecútelo. Windows avisa que el editor es desconocido porque el programa no está
   firmado: *Más información* > *Ejecutar de todas formas*.
3. Queda un acceso directo en el escritorio. No necesita tener Python instalado.

Requiere DIgSILENT PowerFactory 2024 con la carpeta `<instalación>\Python\3.11`.

También se puede generar en su equipo con `construir_exe.bat` (necesita Python 3.11).

## Configuración de PowerFactory
`config_powerfactory.py` busca la instalación en este orden:
1. Variable de entorno `POWERFACTORY_PATH` (carpeta que contiene `PowerFactory.exe`).
2. `D:\Digsilent\Sofware`
3. `C:\Program Files\DIgSILENT\PowerFactory 20xx`

Cierre PowerFactory antes de abrir el aplicativo: con la base de datos local normalmente no admite
dos sesiones a la vez.

## Velocidad
- Cada ventana muestra el proceso en curso (y cuánto falta, en el flujo de carga) y lo que tardó cada etapa.
- PowerFactory se oculta mientras se construye la red o se asignan características, zonas y
  cortos de coordinación: trabaja mucho más rápido sin dibujar. Al terminar vuelve a aparecer.
- En el flujo de carga lo que más tarda son los PDF. Para calcular sin ellos, pulse
  *Seleccionar Diagramas* sin marcar ninguno.

## Si algo falla
- El detalle de los errores y los tiempos queda en `%LOCALAPPDATA%\AplicativoEDC\registro.txt`.
- La variable de entorno `EDC_MODO_SEGURO=1` desactiva las dos funciones de velocidad que dependen
  de PowerFactory (ocultar la ventana y guardar los cambios en bloque).

## Ejecutar desde el código
Con Python 3.11 o 3.12 (el que exista en `<instalación>\Python`):
```
pip install -r requirements.txt
py -3.11 Aplicacion_Principal.py
```
