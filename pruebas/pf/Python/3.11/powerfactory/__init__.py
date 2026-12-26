# PowerFactory simulado para probar el aplicativo completo (tambien el .exe) sin DIgSILENT.
# Variables: PILOTO_ESPERA (s que tarda en "conectar"), PILOTO_FALLA (codigo de error), PILOTO_SALIDA y PILOTO_EXCEL (maneja la ventana solo).
import os, time
from . import mockpf
from .mockpf import ExitError
def GetApplication(*a):
    if os.environ.get('PILOTO_FALLA'): return None
    if mockpf.APP is None:
        time.sleep(float(os.environ.get('PILOTO_ESPERA', '1')))
        mockpf.reiniciar()
        if os.environ.get('PILOTO_SALIDA'):
            from . import piloto
            piloto.programar(mockpf)
    return mockpf.APP
def GetApplicationExt(*a):
    if os.environ.get('PILOTO_FALLA'): raise ExitError(int(os.environ['PILOTO_FALLA']))
    return GetApplication()
