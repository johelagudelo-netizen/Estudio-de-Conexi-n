from prueba import *
from PIL import ImageGrab
if len(sys.argv) > 1: inst = os.path.abspath(sys.argv[1])       # el archivo definitivo, descargado de GitHub
else:
    aviso('Final de construir_exe.bat', open('bat.txt', encoding='utf-8', errors='replace').read()[-900:])
    inst = os.path.join(RAIZ, 'dist', 'Instalar_AplicativoEDC.exe')
if not os.path.exists(inst): aviso('Instalador', 'NO SE GENERÓ'); sys.exit(1)
p = subprocess.Popen([inst]); time.sleep(5); ImageGrab.grab().save(os.path.join(SAL, 'instalador.png')); subprocess.run(['taskkill', '/F', '/T', '/PID', str(p.pid)], capture_output=True); time.sleep(1)
prog = os.path.join(os.environ['LOCALAPPDATA'], 'Programs', 'AplicativoEDC'); exe = os.path.join(prog, 'AplicativoEDC.exe')
def accesos(): return [f for b in (os.path.join(os.environ['USERPROFILE'], 'Desktop'), os.path.join(os.environ['APPDATA'], 'Microsoft', 'Windows', 'Start Menu', 'Programs')) for f in glob.glob(os.path.join(b, '*EDC*'))]
def silencioso(ruta): t = time.perf_counter(); r = subprocess.run([ruta, '/VERYSILENT', '/SUPPRESSMSGBOXES', '/NORESTART']); return dict(codigo=r.returncode, s=round(time.perf_counter() - t, 1))
info = dict(MB=round(os.path.getsize(inst) / 1e6, 1), instalar=silencioso(inst), existe=os.path.exists(exe), accesos=accesos())
r = recorrer('instalado', [exe], fotos=6); r.pop('dlls'); info['recorrido'] = r
sobra = os.path.join(prog, '_internal', 'archivo_viejo.txt'); open(sobra, 'w').close(); info['actualizar'] = silencioso(inst); info['quita_restos'] = not os.path.exists(sobra)
info['desinstalar'] = silencioso(os.path.join(prog, 'unins000.exe')); time.sleep(4); info['queda'] = os.path.exists(exe) or accesos()
aviso('Instalador', json.dumps(info, ensure_ascii=False, indent=1))
