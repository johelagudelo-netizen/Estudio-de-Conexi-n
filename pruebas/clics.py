# Clics impacientes con el ratón real de Windows mientras "Construir Red" trabaja: la red se debe construir una sola vez
import ctypes, os, subprocess, sys, tempfile, time
AQUI = os.path.dirname(os.path.abspath(__file__)); RAIZ = os.path.dirname(AQUI)
os.environ.update(POWERFACTORY_PATH=os.path.join(AQUI, 'pf'), LOCALAPPDATA=tempfile.mkdtemp(), PILOTO_ESPERA='0'); sys.path.insert(0, RAIZ)
import tkinter as tk
from tkinter import messagebox
avisos = []; messagebox.showinfo = lambda t, m='', **k: avisos.append(m); messagebox.showerror = lambda t, m='', **k: avisos.append('ERROR ' + m)
import Aplicacion_Principal as P
ctypes.windll.user32.DisableProcessWindowsGhosting()
raiz = tk.Tk(); raiz.report_callback_exception = P.informar_error; ap = P.App(raiz); P.conectar_powerfactory(ap); ap.Nombre_Fichero = os.path.join(RAIZ, 'ficticia.xlsx')
import Nodos; veces = []; Nodos.Funcion = lambda f: (veces.append(1), time.sleep(7))[0]      # más de 5 s: Windows ya la consideraría "No responde"
for m in ('Lineas', 'Transformadores', 'Cargas'): __import__(m).Funcion = lambda f: 0
raiz.attributes('-topmost', True); raiz.update(); b = [w for w in raiz.winfo_children() if isinstance(w, tk.Button) and w.cget('text') == 'Construir Red'][0]
x, y = b.winfo_rootx() + 80, b.winfo_rooty() + 15
def clics(n, pausa): subprocess.Popen([sys.executable, '-c', 'import ctypes,time;u=ctypes.windll.user32;time.sleep(1);u.SetCursorPos(%d,%d)\nfor i in range(%d): u.mouse_event(2,0,0,0,0);u.mouse_event(4,0,0,0,0);time.sleep(%s)' % (x, y, n, pausa)])
clics(5, 1.2); raiz.after(3000, lambda: raiz.after(1500, raiz.quit)); raiz.mainloop(); time.sleep(.1); raiz.after(1500, raiz.quit); raiz.mainloop(); a = len(veces)
clics(1, 0); raiz.after(2500, lambda: raiz.after(500, raiz.quit)); raiz.mainloop()
print('::notice title=Clics impacientes::1 clic + 4 mientras trabaja: %d construcción; clic normal después: %d más; avisos %d; estado: %s' % (a, len(veces) - a, len(avisos), ap.Estado.get()[:70]))
sys.exit(0 if a == 1 and len(veces) == 2 else 1)
