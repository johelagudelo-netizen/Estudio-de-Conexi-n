# -*- coding: utf-8 -*-
"""
Localiza DIgSILENT PowerFactory, abre la conexión y agrupa las utilidades de velocidad.

Orden de búsqueda de la carpeta de instalación (la que contiene PowerFactory.exe):
  1. Variable de entorno POWERFACTORY_PATH (ej. D:\\Digsilent\\Sofware)
  2. D:\\Digsilent\\Sofware
  3. Instalaciones estándar en C:\\Program Files\\DIgSILENT\\PowerFactory 2025/2024/2023/2022/2021*

Dentro de la instalación se usa la carpeta Python\\<versión> que coincida con el
Python que ejecuta el aplicativo (ej. Python\\3.11). Si no existe, se informa
cuáles hay disponibles.

Basta con importar este módulo antes de `import powerfactory`.
"""
import contextlib
import glob
import os
import sys
import time

RUTA_POR_DEFECTO = r'D:\Digsilent\Sofware'
_CARPETAS_ESTANDAR = r'C:\Program Files\DIgSILENT\PowerFactory 20*'


def _instalaciones_candidatas():
    candidatas = []
    ruta_entorno = os.environ.get('POWERFACTORY_PATH')
    if ruta_entorno:
        candidatas.append(ruta_entorno)
    candidatas.append(RUTA_POR_DEFECTO)
    # Versiones más nuevas primero
    candidatas.extend(sorted(glob.glob(_CARPETAS_ESTANDAR), reverse=True))
    return [c for c in candidatas if os.path.isdir(c)]


def _versiones_python(instalacion):
    carpeta = os.path.join(instalacion, 'Python')
    if not os.path.isdir(carpeta):
        return []
    return sorted(d for d in os.listdir(carpeta)
                  if os.path.isfile(os.path.join(carpeta, d, 'powerfactory.pyd')))


def preparar_powerfactory():
    """Agrega PowerFactory a sys.path / DLLs y devuelve la ruta usada."""
    mi_version = '%d.%d' % sys.version_info[:2]
    revisadas = []
    for instalacion in _instalaciones_candidatas():
        disponibles = _versiones_python(instalacion)
        revisadas.append('%s (Python disponible: %s)' % (instalacion, ', '.join(disponibles) or 'ninguno'))
        if mi_version not in disponibles:
            continue
        ruta_pyd = os.path.join(instalacion, 'Python', mi_version)
        if ruta_pyd not in sys.path:
            sys.path.append(ruta_pyd)
        # Python >= 3.8 en Windows ya no busca DLL en PATH: PowerFactory lo exige.
        if hasattr(os, 'add_dll_directory'):
            os.add_dll_directory(instalacion)
        return ruta_pyd
    raise RuntimeError(
        'No se encontró un PowerFactory compatible con Python %s.\n'
        'Defina la variable de entorno POWERFACTORY_PATH con la carpeta de instalación '
        '(la que contiene PowerFactory.exe) o ejecute el aplicativo con una versión de '
        'Python que exista en <instalación>\\Python.\n\nRevisado:\n%s'
        % (mi_version, '\n'.join(revisadas) or '(ninguna instalación encontrada)'))


RUTA_PYD = preparar_powerfactory()

# Con la variable de entorno EDC_MODO_SEGURO=1 no se oculta PowerFactory ni se usa su caché de
# escritura: es más lento, pero permite descartar esas dos funciones si algo saliera mal.
MODO_SEGURO = os.environ.get('EDC_MODO_SEGURO') == '1'
ventana_visible = False     # la activa el botón "Power Factory Desatendido"


def conectar():
    """Abre PowerFactory y devuelve la aplicación; si no es posible, explica por qué."""
    import powerfactory
    app = powerfactory.GetApplication()
    codigo = ''
    if app is None and hasattr(powerfactory, 'GetApplicationExt'):
        # GetApplication() solo devuelve None cuando falla; esta variante informa el código del error.
        try:
            app = powerfactory.GetApplicationExt()
        except Exception as error:
            codigo = ' (código %s)' % getattr(error, 'code', error)
    if app is None:
        raise RuntimeError(
            'PowerFactory no se pudo iniciar%s.\n\nRevise que:\n'
            '  - No haya otro PowerFactory ni otro Aplicativo de EDC abierto. Si no ve ninguno, busque '
            'PowerFactory.exe y AplicativoEDC.exe en el Administrador de tareas.\n'
            '  - La licencia esté disponible y permita usar Python.' % codigo)
    return app


# ---------------------------------------------------------------------------
# Utilidades de velocidad
# ---------------------------------------------------------------------------
def indexar_por_nombre(objetos):
    """{loc_name: objeto}. Si hay nombres repetidos queda el primero (igual que [0])."""
    indice = {}
    for objeto in objetos:
        indice.setdefault(objeto.loc_name, objeto)
    return indice


def buscar(indice, nombre, consulta, descripcion=None):
    """Objeto por nombre. Si no existe devuelve None, o un error claro si se da 'descripcion'.

    'consulta' es la búsqueda directa en PowerFactory; solo se usa, una vez por nombre, cuando el
    índice no lo tiene (por ejemplo, porque PowerFactory ajustó los espacios al crear el objeto).
    """
    if nombre not in indice:
        encontrados = consulta(nombre)
        indice[nombre] = encontrados[0] if encontrados else None
    if indice[nombre] is None and descripcion:
        raise LookupError("No existe %s '%s' en el modelo de PowerFactory" % (descripcion, nombre))
    return indice[nombre]


def siguiente_cubiculo(bus, contadores):
    """Nombre 'Cub_N' del siguiente cubículo del nodo sin releer su contenido cada vez."""
    clave = bus.loc_name
    if clave not in contadores:
        contadores[clave] = len(bus.GetContents())
    contadores[clave] += 1
    return 'Cub_' + str(contadores[clave])


@contextlib.contextmanager
def modo_rapido(app):
    """PowerFactory trabaja sin dibujar nada mientras dura el bloque.

    Con la ventana a la vista refresca la pantalla en cada búsqueda y escritura, y eso es lo que más
    tarda. Al terminar, o si algo falla, todo queda como estaba. No usar al exportar PDF: necesita
    los diagramas dibujados.
    """
    global ventana_visible
    mostrar = ventana_visible and not MODO_SEGURO
    deshacer = []

    def intentar(funcion, *valores):
        # Todas son opcionales: si esta versión de PowerFactory no las tiene, se omiten.
        try:
            return True, getattr(app, funcion)(*valores)
        except Exception:
            return False, None

    if mostrar and intentar('Hide')[0]:
        ventana_visible = False
        deshacer.append(('Show',))
    if intentar('EchoOff')[0]:
        deshacer.append(('EchoOn',))
    hecho, anterior = intentar('SetGuiUpdateEnabled', 0)
    if hecho:
        deshacer.append(('SetGuiUpdateEnabled', 1 if anterior is None else anterior))
    try:
        yield
    finally:
        for paso in reversed(deshacer):
            intentar(*paso)
        ventana_visible = ventana_visible or mostrar


@contextlib.contextmanager
def escritura_en_bloque(app):
    """Guarda los cambios en la base de datos juntos, al final del bloque, y no atributo por atributo."""
    activa = not MODO_SEGURO and hasattr(app, 'SetWriteCacheEnabled')
    if activa:
        app.SetWriteCacheEnabled(1)
    try:
        yield
    finally:
        if activa:
            try:
                app.WriteChangesToDb()
            finally:
                app.SetWriteCacheEnabled(0)


class Etapas:
    """Reparte el tiempo de un proceso largo por etapas, para saber qué es lo lento en cada equipo."""

    def __init__(self):
        self.tiempos = {}

    @contextlib.contextmanager
    def medir(self, nombre):
        inicio = time.perf_counter()
        try:
            yield
        finally:
            self.tiempos[nombre] = self.tiempos.get(nombre, 0) + time.perf_counter() - inicio

    def __str__(self):
        return ', '.join('%s %s' % (nombre, duracion(t)) for nombre, t in self.tiempos.items())


def duracion(segundos):
    """12.3 -> '12.3 s';  185 -> '3 min 05 s'."""
    if segundos < 60:
        return '%.1f s' % segundos
    return '%d min %02d s' % divmod(round(segundos), 60)
