# Abre una versión anterior del aplicativo (se conecta al importarse) manejada por el mismo piloto. Uso: original.py <carpeta>
import os, sys, tkinter as tk
sys.path.insert(0, sys.argv[1]); os.environ['PILOTO_ESPERA'] = '0'; salida = os.environ.pop('PILOTO_SALIDA')
import Aplicacion_Principal as P
raiz = tk.Tk(); Aplicacion = P.App(raiz)
from powerfactory import mockpf; os.environ['PILOTO_SALIDA'] = salida
from powerfactory import piloto; piloto.programar(mockpf)
raiz.mainloop()
os._exit(0)     # la versión original no termina sola: matplotlib deja una ventana oculta
