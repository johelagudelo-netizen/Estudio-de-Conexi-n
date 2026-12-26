# -*- mode: python ; coding: utf-8 -*-
# Receta de PyInstaller del aplicativo. Uso: pyinstaller --noconfirm --clean AplicativoEDC.spec
# Modo carpeta: un .exe de un solo archivo se descomprime entero cada vez que se abre y tarda mucho más.
import os

import matplotlib
from matplotlib import font_manager
from PyInstaller.utils.hooks import collect_data_files

# Catálogo de fuentes de matplotlib ya hecho, solo con las que él trae. Sin él, el programa revisaría
# todas las fuentes de Windows en cada sesión (Aplicacion_Principal.py define MPLCONFIGDIR).
fuentes = font_manager.FontManager()
for lista in ('ttflist', 'afmlist'):
    propias = [f for f in getattr(fuentes, lista) if f.fname.startswith(matplotlib.get_data_path())]
    setattr(fuentes, lista, propias)
catalogo = os.path.join(workpath, 'fontlist-v%s.json' % font_manager.FontManager.__version__)
os.makedirs(workpath, exist_ok=True)
font_manager.json_dump(fuentes, catalogo)

a = Analysis(
    ['Aplicacion_Principal.py'],
    datas=collect_data_files('pyproj') + [(catalogo, 'mplconfig')],
    hooksconfig={'matplotlib': {'backends': 'Agg'}},
    excludes=[
        'powerfactory',     # se carga de la instalación de DIgSILENT
        # El aplicativo no los usa, y sus DLL (sqlite3, libcrypto, libssl) podrían suplantar a las de PowerFactory
        'sqlite3', '_sqlite3', 'ssl', '_ssl', '_hashlib',
        'matplotlib.pyplot', 'matplotlib.tests', 'numpy.f2py', 'pandas.tests', 'PIL.ImageQt', 'setuptools', 'pip',
    ],
)
# Windows 10 y 11 ya traen estas DLL: así no conviven dos copias distintas junto a PowerFactory
a.binaries = [b for b in a.binaries if not b[0].lower().startswith(('ucrtbase', 'api-ms-win-'))]

exe = EXE(PYZ(a.pure), a.scripts, exclude_binaries=True, name='AplicativoEDC', console=False, upx=False)
coll = COLLECT(exe, a.binaries, a.datas, name='AplicativoEDC', upx=False)
