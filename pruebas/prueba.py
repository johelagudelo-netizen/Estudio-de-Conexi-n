# Prueba completa en Windows: maneja la ventana del .exe con un PowerFactory simulado y compara con la versión original.
import ctypes, ctypes.wintypes as wt, glob, json, os, shutil, subprocess, sys, time
AQUI = os.path.dirname(os.path.abspath(__file__)); RAIZ = os.path.dirname(AQUI); SAL = os.path.join(RAIZ, 'resultados'); os.makedirs(SAL, exist_ok=True)
EXCEL = os.path.join(RAIZ, 'ficticia.xlsx'); u32 = ctypes.windll.user32
def aviso(titulo, texto):       # se leen como anotaciones de la ejecución
    print(texto); print('::notice title=%s::%s' % (titulo, texto[:3900].replace('%', '%25').replace('\r', '').replace('\n', '%0A')), flush=True)
def ventanas(pid):
    r = []
    @ctypes.WINFUNCTYPE(wt.BOOL, wt.HWND, wt.LPARAM)
    def una(h, _):
        p = wt.DWORD(); u32.GetWindowThreadProcessId(h, ctypes.byref(p))
        if p.value == pid and u32.IsWindowVisible(h):
            t = ctypes.create_unicode_buffer(300); u32.GetWindowTextW(h, t, 300); c = ctypes.create_unicode_buffer(99); u32.GetClassNameW(h, c, 99)
            if c.value != 'ConsoleWindowClass': r.append((h, t.value, c.value))
        return True
    u32.EnumWindows(una, 0); return r
def lanzar(orden, **env):
    e = {**os.environ, **{k: str(v) for k, v in env.items()}}; t = time.perf_counter(); p = subprocess.Popen(orden, env=e, cwd=os.path.dirname(orden[0]) or None, stdout=subprocess.PIPE, stderr=subprocess.STDOUT); return p, t
def abrir(orden, veces=4):      # segundos hasta que se ve la ventana (PowerFactory simulado: conecta al instante)
    r = []
    for _ in range(veces):
        p, t = lanzar(orden, POWERFACTORY_PATH=os.path.join(AQUI, 'pf'), PILOTO_ESPERA=0, LOCALAPPDATA=os.path.join(SAL, 'local'))
        while not ventanas(p.pid) and p.poll() is None and time.perf_counter() - t < 60: time.sleep(.02)
        r.append(round(time.perf_counter() - t, 2)); time.sleep(2); p.kill(); p.wait(); time.sleep(.5)
    return r
def recorrer(nombre, orden, limite=400, fotos=0):
    s = os.path.join(SAL, nombre); shutil.rmtree(s, ignore_errors=True); os.makedirs(s)
    p, t = lanzar(orden, POWERFACTORY_PATH=os.path.join(AQUI, 'pf'), PILOTO_SALIDA=s, PILOTO_EXCEL=EXCEL, PILOTO_FOTOS=fotos, LOCALAPPDATA=os.path.join(s, 'local'), PILOTO_ESPERA=1)
    import threading; txt = []; threading.Thread(target=lambda: txt.append(p.stdout.read()), daemon=True).start(); dlls = []
    while p.poll() is None and time.perf_counter() - t < limite:
        for f in glob.glob(os.path.join(s, 'foto_*')):
            time.sleep(.6)
            from PIL import ImageGrab
            try: ImageGrab.grab().save(os.path.join(SAL, nombre + '_' + os.path.basename(f)[5:] + '.png'))
            except Exception as error: txt.append(repr(error).encode())
            if '5_' in f: dlls = modulos(p.pid)
            os.remove(f)
        time.sleep(.05)
    vivo = p.poll() is None
    if vivo: p.kill()
    p.wait(); d = json.load(open(os.path.join(s, 'piloto.json'), encoding='utf-8')) if os.path.exists(os.path.join(s, 'piloto.json')) else dict(pasos=[dict(paso='SIN PILOTO')], errores=['no arrancó'])
    tiempos = {q['paso']: q['s'] for q in d['pasos'] if q.get('s', 0) >= .05}
    return dict(nombre=nombre, total=round(time.perf_counter() - t, 1), codigo=p.returncode, colgado=vivo, ultimo=d['pasos'][-1]['paso'], errores=d['errores'], tiempos=tiempos, consola=b''.join(x for x in txt if x)[-600:].decode('utf-8', 'replace') if vivo or d['errores'] else '', dlls=dlls)
def modulos(pid):
    r = subprocess.run(['powershell', '-NoProfile', '-Command', '(Get-Process -Id %d).Modules | ForEach-Object { $_.FileName }' % pid], capture_output=True, text=True); return r.stdout.split('\n')
