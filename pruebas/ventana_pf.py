# PowerFactory con una ventana real y maximizada: se oculta mientras se construye la red y, al volver, no debe tapar al aplicativo
import ctypes, os, sys, tempfile, time
from ctypes import wintypes as W
AQUI = os.path.dirname(os.path.abspath(__file__)); RAIZ = os.path.dirname(AQUI)
os.environ.update(POWERFACTORY_PATH=os.path.join(AQUI, 'pf'), LOCALAPPDATA=tempfile.mkdtemp(), PILOTO_ESPERA='0'); sys.path.insert(0, RAIZ)
import tkinter as tk
from tkinter import messagebox
from PIL import ImageGrab
avisos = []; messagebox.showinfo = lambda t, m='', **k: avisos.append(m); messagebox.showerror = lambda t, m='', **k: avisos.append('ERROR ' + m)
import Aplicacion_Principal as P
u = ctypes.windll.user32; u.CreateWindowExW.restype = W.HWND; u.GetForegroundWindow.restype = W.HWND; u.GetAncestor.restype = W.HWND; u.WindowFromPoint.restype = W.HWND
u.CreateWindowExW.argtypes = [W.DWORD, W.LPCWSTR, W.LPCWSTR, W.DWORD] + [ctypes.c_int] * 4 + [W.HWND, W.HMENU, W.HINSTANCE, W.LPVOID]; u.WindowFromPoint.argtypes = [W.POINT]; u.GetAncestor.argtypes = [W.HWND, W.UINT]
for f in (u.ShowWindow, u.IsWindowVisible, u.IsWindowEnabled): f.argtypes = [W.HWND] + ([ctypes.c_int] if f is u.ShowWindow else [])
raiz = tk.Tk(); raiz.report_callback_exception = P.informar_error; ap = P.App(raiz); P.conectar_powerfactory(ap); ap.Nombre_Fichero = os.path.join(RAIZ, 'ficticia.xlsx')
pf = u.CreateWindowExW(0, 'Static', 'PowerFactory simulado', 0x00CF0000, 0, 0, 900, 600, None, None, None, None)
from powerfactory import mockpf
A = mockpf.Aplicacion; ver, ocultar = A.Show, A.Hide; pasos = []
def mostrar(s): u.ShowWindow(pf, 3); pasos.append('se muestra'); return ver(s)
def esconder(s): u.ShowWindow(pf, 0); pasos.append('se oculta'); return ocultar(s)
A.Show, A.Hide = mostrar, esconder
import Nodos; f0 = Nodos.Funcion; durante = []
def nodos(f): raiz.update_idletasks(); durante.append((bool(u.IsWindowVisible(pf)), bool(u.IsWindowEnabled(int(raiz.wm_frame(), 16))), ap.Estado.get())); return f0(f)
Nodos.Funcion = nodos
def quien():
    h = u.GetForegroundWindow(); p = W.POINT(raiz.winfo_rootx() + 300, raiz.winfo_rooty() + 40); e = u.GetAncestor(u.WindowFromPoint(p), 2); n = {int(raiz.wm_frame(), 16): 'aplicativo', pf: 'PowerFactory'}
    return 'activa: %s, a la vista: %s' % (n.get(h, h), n.get(e, e))
def esperar(ms): raiz.after(ms, raiz.quit); raiz.mainloop()
def clic(texto):
    b = [w for w in raiz.winfo_children() if isinstance(w, tk.Button) and w.cget('text') == texto][0]
    u.SetCursorPos(b.winfo_rootx() + 80, b.winfo_rooty() + 15); u.mouse_event(2, 0, 0, 0, 0); u.mouse_event(4, 0, 0, 0, 0); esperar(2500)
raiz.lift(); raiz.focus_force(); esperar(500); r = ['al abrir: ' + quien()]
clic('Power Factory Desatendido'); r.append('tras mostrar PowerFactory: ' + quien()); raiz.lift(); raiz.focus_force(); esperar(500); r.append('el usuario vuelve al aplicativo: ' + quien())
pasos.clear(); clic('Construir Red'); fin = quien(); r.append('tras construir la red: ' + fin); ImageGrab.grab().save(os.path.join(RAIZ, 'resultados', 'ventana_pf.png'))
n = len(durante); clic('Construir Red'); r.append('otro clic normal construye de nuevo: %s' % (len(durante) - n))
r += ['pasos de PowerFactory: %s' % pasos, 'durante (PowerFactory visible, ventana acepta clics, texto): %s' % durante, 'estado: ' + ap.Estado.get()[:60], 'avisos: %s' % avisos]
print('::notice title=Ventana de PowerFactory::' + '%0A'.join(r))
sys.exit(0 if fin == 'activa: aplicativo, a la vista: aplicativo' and durante and not durante[0][0] and not durante[0][1] and len(durante) - n == 1 else 1)
